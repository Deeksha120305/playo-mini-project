# Playo Mini — Sports Court Booking Website

A college mini-project implementation of a Playo-style sports court booking website using Flask, MySQL, HTML, CSS and JavaScript.

## Features

### Player website
- Register and log in using a phone number (demo identity flow).
- Browse courts by city and sport.
- View hourly prices.
- Book a court for a date and time range.
- Calculate booking amount from hourly price and duration.
- Reject overlapping confirmed bookings.
- View booking history and cancel upcoming bookings.

### Admin demo
- Add venues and courts.
- View recent bookings, confirmed revenue and player count.
- View venue-wise revenue using `vw_venue_revenue`.

## College SQL requirements covered

The database uses exactly the four required tables: `Venue`, `Court`, `Player`, and `Booking`.

The file `queries.sql` contains:
1. Badminton courts in a city sorted by price.
2. Revenue per venue.
3. Number of bookings per sport.
4. Venues with more than 3 bookings.
5. Booking details joining player, court and venue.
6. Courts that have never been booked.
7. Players with more than the average number of bookings.
8. Players who played both badminton and football.
9. A commented duplicate-slot INSERT to demonstrate the UNIQUE error.
10. `vw_venue_revenue` view.
- Bonus: `RANK()` venues by revenue within each city.

## Requirements

- Python 3.10+
- MySQL 8.0+
- VS Code or another editor
- MySQL Workbench (recommended)

## Setup

### 1. Create the database

Open MySQL Workbench, open `schema.sql`, and execute the entire script.

### 2. Insert sample data

Open `seed.sql` and execute it after `schema.sql`.

The sample data includes demo venues, courts, players and bookings. Booking dates are generated relative to the current date.

### 3. Configure Python

Open a terminal in this project folder:

```bash
python -m venv venv
```

Activate the environment:

Windows:
```bash
venv\Scripts\activate
```

macOS/Linux:
```bash
source venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL connection

Copy `.env.example` to a new file named `.env`.

Set your own MySQL username and password in `.env`. Example:

```env
SECRET_KEY=replace-with-a-long-random-value
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_actual_mysql_password
DB_NAME=playo_mini
```

Do not share your `.env` file or commit it to a public repository.

### 5. Run the website

```bash
python app.py
```

Open this address in your browser:

http://127.0.0.1:5000

## Demo login

After running `seed.sql`, log in using:

- Phone: `9876543210`

Other sample player phone numbers:
- `9876543211`
- `9876543212`
- `9876543213`
- `9876543214`

Registration is also available.

## Admin dashboard

Open:

http://127.0.0.1:5000/admin

The admin page is intentionally a simple college-project demonstration. It is NOT protected by admin authentication. Do not deploy this demo publicly or use it with real customer data.

## Important implementation notes

- The required UNIQUE key is `(court_id, booking_date, start_time)`.
- The booking route additionally checks time-range overlap, so a booking from 09:00–10:00 conflicts with 09:30–10:30.
- The database schema does not store passwords because the college's required `Player` table only specifies `player_id`, `name`, and `phone`. The phone-number login is therefore a demo identity mechanism, not secure production authentication.
- Payment is simulated. No real money is collected.
- `debug=True` is suitable only for local development. Turn it off and add authentication, CSRF protection and production configuration before any deployment.
- If your MySQL version does not enforce CHECK constraints, use MySQL 8.0.16 or newer.

## Suggested demonstration flow

1. Open the homepage.
2. Search for Bengaluru and Badminton.
3. Open a court.
4. Log in with the demo phone number.
5. Select a date and time and confirm the booking.
6. Open My bookings and show the saved record.
7. Try booking an overlapping time on the same court to demonstrate conflict prevention.
8. Open the Admin page to show booking records and revenue.
9. Run the SQL statements in `queries.sql` for your faculty's SQL evaluation.
