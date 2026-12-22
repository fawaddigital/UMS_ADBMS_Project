-- ============================================================================
-- UNIVERSITY MANAGEMENT SYSTEM (UMS) - COMPLETE ADBMS IMPLEMENTATION
-- Institute: UIIT, PMAS-Arid Agriculture University, Rawalpindi
-- Group Members:
--   1. Umer Hayat (24-Arid-998) - Project Lead
--   2. Fawad Ali (24-Arid-910) - Database / SQL
--   3. Abdullah Gull (24-Arid-878) - UI / Testing
-- ============================================================================

DROP DATABASE IF EXISTS ums_adbms;
CREATE DATABASE ums_adbms;
USE ums_adbms;

-- ============================================================================
-- 1. TABLES & CONSTRAINTS (3NF Normalized Schema)
-- ============================================================================

CREATE TABLE Departments (
    dept_id INT AUTO_INCREMENT PRIMARY KEY,
    dept_code VARCHAR(10) NOT NULL UNIQUE,
    dept_name VARCHAR(100) NOT NULL UNIQUE,
    hod_name VARCHAR(100) NOT NULL
);

CREATE TABLE Users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role ENUM('Admin', 'Accountant', 'Registrar') DEFAULT 'Admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    reg_no VARCHAR(20) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(20),
    semester INT NOT NULL CHECK (semester BETWEEN 1 AND 8),
    dept_id INT NOT NULL,
    status ENUM('Active', 'Graduated', 'Suspended') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_student_dept FOREIGN KEY (dept_id) REFERENCES Departments(dept_id) ON DELETE RESTRICT
);

CREATE TABLE Faculty (
    faculty_id INT AUTO_INCREMENT PRIMARY KEY,
    emp_code VARCHAR(20) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    designation VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    dept_id INT NOT NULL,
    CONSTRAINT fk_faculty_dept FOREIGN KEY (dept_id) REFERENCES Departments(dept_id) ON DELETE RESTRICT
);

CREATE TABLE Courses (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    course_code VARCHAR(15) NOT NULL UNIQUE,
    course_title VARCHAR(100) NOT NULL,
    credit_hours INT NOT NULL CHECK (credit_hours BETWEEN 1 AND 4),
    dept_id INT NOT NULL,
    faculty_id INT NOT NULL,
    CONSTRAINT fk_course_dept FOREIGN KEY (dept_id) REFERENCES Departments(dept_id) ON DELETE RESTRICT,
    CONSTRAINT fk_course_faculty FOREIGN KEY (faculty_id) REFERENCES Faculty(faculty_id) ON DELETE RESTRICT
);

CREATE TABLE Enrollments (
    enrollment_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    semester_term VARCHAR(20) NOT NULL,
    enrolled_date DATE DEFAULT (CURRENT_DATE),
    UNIQUE KEY uq_student_course_term (student_id, course_id, semester_term),
    CONSTRAINT fk_enroll_student FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE,
    CONSTRAINT fk_enroll_course FOREIGN KEY (course_id) REFERENCES Courses(course_id) ON DELETE CASCADE
);

CREATE TABLE Attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    enrollment_id INT NOT NULL,
    class_date DATE NOT NULL,
    status ENUM('Present', 'Absent', 'Late') NOT NULL,
    UNIQUE KEY uq_enroll_date (enrollment_id, class_date),
    CONSTRAINT fk_att_enroll FOREIGN KEY (enrollment_id) REFERENCES Enrollments(enrollment_id) ON DELETE CASCADE
);

CREATE TABLE Fees (
    fee_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    semester_term VARCHAR(20) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL CHECK (amount > 0),
    due_date DATE NOT NULL,
    paid_date DATE NULL,
    status ENUM('Unpaid', 'Paid') DEFAULT 'Unpaid',
    CONSTRAINT fk_fee_student FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE
);

-- Audit Table for Trigger Logging
CREATE TABLE System_Audit_Log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    table_name VARCHAR(50),
    action_type VARCHAR(20),
    record_id INT,
    description TEXT,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 2. INDEXING (Performance Optimization for Search & Joins)
-- ============================================================================
CREATE INDEX idx_student_name ON Students(full_name);
CREATE INDEX idx_student_dept ON Students(dept_id);
CREATE INDEX idx_fee_status ON Fees(status);
CREATE INDEX idx_attendance_date ON Attendance(class_date);

-- ============================================================================
-- 3. TRIGGERS (Automated Integrity & Auditing)
-- ============================================================================
DELIMITER //

-- Trigger 1: Auto-generate initial Semester Fee challan when a new Student is added
CREATE TRIGGER trg_after_student_insert
AFTER INSERT ON Students
FOR EACH ROW
BEGIN
    INSERT INTO Fees (student_id, semester_term, amount, due_date, status)
    VALUES (NEW.student_id, CONCAT('Semester-', NEW.semester), 45000.00, DATE_ADD(CURRENT_DATE, INTERVAL 15 DAY), 'Unpaid');

    INSERT INTO System_Audit_Log (table_name, action_type, record_id, description)
    VALUES ('Students', 'INSERT', NEW.student_id, CONCAT('Registered student ', NEW.reg_no, ' and generated initial fee challan.'));
END //

-- Trigger 2: Log fee payment confirmation when status changes to Paid
CREATE TRIGGER trg_after_fee_update
AFTER UPDATE ON Fees
FOR EACH ROW
BEGIN
    IF OLD.status = 'Unpaid' AND NEW.status = 'Paid' THEN
        INSERT INTO System_Audit_Log (table_name, action_type, record_id, description)
        VALUES ('Fees', 'UPDATE', NEW.fee_id, CONCAT('Fee ID ', NEW.fee_id, ' marked PAID for Student ID ', NEW.student_id));
    END IF;
END //

DELIMITER ;

-- ============================================================================
-- 4. VIEWS (Simplified Reporting & Data Abstraction)
-- ============================================================================

-- View 1: Comprehensive Student Directory with Department
CREATE VIEW vw_student_details AS
SELECT s.student_id, s.reg_no, s.full_name, s.email, s.semester, s.status, d.dept_code, d.dept_name
FROM Students s
JOIN Departments d ON s.dept_id = d.dept_id;

-- View 2: Student Fee Status Report (Paid vs Unpaid)
CREATE VIEW vw_student_fee_report AS
SELECT f.fee_id, s.reg_no, s.full_name, d.dept_code, f.semester_term, f.amount, f.due_date, f.paid_date, f.status
FROM Fees f
JOIN Students s ON f.student_id = s.student_id
JOIN Departments d ON s.dept_id = d.dept_id;

-- View 3: Class Attendance Percentage Summary
CREATE VIEW vw_attendance_summary AS
SELECT 
    s.reg_no,
    s.full_name AS student_name,
    c.course_code,
    c.course_title,
    COUNT(a.attendance_id) AS total_classes,
    SUM(CASE WHEN a.status IN ('Present', 'Late') THEN 1 ELSE 0 END) AS attended_classes,
    ROUND(IFNULL((SUM(CASE WHEN a.status IN ('Present', 'Late') THEN 1 ELSE 0 END) / NULLIF(COUNT(a.attendance_id), 0)) * 100, 0), 2) AS attendance_percentage
FROM Enrollments e
JOIN Students s ON e.student_id = s.student_id
JOIN Courses c ON e.course_id = c.course_id
LEFT JOIN Attendance a ON e.enrollment_id = a.enrollment_id
GROUP BY e.enrollment_id, s.reg_no, s.full_name, c.course_code, c.course_title;

-- ============================================================================
-- 5. STORED PROCEDURES & TRANSACTIONS (ACID Compliance)
-- ============================================================================
DELIMITER //

-- Stored Procedure 1: Enroll Student with Transaction Control
CREATE PROCEDURE sp_EnrollStudent(
    IN p_student_id INT,
    IN p_course_id INT,
    IN p_term VARCHAR(20)
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;
        INSERT INTO Enrollments (student_id, course_id, semester_term)
        VALUES (p_student_id, p_course_id, p_term);

        INSERT INTO System_Audit_Log (table_name, action_type, record_id, description)
        VALUES ('Enrollments', 'INSERT', LAST_INSERT_ID(), CONCAT('Enrolled Student ', p_student_id, ' in Course ', p_course_id));
    COMMIT;
END //

-- Stored Procedure 2: Process Fee Payment Atomically
CREATE PROCEDURE sp_PayStudentFee(
    IN p_fee_id INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;
        UPDATE Fees
        SET status = 'Paid', paid_date = CURRENT_DATE
        WHERE fee_id = p_fee_id AND status = 'Unpaid';
    COMMIT;
END //

DELIMITER ;

-- ============================================================================
-- 6. SEED DATA (Sample Records for Immediate Testing & Demo)
-- ============================================================================

INSERT INTO Departments (dept_code, dept_name, hod_name) VALUES
('CS', 'University Institute of Information Technology (UIIT)', 'Dr. Kashif Sattar'),
('SE', 'Software Engineering', 'Dr. Nadia Khan'),
('IT', 'Information Technology', 'Dr. Tariq Mahmood');

INSERT INTO Users (username, password_hash, full_name, role) VALUES
('admin', SHA2('admin123', 256), 'Umer Hayat', 'Admin'),
('fawad', SHA2('fawad123', 256), 'Fawad Ali', 'Registrar'),
('abdullah', SHA2('abdullah123', 256), 'Abdullah Gull', 'Accountant');

INSERT INTO Faculty (emp_code, full_name, designation, email, dept_id) VALUES
('FAC-101', 'Dr. Imran Qureshi', 'Associate Professor', 'imran.q@uaar.edu.pk', 1),
('FAC-102', 'Prof. Ayesha Siddiqui', 'Assistant Professor', 'ayesha.s@uaar.edu.pk', 1),
('FAC-103', 'Mr. Bilal Ahmed', 'Lecturer', 'bilal.a@uaar.edu.pk', 2);

-- Inserting Students automatically fires trg_after_student_insert (creates Unpaid Fees!)
INSERT INTO Students (reg_no, full_name, email, phone, semester, dept_id) VALUES
('24-Arid-998', 'Umer Hayat', 'umer.998@students.uaar.edu.pk', '0300-1111998', 5, 1),
('24-Arid-910', 'Fawad Ali', 'fawad.910@students.uaar.edu.pk', '0300-1111910', 5, 1),
('24-Arid-878', 'Abdullah Gull', 'abdullah.878@students.uaar.edu.pk', '0300-1111878', 5, 1),
('24-Arid-905', 'Hamza Tariq', 'hamza.905@students.uaar.edu.pk', '0300-1111905', 3, 2);

INSERT INTO Courses (course_code, course_title, credit_hours, dept_id, faculty_id) VALUES
('CS-301', 'Advanced Database Management Systems', 4, 1, 1),
('CS-305', 'Operating Systems', 3, 1, 2),
('SE-202', 'Software Requirements Engineering', 3, 2, 3);

-- Enroll Students via Stored Procedure
CALL sp_EnrollStudent(1, 1, 'Fall-2026');
CALL sp_EnrollStudent(2, 1, 'Fall-2026');
CALL sp_EnrollStudent(3, 1, 'Fall-2026');
CALL sp_EnrollStudent(1, 2, 'Fall-2026');

-- Sample Attendance
INSERT INTO Attendance (enrollment_id, class_date, status) VALUES
(1, '2026-12-01', 'Present'),
(1, '2026-12-03', 'Present'),
(2, '2026-12-01', 'Present'),
(2, '2026-12-03', 'Absent'),
(3, '2026-12-01', 'Late');

-- Mark Student 1 Fee Paid via Stored Procedure
CALL sp_PayStudentFee(1);

-- ============================================================================
-- 7. DATABASE SECURITY (Principle of Least Privilege)
-- ============================================================================
CREATE USER IF NOT EXISTS 'ums_app_user'@'localhost' IDENTIFIED BY 'UmsSecure@2026';
GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE ON ums_adbms.* TO 'ums_app_user'@'localhost';
FLUSH PRIVILEGES;
