USE playo_mini;

-- 1. Badminton courts in a city sorted by price.
SELECT c.court_id, v.name AS venue_name, v.city, c.sport, c.price_per_hour
FROM Court c JOIN Venue v ON v.venue_id = c.venue_id
WHERE c.sport = 'Badminton' AND v.city = 'Bengaluru'
ORDER BY c.price_per_hour;

-- 2. Revenue per venue.
SELECT v.venue_id, v.name,
       COALESCE(SUM(CASE WHEN b.status = 'Confirmed' THEN b.amount ELSE 0 END), 0) AS revenue
FROM Venue v
LEFT JOIN Court c ON c.venue_id = v.venue_id
LEFT JOIN Booking b ON b.court_id = c.court_id
GROUP BY v.venue_id, v.name
ORDER BY revenue DESC;

-- 3. Number of bookings per sport.
SELECT c.sport, COUNT(b.booking_id) AS total_bookings
FROM Court c LEFT JOIN Booking b ON b.court_id = c.court_id
GROUP BY c.sport
ORDER BY total_bookings DESC;

-- 4. Venues with more than 3 bookings.
SELECT v.venue_id, v.name, COUNT(b.booking_id) AS total_bookings
FROM Venue v
JOIN Court c ON c.venue_id = v.venue_id
JOIN Booking b ON b.court_id = c.court_id
GROUP BY v.venue_id, v.name
HAVING COUNT(b.booking_id) > 3;

-- 5. Booking details: player + court + venue.
SELECT b.booking_id, p.name AS player_name, p.phone,
       c.sport, v.name AS venue_name, v.city,
       b.booking_date, b.start_time, b.end_time, b.amount, b.status
FROM Booking b
JOIN Player p ON p.player_id = b.player_id
JOIN Court c ON c.court_id = b.court_id
JOIN Venue v ON v.venue_id = c.venue_id
ORDER BY b.booking_date, b.start_time;

-- 6. Courts that have never been booked.
SELECT c.court_id, v.name AS venue_name, c.sport, c.price_per_hour
FROM Court c
JOIN Venue v ON v.venue_id = c.venue_id
LEFT JOIN Booking b ON b.court_id = c.court_id
WHERE b.booking_id IS NULL;

-- 7. Players who booked more than the average number of bookings.
SELECT p.player_id, p.name, COUNT(b.booking_id) AS booking_count
FROM Player p
JOIN Booking b ON b.player_id = p.player_id
GROUP BY p.player_id, p.name
HAVING COUNT(b.booking_id) >
    (SELECT AVG(player_booking_count)
     FROM (SELECT COUNT(*) AS player_booking_count
           FROM Booking GROUP BY player_id) AS booking_counts);

-- 8. Players who played both badminton and football.
SELECT p.player_id, p.name
FROM Player p
WHERE p.player_id IN (
    SELECT b.player_id FROM Booking b
    JOIN Court c ON c.court_id = b.court_id
    WHERE LOWER(c.sport) = 'badminton' AND b.status = 'Confirmed'
)
AND p.player_id IN (
    SELECT b.player_id FROM Booking b
    JOIN Court c ON c.court_id = b.court_id
    WHERE LOWER(c.sport) = 'football' AND b.status = 'Confirmed'
);

-- 9. Demonstrate duplicate-slot rejection.
-- Run this after checking the sample data. It should fail with duplicate key error 1062.
-- The same court/date/start_time already exists in the sample data.
-- INSERT INTO Booking (court_id, player_id, booking_date, start_time, end_time, amount)
-- VALUES (1, 1, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:00:00', '10:00:00', 400.00);

-- 10. Create the required view.
CREATE OR REPLACE VIEW vw_venue_revenue AS
SELECT v.venue_id, v.name AS venue_name, v.city,
       COALESCE(SUM(CASE WHEN b.status = 'Confirmed' THEN b.amount ELSE 0 END), 0) AS total_revenue
FROM Venue v
LEFT JOIN Court c ON c.venue_id = v.venue_id
LEFT JOIN Booking b ON b.court_id = c.court_id
GROUP BY v.venue_id, v.name, v.city;

SELECT * FROM vw_venue_revenue;

-- BONUS: Rank venues by revenue within each city.
SELECT city, venue_name, total_revenue,
       RANK() OVER (PARTITION BY city ORDER BY total_revenue DESC) AS revenue_rank
FROM vw_venue_revenue;
