CREATE DATABASE rfid_attendance;
USE rfid_attendance;


-- Table to store student information
CREATE TABLE students (
    uid VARCHAR(20) PRIMARY KEY,
    student_number VARCHAR(20) NOT NULL,
    name VARCHAR(100) NOT NULL,
    major VARCHAR(50) NOT NULL
);

-- Table to log daily attendance
CREATE TABLE attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,   
    class_name VARCHAR(100) NOT NULL,
    student_number VARCHAR(20) NOT NULL,
    name VARCHAR(100) NOT NULL,
    major VARCHAR(50) NOT NULL,
    scan_date DATE NOT NULL,
    scan_time TIME NOT NULL,
    status VARCHAR(20) NOT NULL
);


-- Example: Add some student cards (Add up to 3000+ here!)
INSERT INTO students (uid, student_number, name, major) VALUES
('B4 1C 17 07', '2024-CSE-046', 'Ei Than Thar Oo', 'CSE'),
('27 C9 79 08', '2024-CSE-055', 'Yoon Wadi Khin', 'CSE'),
('3D A8 51 C2', '2024-CSE-054', 'Hmue Thet Ko Ko', 'CSE'),
('6D E8 7F C2', '2024-CSE-036', 'Shwe Sin May Myint', 'CSE'),
('ED BD 43 C2', '2024-CSE-044', 'May Thu Nanda', 'CSE'),
('4D 9E 43 C2', '2024-CSE-053', 'Khaing Zar Thant', 'CSE'),
('2D E0 68 C2', '2024-CSE-045', 'Shin Yupar Thant', 'CSE');

SELECT * FROM attendance WHERE scan_date = CURDATE();