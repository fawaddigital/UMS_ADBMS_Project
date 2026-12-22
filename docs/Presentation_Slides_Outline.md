# UMS Presentation Slides Outline (7 Slides - Ready for PowerPoint/Google Slides)

## Slide 1: Title Slide
- **Title:** University Management System (UMS)
- **Subtitle:** Advanced Database Management System (ADBMS) Semester Project
- **Institute:** University Institute of Information Technology (UIIT), PMAS-AAUR
- **Group Members:**
  - Umer Hayat (24-Arid-998) — Project Lead
  - Fawad Ali (24-Arid-910) — Database / SQL
  - Abdullah Gull (24-Arid-878) — UI / Testing

## Slide 2: Problem Statement & Objectives
- **Problem:** Manual paper records cause data redundancy, slow student/fee searches, and attendance calculation errors.
- **Solution:** A centralized MySQL + Web application for UIIT admin staff to manage records, automate fee challans, and generate instant reports.

## Slide 3: Database Schema & Normalization (3NF)
- **8 Core Entities + Audit Log:** Departments, Users, Students, Faculty, Courses, Enrollments, Attendance, Fees, System_Audit_Log.
- **Integrity:** Primary Keys, Foreign Keys (`ON DELETE CASCADE/RESTRICT`), `CHECK` constraints, and `UNIQUE` registration numbers.

## Slide 4: Advanced DBMS Features Implemented
1. **Triggers:** Auto-generates Rs. 45,000 fee challan on student admission & logs fee payments.
2. **Stored Procedures & Transactions:** Atomic enrollment (`sp_EnrollStudent`) & fee payment (`sp_PayStudentFee`) with `COMMIT` / `ROLLBACK`.
3. **Views:** Pre-joined views (`vw_student_fee_report`, `vw_attendance_summary`) for fast reporting.
4. **Indexing & Security:** B-Tree indexes on search columns + dedicated `ums_app_user` role with SHA-256 password hashing.

## Slide 5: System Architecture & Tech Stack
- **Database:** MySQL 8.0 (InnoDB Engine)
- **Backend:** Python Flask (`mysql-connector-python`)
- **Frontend:** HTML5 & Bootstrap 5

## Slide 6: Live Project Demonstration
- Switch to browser (`http://127.0.0.1:5000`) and show:
  1. Adding a student -> Show auto-generated Fee Challan & Audit Log.
  2. Enrolling student in a course -> Show Stored Procedure execution.
  3. Marking Attendance -> Show live Attendance Percentage View.
  4. Marking Fee Paid -> Show Transaction update & Audit Log entry.

## Slide 7: Conclusion & Q/A
- **Outcome:** Achieved a normalized, ACID-compliant, secure University Management System.
- **Thank You — Questions?**
