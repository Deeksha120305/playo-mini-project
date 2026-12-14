USE playo_mini;

INSERT INTO Venue (name, city) VALUES
('Smash Arena', 'Bengaluru'),
('PlayZone Sports', 'Bengaluru'),
('Champions Turf', 'Bengaluru'),
('Elite Sports Club', 'Mysuru');

INSERT INTO Court (venue_id, sport, price_per_hour) VALUES
(1, 'Badminton', 400.00),
(1, 'Badminton', 450.00),
(2, 'Football', 1200.00),
(2, 'Basketball', 700.00),
(3, 'Football', 1500.00),
(4, 'Badminton', 350.00),
(3, 'Badminton', 500.00);

INSERT INTO Player (name, phone) VALUES
('Rahul', '9876543210'),
('Priya', '9876543211'),
('Arjun', '9876543212'),
('Sneha', '9876543213'),
('Kiran', '9876543214');

-- Sample bookings use dates relative to the current date so the demo remains usable.
INSERT INTO Booking
(court_id, player_id, booking_date, start_time, end_time, amount, status)
VALUES
(1, 1, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:00:00', '10:00:00', 400.00, 'Confirmed'),
(2, 2, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '10:00:00', '11:00:00', 450.00, 'Confirmed'),
(3, 3, DATE_ADD(CURDATE(), INTERVAL 2 DAY), '17:00:00', '18:00:00', 1200.00, 'Confirmed'),
(4, 4, DATE_ADD(CURDATE(), INTERVAL 2 DAY), '18:00:00', '19:00:00', 700.00, 'Confirmed'),
(5, 1, DATE_ADD(CURDATE(), INTERVAL 3 DAY), '16:00:00', '17:00:00', 1500.00, 'Confirmed'),
(1, 5, DATE_ADD(CURDATE(), INTERVAL 4 DAY), '11:00:00', '12:00:00', 400.00, 'Confirmed'),
(7, 2, DATE_ADD(CURDATE(), INTERVAL 5 DAY), '08:00:00', '09:00:00', 500.00, 'Confirmed'),
(3, 1, DATE_ADD(CURDATE(), INTERVAL 6 DAY), '19:00:00', '20:00:00', 1200.00, 'Confirmed');
