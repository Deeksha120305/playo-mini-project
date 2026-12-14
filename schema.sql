CREATE DATABASE IF NOT EXISTS playo_mini;
USE playo_mini;

CREATE TABLE IF NOT EXISTS Venue (
    venue_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS Court (
    court_id INT AUTO_INCREMENT PRIMARY KEY,
    venue_id INT NOT NULL,
    sport VARCHAR(50) NOT NULL,
    price_per_hour DECIMAL(10,2) NOT NULL,
    CONSTRAINT fk_court_venue FOREIGN KEY (venue_id)
        REFERENCES Venue(venue_id),
    CONSTRAINT chk_court_price CHECK (price_per_hour > 0)
);

CREATE TABLE IF NOT EXISTS Player (
    player_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS Booking (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    court_id INT NOT NULL,
    player_id INT NOT NULL,
    booking_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Confirmed',
    CONSTRAINT fk_booking_court FOREIGN KEY (court_id)
        REFERENCES Court(court_id),
    CONSTRAINT fk_booking_player FOREIGN KEY (player_id)
        REFERENCES Player(player_id),
    CONSTRAINT uq_court_date_start UNIQUE (court_id, booking_date, start_time),
    CONSTRAINT chk_booking_time CHECK (end_time > start_time),
    CONSTRAINT chk_booking_amount CHECK (amount > 0),
    CONSTRAINT chk_booking_status CHECK (status IN ('Confirmed', 'Cancelled'))
);

CREATE INDEX idx_venue_city ON Venue(city);
CREATE INDEX idx_court_sport ON Court(sport);
CREATE INDEX idx_booking_date ON Booking(booking_date);
