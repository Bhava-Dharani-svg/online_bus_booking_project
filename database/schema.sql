CREATE DATABASE bus_booking;
USE bus_booking;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100),
    password VARCHAR(100)
);

INSERT INTO users (username, password) VALUES ('admin', '1234');

CREATE TABLE locations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100)
);

INSERT INTO locations (name) VALUES
('Madurai'),
('Chennai'),
('Coimbatore'),
('Trichy');

CREATE TABLE buses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    source_id INT,
    destination_id INT,
    price INT
);

INSERT INTO buses (name, source_id, destination_id, price) VALUES
('Red Bus', 1, 2, 500),
('Green Bus', 1, 2, 450),
('Blue Bus', 2, 1, 550);

CREATE TABLE seats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bus_id INT,
    seat_number VARCHAR(10),
    is_booked BOOLEAN DEFAULT FALSE
);

-- Add 20 seats for each bus
INSERT INTO seats (bus_id, seat_number)
SELECT 1, CONCAT('S', n) FROM (
  SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 2  0
) numbers;

INSERT INTO seats (bus_id, seat_number)
SELECT 2, CONCAT('S', n) FROM (
  SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) numbers;


CREATE DATABASE bus_booking;
USE bus_booking;
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100),
    password VARCHAR(100)
);
INSERT INTO users (username, password) VALUES ('admin', '1234');
CREATE TABLE locations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100)
);
INSERT INTO locations (name) VALUES
('Madurai'),
('Chennai'),
('Coimbatore'),
('Trichy');

CREATE TABLE buses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    source_id INT,
    destination_id INT,
    price INT
);
INSERT INTO buses (name, source_id, destination_id, price) VALUES
('Red Bus', 1, 2, 500),
('Green Bus', 1, 2, 450),
('Blue Bus', 2, 1, 550);
CREATE TABLE seats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bus_id INT,
    seat_number VARCHAR(10),
    is_booked BOOLEAN DEFAULT FALSE
);
INSERT INTO seats (bus_id, seat_number)
SELECT 1, CONCAT('S', n) FROM (
  SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) numbers;
INSERT INTO seats (bus_id, seat_number)
SELECT 2, CONCAT('S', n) FROM (
  SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) numbers;
SHOW DATABASES;
USE bus_booking;
SHOW TABLES;
USE bus_booking;

INSERT INTO locations (name) VALUES
('Salem'),
('Erode'),
('Tirunelveli'),
('Vellore'),
('Thanjavur');


INSERT INTO buses (name, source_id, destination_id, price)
SELECT 
    CONCAT('Express Bus ', l1.name, ' to ', l2.name),
    l1.id,
    l2.id,
    FLOOR(400 + RAND()*300)
FROM locations l1
JOIN locations l2
ON l1.id != l2.id;
INSERT INTO seats (bus_id, seat_number)
SELECT b.id, CONCAT('S', n)
FROM buses b,
(
  SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) numbers;

USE bus_booking;
DELETE FROM locations;
DELETE FROM locations;
SET SQL_SAFE_UPDATES = 0;
DELETE FROM seats;
DELETE FROM buses;
DELETE FROM locations;

SET SQL_SAFE_UPDATES = 1;

SET SQL_SAFE_UPDATES = 0;

USE bus_booking;

INSERT INTO locations (name) VALUES
('Ariyalur'),
('Chengalpattu'),
('Chennai'),
('Coimbatore'),
('Cuddalore'),
('Dharmapuri'),
('Dindigul'),
('Erode'),
('Kallakurichi'),
('Kancheepuram'),
('Karur'),
('Krishnagiri'),
('Madurai'),
('Mayiladuthurai'),
('Nagapattinam'),
('Namakkal'),
('Nilgiris'),
('Perambalur'),
('Pudukkottai'),
('Ramanathapuram'),
('Ranipet'),
('Salem'),
('Sivaganga'),
('Tenkasi'),
('Thanjavur'),
('Theni'),
('Thoothukudi'),
('Tiruchirappalli'),
('Tirunelveli'),
('Tirupathur'),
('Tiruppur'),
('Tiruvallur'),
('Tiruvannamalai'),
('Tiruvarur'),
('Vellore'),
('Viluppuram'),
('Virudhunagar');

INSERT INTO buses (name, source_id, destination_id, price)
SELECT 
    CONCAT('TN Express ', l1.name, ' to ', l2.name),
    l1.id,
    l2.id,
    FLOOR(400 + RAND()*400)
FROM locations l1
JOIN locations l2
ON l1.id != l2.id;

INSERT INTO seats (bus_id, seat_number)
SELECT b.id, CONCAT('S', n)
FROM buses b,
(
  SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) numbers;
INSERT INTO buses (name, source_id, destination_id, price)
SELECT 
    CONCAT('Super Deluxe ', l1.name, ' to ', l2.name),
    l1.id,
    l2.id,
    FLOOR(400 + RAND()*400)
FROM locations l1
JOIN locations l2
ON l1.id != l2.id;
INSERT INTO buses (name, source_id, destination_id, price)
SELECT 
    CONCAT('Ultra AC ', l1.name, ' to ', l2.name),
    l1.id,
    l2.id,
    FLOOR(500 + RAND()*500)
FROM locations l1
JOIN locations l2
ON l1.id != l2.id;
INSERT INTO buses (name, source_id, destination_id, price)
SELECT 
    CONCAT('Sleeper ', l1.name, ' to ', l2.name),
    l1.id,
    l2.id,
    FLOOR(600 + RAND()*600)
FROM locations l1
JOIN locations l2
ON l1.id != l2.id;
INSERT INTO buses (name, source_id, destination_id, price)
SELECT 
    CONCAT('Semi Sleeper ', l1.name, ' to ', l2.name),
    l1.id,
    l2.id,
    FLOOR(450 + RAND()*450)
FROM locations l1
JOIN locations l2
ON l1.id != l2.id;
INSERT INTO seats (bus_id, seat_number)
SELECT b.id, CONCAT('S', n)
FROM buses b
LEFT JOIN seats s ON b.id = s.bus_id
JOIN (
  SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
  UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
  UNION SELECT 11 UNION SELECT 12 UNION SELECT 13 UNION SELECT 14 UNION SELECT 15
  UNION SELECT 16 UNION SELECT 17 UNION SELECT 18 UNION SELECT 19 UNION SELECT 20
) numbers
WHERE s.id IS NULL;

