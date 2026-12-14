import os
from datetime import date, datetime, timedelta
from decimal import Decimal
from flask import Flask, render_template, request, redirect, url_for, session, flash
from mysql.connector import IntegrityError, Error
from db import get_db

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "development-only-change-me")

def query_all(sql, params=()):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def query_one(sql, params=()):
    rows = query_all(sql, params)
    return rows[0] if rows else None

@app.template_filter("money")
def money(value):
    return f"₹{float(value or 0):,.2f}"

@app.context_processor
def inject_user():
    return {"current_player": session.get("player_name"), "today": date.today().isoformat()}

@app.route("/")
def home():
    sports = query_all("SELECT DISTINCT sport FROM Court ORDER BY sport")
    venues = query_all("""
        SELECT v.venue_id, v.name, v.city,
               MIN(c.price_per_hour) AS starting_price,
               GROUP_CONCAT(DISTINCT c.sport ORDER BY c.sport SEPARATOR ', ') AS sports
        FROM Venue v JOIN Court c ON c.venue_id = v.venue_id
        GROUP BY v.venue_id, v.name, v.city
        ORDER BY v.name
    """)
    return render_template("index.html", venues=venues, sports=sports)

@app.route("/venues")
def venues():
    city = request.args.get("city", "").strip()
    sport = request.args.get("sport", "").strip()
    sql = """
        SELECT c.court_id, c.sport, c.price_per_hour,
               v.venue_id, v.name AS venue_name, v.city
        FROM Court c JOIN Venue v ON v.venue_id = c.venue_id
        WHERE (%s = '' OR v.city LIKE CONCAT('%%', %s, '%%'))
          AND (%s = '' OR c.sport = %s)
        ORDER BY c.price_per_hour
    """
    courts = query_all(sql, (city, city, sport, sport))
    sports = query_all("SELECT DISTINCT sport FROM Court ORDER BY sport")
    cities = query_all("SELECT DISTINCT city FROM Venue ORDER BY city")
    return render_template("venues.html", courts=courts, sports=sports, cities=cities,
                           selected_city=city, selected_sport=sport)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        if not name or not phone:
            flash("Please enter both your name and phone number.", "error")
            return redirect(url_for("register"))
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO Player (name, phone) VALUES (%s, %s)", (name, phone))
            conn.commit()
            player_id = cur.lastrowid
            cur.close()
            conn.close()
            session["player_id"] = player_id
            session["player_name"] = name
            flash("Your player account has been created.", "success")
            return redirect(url_for("home"))
        except IntegrityError:
            flash("This phone number is already registered. Please log in.", "error")
        except Error as exc:
            flash(f"Database error: {exc}", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        player = query_one("SELECT player_id, name FROM Player WHERE phone = %s", (phone,))
        if player:
            session["player_id"] = player["player_id"]
            session["player_name"] = player["name"]
            flash(f"Welcome back, {player['name']}!", "success")
            return redirect(url_for("home"))
        flash("Phone number not found. Please register first.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))

@app.route("/book/<int:court_id>", methods=["GET", "POST"])
def book(court_id):
    if not session.get("player_id"):
        flash("Please log in or register before booking.", "error")
        return redirect(url_for("login"))
    court = query_one("""
        SELECT c.*, v.name AS venue_name, v.city
        FROM Court c JOIN Venue v ON v.venue_id = c.venue_id
        WHERE c.court_id = %s
    """, (court_id,))
    if not court:
        flash("Court not found.", "error")
        return redirect(url_for("venues"))

    if request.method == "POST":
        try:
            booking_date = date.fromisoformat(request.form["booking_date"])
            start = datetime.strptime(request.form["start_time"], "%H:%M").time()
            end = datetime.strptime(request.form["end_time"], "%H:%M").time()
            if booking_date < date.today():
                raise ValueError("Choose today or a future date.")
            if end <= start:
                raise ValueError("End time must be later than start time.")
            start_dt = datetime.combine(booking_date, start)
            end_dt = datetime.combine(booking_date, end)
            duration_hours = Decimal(str((end_dt - start_dt).total_seconds() / 3600))
            amount = (Decimal(str(court["price_per_hour"])) * duration_hours).quantize(Decimal("0.01"))

            conn = get_db()
            cur = conn.cursor()
            # Reject any overlap, not just an identical start time.
            cur.execute("""
                SELECT booking_id FROM Booking
                WHERE court_id = %s AND booking_date = %s AND status = 'Confirmed'
                  AND start_time < %s AND end_time > %s
                FOR UPDATE
            """, (court_id, booking_date, end, start))
            conflict = cur.fetchone()
            if conflict:
                conn.rollback()
                cur.close()
                conn.close()
                flash("That time overlaps an existing booking. Please choose another slot.", "error")
                return redirect(url_for("book", court_id=court_id))
            cur.execute("""
                INSERT INTO Booking
                (court_id, player_id, booking_date, start_time, end_time, amount, status)
                VALUES (%s, %s, %s, %s, %s, %s, 'Confirmed')
            """, (court_id, session["player_id"], booking_date, start, end, amount))
            conn.commit()
            cur.close()
            conn.close()
            flash(f"Booking confirmed! Total: ₹{amount}", "success")
            return redirect(url_for("my_bookings"))
        except ValueError as exc:
            flash(str(exc), "error")
        except IntegrityError:
            flash("This slot has just been booked by someone else. Please select another time.", "error")
        except Error as exc:
            flash(f"Database error: {exc}", "error")

    return render_template("booking.html", court=court, min_date=date.today().isoformat())

@app.route("/my-bookings")
def my_bookings():
    if not session.get("player_id"):
        flash("Please log in to view your bookings.", "error")
        return redirect(url_for("login"))
    bookings = query_all("""
        SELECT b.*, c.sport, v.name AS venue_name, v.city
        FROM Booking b JOIN Court c ON c.court_id = b.court_id
        JOIN Venue v ON v.venue_id = c.venue_id
        WHERE b.player_id = %s
        ORDER BY b.booking_date DESC, b.start_time DESC
    """, (session["player_id"],))
    return render_template("my_bookings.html", bookings=bookings)

@app.route("/cancel/<int:booking_id>", methods=["POST"])
def cancel_booking(booking_id):
    if not session.get("player_id"):
        return redirect(url_for("login"))
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE Booking SET status = 'Cancelled'
        WHERE booking_id = %s AND player_id = %s AND status = 'Confirmed'
    """, (booking_id, session["player_id"]))
    conn.commit()
    changed = cur.rowcount
    cur.close()
    conn.close()
    flash("Booking cancelled." if changed else "Booking could not be cancelled.", "success" if changed else "error")
    return redirect(url_for("my_bookings"))

@app.route("/admin")
def admin():
    # Demo-only admin page. Add real admin authentication before public deployment.
    stats = query_one("""
        SELECT COUNT(*) AS booking_count,
               COALESCE(SUM(CASE WHEN status='Confirmed' THEN amount ELSE 0 END), 0) AS revenue,
               COUNT(DISTINCT player_id) AS players
        FROM Booking
    """)
    venues = query_all("SELECT * FROM Venue ORDER BY city, name")
    courts = query_all("""
        SELECT c.*, v.name AS venue_name FROM Court c
        JOIN Venue v ON v.venue_id = c.venue_id ORDER BY v.name, c.sport
    """)
    bookings = query_all("""
        SELECT b.*, p.name AS player_name, c.sport, v.name AS venue_name
        FROM Booking b JOIN Player p ON p.player_id=b.player_id
        JOIN Court c ON c.court_id=b.court_id
        JOIN Venue v ON v.venue_id=c.venue_id
        ORDER BY b.booking_date DESC, b.start_time DESC LIMIT 100
    """)
    revenue = query_all("SELECT * FROM vw_venue_revenue ORDER BY total_revenue DESC")
    return render_template("admin.html", stats=stats, venues=venues, courts=courts,
                           bookings=bookings, revenue=revenue)

@app.route("/admin/venue", methods=["POST"])
def add_venue():
    name = request.form.get("name", "").strip()
    city = request.form.get("city", "").strip()
    if name and city:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO Venue (name, city) VALUES (%s, %s)", (name, city))
        conn.commit()
        cur.close()
        conn.close()
        flash("Venue added.", "success")
    else:
        flash("Venue name and city are required.", "error")
    return redirect(url_for("admin"))

@app.route("/admin/court", methods=["POST"])
def add_court():
    try:
        venue_id = int(request.form["venue_id"])
        sport = request.form["sport"].strip()
        price = Decimal(request.form["price_per_hour"])
        if not sport or price <= 0:
            raise ValueError()
        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO Court (venue_id, sport, price_per_hour) VALUES (%s, %s, %s)",
                    (venue_id, sport, price))
        conn.commit()
        cur.close()
        conn.close()
        flash("Court added.", "success")
    except (ValueError, KeyError):
        flash("Enter a valid sport and positive hourly price.", "error")
    except Error as exc:
        flash(f"Database error: {exc}", "error")
    return redirect(url_for("admin"))

@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404

if __name__ == "__main__":
    app.run(debug=True)
