-- Create database
CREATE DATABASE IF NOT EXISTS bus_booking;
USE bus_booking;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    mobile VARCHAR(15) UNIQUE NOT NULL,
    email VARCHAR(100),
    password VARCHAR(100),
    role ENUM('customer', 'admin') DEFAULT 'customer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert admin user (password: admin123)
INSERT INTO users (name, mobile, email, password, role) 
VALUES ('Admin User', '9876543210', 'admin@busbooking.com', 'admin123', 'admin');

-- Locations table
CREATE TABLE IF NOT EXISTS locations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(10)
);

-- Insert locations
INSERT INTO locations (name, code) VALUES 
('Chennai', 'CHE'),
('Bangalore', 'BLR'),
('Mumbai', 'BOM'),
('Delhi', 'DEL'),
('Hyderabad', 'HYD'),
('Kolkata', 'KOL'),
('Coimbatore', 'CBE'),
('Madurai', 'MDU'),
('Pune', 'PUN'),
('Ahmedabad', 'AHM');

-- Buses table
CREATE TABLE IF NOT EXISTS buses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    source_id INT,
    destination_id INT,
    price DECIMAL(10,2),
    bus_type VARCHAR(50),
    departure_time TIME,
    arrival_time TIME,
    duration VARCHAR(20),
    total_seats INT,
    FOREIGN KEY (source_id) REFERENCES locations(id),
    FOREIGN KEY (destination_id) REFERENCES locations(id)
);

-- Insert sample buses
INSERT INTO buses (name, source_id, destination_id, price, bus_type, departure_time, arrival_time, duration, total_seats) VALUES
('KPN Travels', 1, 2, 850.00, 'AC Sleeper', '22:30:00', '06:30:00', '8h', 40),
('SRS Travels', 1, 2, 750.00, 'Non-AC Seater', '21:00:00', '05:00:00', '8h', 45),
('VRL Logistics', 2, 1, 900.00, 'AC Sleeper', '23:00:00', '07:00:00', '8h', 40),
('Orange Tours', 3, 4, 1200.00, 'AC Seater', '20:30:00', '07:30:00', '11h', 50),
('Sharma Travels', 4, 3, 1150.00, 'AC Sleeper', '21:00:00', '06:00:00', '9h', 42),
('National Travels', 1, 3, 1500.00, 'AC Sleeper', '19:00:00', '07:00:00', '12h', 45),
('Southern Railway', 1, 7, 650.00, 'Non-AC Seater', '23:30:00', '05:30:00', '6h', 50),
('Parveen Travels', 2, 5, 950.00, 'AC Seater', '22:00:00', '06:00:00', '8h', 48);

-- Seats table
CREATE TABLE IF NOT EXISTS seats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bus_id INT,
    seat_number VARCHAR(5),
    is_booked BOOLEAN DEFAULT FALSE,
    booked_by INT,
    booking_id INT,
    FOREIGN KEY (bus_id) REFERENCES buses(id),
    FOREIGN KEY (booked_by) REFERENCES users(id)
);

-- Procedure to generate seats
DELIMITER //
CREATE PROCEDURE generate_seats(IN bus_id_param INT, IN total_seats_param INT)
BEGIN
    DECLARE i INT DEFAULT 1;
    WHILE i <= total_seats_param DO
        INSERT INTO seats (bus_id, seat_number, is_booked) 
        VALUES (bus_id_param, CAST(i AS CHAR), FALSE);
        SET i = i + 1;
    END WHILE;
END//
DELIMITER ;

-- Generate seats for all buses
CALL generate_seats(1, 40);
CALL generate_seats(2, 45);
CALL generate_seats(3, 40);
CALL generate_seats(4, 50);
CALL generate_seats(5, 42);
CALL generate_seats(6, 45);
CALL generate_seats(7, 50);
CALL generate_seats(8, 48);

-- Bookings table
CREATE TABLE IF NOT EXISTS bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_number VARCHAR(50) UNIQUE,
    user_id INT,
    bus_id INT,
    total_amount DECIMAL(10,2),
    passenger_count INT,
    booking_date DATETIME,
    travel_date DATE,
    status VARCHAR(20) DEFAULT 'confirmed',
    payment_status VARCHAR(20) DEFAULT 'pending',
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (bus_id) REFERENCES buses(id)
);

-- Passengers table
CREATE TABLE IF NOT EXISTS passengers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT,
    seat_number VARCHAR(5),
    passenger_name VARCHAR(100),
    passenger_age INT,
    passenger_gender VARCHAR(10),
    FOREIGN KEY (booking_id) REFERENCES bookings(id)
);

-- Messages table
CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    message TEXT,
    created_at DATETIME,
    is_read BOOLEAN DEFAULT FALSE
);