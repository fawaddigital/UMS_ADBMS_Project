# University Management System (UMS) — ADBMS Project

A full-stack **University Management System** built for the **Advanced Database Management System (ADBMS)** course at the **University Institute of Information Technology (UIIT), PMAS-Arid Agriculture University, Rawalpindi**.

It pairs a normalized **MySQL** database (3NF schema, triggers, views, stored procedures, ACID transactions, indexes, and least-privilege DB security) with a **Python Flask** + **Bootstrap 5** web application.

---

## Project Structure

```text
UMS_ADBMS_Project/
├── database/
│   └── ums_adbms.sql                  # Full MySQL schema, triggers, views, procedures, seed data & DB user
├── webapp/
│   ├── app.py                         # Flask web application (dashboard, students, courses, attendance, fees, audit)
│   └── requirements.txt               # Python dependencies (flask, mysql-connector-python)
├── docs/
│   ├── UMS_ER_Diagram.png             # Entity-Relationship diagram
│   ├── UMS_Project_Documentation.pdf  # Project documentation
│   ├── UMS_ADBMS_Lab_Manual.pdf       # Lab manual reference
│   ├── UMS_ADBMS_Presentation.pptx    # Presentation slides
│   ├── Presentation_Slides_Outline.md # 7-slide presentation outline
│   └── assignment-3-4.docx            # Assignment document
└── .vscode/
    └── settings.json
```

---

## Tech Stack

- **Database:** MySQL (InnoDB)
- **Backend:** Python 3, Flask, `mysql-connector-python`
- **Frontend:** HTML5, Bootstrap 5 (CDN)

---

## Database Architecture & ADBMS Features

### 1. 3NF Normalized Schema (`database/ums_adbms.sql`)
- `Departments` — Department codes, names, and HODs
- `Users` — Application accounts (`Admin`, `Accountant`, `Registrar`) with `SHA2` password hashing
- `Students` — Student profiles with `CHECK (semester BETWEEN 1 AND 8)` and foreign key to `Departments` (`ON DELETE RESTRICT`)
- `Faculty` — Faculty members linked to `Departments`
- `Courses` — Course catalog with credit hour constraints (`1–4`) linked to `Departments` and `Faculty`
- `Enrollments` — Student-course-term mapping with unique constraint `uq_student_course_term`
- `Attendance` — Daily class attendance (`Present`, `Absent`, `Late`) with unique constraint `uq_enroll_date`
- `Fees` — Semester fee challans (`Unpaid`, `Paid`) with `CHECK (amount > 0)`
- `System_Audit_Log` — Automated audit trail populated by triggers and stored procedures

### 2. Indexing
- `idx_student_name` on `Students(full_name)`
- `idx_student_dept` on `Students(dept_id)`
- `idx_fee_status` on `Fees(status)`
- `idx_attendance_date` on `Attendance(class_date)`

### 3. Triggers
- `trg_after_student_insert` — Automatically generates an initial `Unpaid` fee challan (`45000.00`, due in 15 days) and writes an entry to `System_Audit_Log` whenever a student is registered.
- `trg_after_fee_update` — Logs a payment confirmation to `System_Audit_Log` when a fee record transitions from `Unpaid` to `Paid`.

### 4. Views
- `vw_student_details` — Student directory joined with department details
- `vw_student_fee_report` — Paid/unpaid fee report per student and department
- `vw_attendance_summary` — Aggregated attendance counts and attendance percentage per student and course

### 5. Stored Procedures & ACID Transactions
- `sp_EnrollStudent(p_student_id, p_course_id, p_term)` — Atomically enrolls a student and records an audit log inside a transaction with `COMMIT` / `ROLLBACK`.
- `sp_PayStudentFee(p_fee_id)` — Atomically marks an `Unpaid` fee challan as `Paid` with `CURRENT_DATE`.

### 6. Database Security
- Creates a dedicated least-privilege MySQL user `'ums_app_user'@'localhost'` granted only `SELECT, INSERT, UPDATE, DELETE, EXECUTE` on `ums_adbms.*`.

---

## ER Diagram

![UMS ER Diagram](docs/UMS_ER_Diagram.png)

---

## Setup & Running Locally

### Prerequisites
- Python 3.8+
- MySQL Server (e.g., MySQL 8.0)

### 1. Initialize the Database
Run `database/ums_adbms.sql` in MySQL Workbench or via the MySQL CLI:

```bash
mysql -u root -p < database/ums_adbms.sql
```

This creates the `ums_adbms` database, all tables, triggers, views, stored procedures, sample seed data, and the `ums_app_user` account.

### 2. Install Python Dependencies
```bash
cd webapp
pip install -r requirements.txt
```

### 3. Run the Flask App
```bash
python app.py
```

Open your browser and go to: **http://127.0.0.1:5000**

---

## Web Application Pages

| Route | Description |
| :--- | :--- |
| `/` | Dashboard with live counts (students, faculty, courses, unpaid challans) |
| `/students` | Register students (fires fee/audit trigger) & search directory (`vw_student_details`) |
| `/courses` | Course catalog & atomic student enrollment (`sp_EnrollStudent`) |
| `/attendance` | Mark attendance & view live attendance percentages (`vw_attendance_summary`) |
| `/fees` | View fee challans (`vw_student_fee_report`) & mark fees paid (`sp_PayStudentFee`) |
| `/reports` | Live trigger & transaction audit trail (`System_Audit_Log`) |

---

## Project Team — UIIT (PMAS-AAUR)

| Name | Registration No. | Role |
| :--- | :--- | :--- |
| **Umer Hayat** | `24-Arid-998` | Project Lead |
| **Fawad Ali** | `24-Arid-910` | Database / SQL |
| **Abdullah Gull** | `24-Arid-878` | UI / Testing |
