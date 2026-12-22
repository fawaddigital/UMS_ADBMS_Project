"""
University Management System (UMS) - Full-Stack Web Application
Backend: Python Flask + MySQL Connector
Frontend: Bootstrap 5 (Embedded Templates for Zero-Setup Execution)
"""
from flask import Flask, render_template_string, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
import hashlib

app = Flask(__name__)
app.secret_key = 'ums_uiit_secret_key'

DB_CONFIG = {
    'host': 'localhost',
    'user': 'ums_app_user',      # Uses restricted DB user created in Section 7
    'password': 'UmsSecure@2026',
    'database': 'ums_adbms'
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

BASE_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>UMS - UIIT PMAS-AAUR</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body class="bg-light">
<nav class="navbar navbar-expand-lg navbar-dark bg-success mb-4">
  <div class="container">
    <a class="navbar-brand fw-bold" href="/">UIIT University Management System</a>
    <div class="navbar-nav">
      <a class="nav-link" href="/">Dashboard</a>
      <a class="nav-link" href="/students">Students</a>
      <a class="nav-link" href="/courses">Courses & Enrollments</a>
      <a class="nav-link" href="/attendance">Attendance</a>
      <a class="nav-link" href="/fees">Fees</a>
      <a class="nav-link" href="/reports">Reports & Audit</a>
    </div>
  </div>
</nav>
<div class="container">
  {% with messages = get_flashed_messages(with_categories=true) %}
    {% if messages %}
      {% for category, message in messages %}
        <div class="alert alert-{{ category }} alert-dismissible fade show">{{ message }}</div>
      {% endfor %}
    {% endif %}
  {% endwith %}
  {{ content | safe }}
</div>
</body>
</html>
"""

@app.route('/')
def index():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT COUNT(*) AS c FROM Students")
    s_count = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) AS c FROM Faculty")
    f_count = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) AS c FROM Courses")
    c_count = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) AS c FROM Fees WHERE status='Unpaid'")
    unpaid_count = cur.fetchone()['c']
    cur.close()
    conn.close()

    body = f"""
    <div class="row g-3 mb-4">
      <div class="col-md-3"><div class="card text-bg-primary"><div class="card-body"><h5>Total Students</h5><h2>{s_count}</h2></div></div></div>
      <div class="col-md-3"><div class="card text-bg-info"><div class="card-body"><h5>Total Faculty</h5><h2>{f_count}</h2></div></div></div>
      <div class="col-md-3"><div class="card text-bg-secondary"><div class="card-body"><h5>Active Courses</h5><h2>{c_count}</h2></div></div></div>
      <div class="col-md-3"><div class="card text-bg-warning"><div class="card-body"><h5>Unpaid Challans</h5><h2>{unpaid_count}</h2></div></div></div>
    </div>
    <div class="card shadow-sm">
      <div class="card-header fw-bold">ADBMS Project Group - UIIT (PMAS-AAUR)</div>
      <div class="card-body">
        <p><strong>Group Leader:</strong> Umer Hayat (24-Arid-998) — Project Lead</p>
        <p><strong>Member 2:</strong> Fawad Ali (24-Arid-910) — Database / SQL</p>
        <p><strong>Member 3:</strong> Abdullah Gull (24-Arid-878) — UI / Testing</p>
        <p class="text-muted mb-0">Active ADBMS Features: 3NF Tables, Views, Indexes, Triggers, Stored Procedures, ACID Transactions, and Role-Based DB Security.</p>
      </div>
    </div>
    """
    return render_template_string(BASE_HTML, content=body)

@app.route('/students', methods=['GET', 'POST'])
def students():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    if request.method == 'POST':
        try:
            cur.execute(
                "INSERT INTO Students (reg_no, full_name, email, phone, semester, dept_id) VALUES (%s,%s,%s,%s,%s,%s)",
                (request.form['reg_no'], request.form['full_name'], request.form['email'],
                 request.form['phone'], request.form['semester'], request.form['dept_id'])
            )
            conn.commit()
            flash("Student added! Trigger automatically generated initial fee challan & audit log.", "success")
        except Error as e:
            conn.rollback()
            flash(f"Database Error: {e}", "danger")

    q = request.args.get('q', '')
    if q:
        cur.execute("SELECT * FROM vw_student_details WHERE full_name LIKE %s OR reg_no LIKE %s", (f"%{q}%", f"%{q}%"))
    else:
        cur.execute("SELECT * FROM vw_student_details")
    rows = cur.fetchall()
    cur.execute("SELECT * FROM Departments")
    depts = cur.fetchall()
    cur.close()
    conn.close()

    dept_opts = "".join([f"<option value='{d['dept_id']}'>{d['dept_code']} - {d['dept_name']}</option>" for d in depts])
    table_rows = "".join([f"<tr><td>{r['reg_no']}</td><td>{r['full_name']}</td><td>{r['email']}</td><td>{r['dept_code']}</td><td>{r['semester']}</td><td>{r['status']}</td></tr>" for r in rows])

    body = f"""
    <div class="row">
      <div class="col-md-4">
        <div class="card shadow-sm mb-4">
          <div class="card-header fw-bold">Add New Student (Fires Trigger)</div>
          <div class="card-body">
            <form method="POST">
              <input class="form-control mb-2" name="reg_no" placeholder="Reg No (e.g. 24-Arid-950)" required>
              <input class="form-control mb-2" name="full_name" placeholder="Full Name" required>
              <input class="form-control mb-2" name="email" type="email" placeholder="Email" required>
              <input class="form-control mb-2" name="phone" placeholder="Phone">
              <input class="form-control mb-2" name="semester" type="number" min="1" max="8" value="1" required>
              <select class="form-select mb-3" name="dept_id">{dept_opts}</select>
              <button class="btn btn-success w-100">Register Student</button>
            </form>
          </div>
        </div>
      </div>
      <div class="col-md-8">
        <form class="d-flex mb-3" method="GET">
          <input class="form-control me-2" name="q" value="{q}" placeholder="Search by Name or Reg No (Uses Index)...">
          <button class="btn btn-outline-success">Search</button>
        </form>
        <div class="card shadow-sm">
          <div class="card-header fw-bold">Student Directory (Queried via SQL View)</div>
          <table class="table table-striped mb-0">
            <thead><tr><th>Reg No</th><th>Name</th><th>Email</th><th>Dept</th><th>Sem</th><th>Status</th></tr></thead>
            <tbody>{table_rows}</tbody>
          </table>
        </div>
      </div>
    </div>
    """
    return render_template_string(BASE_HTML, content=body)

@app.route('/courses', methods=['GET', 'POST'])
def courses():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    if request.method == 'POST':
        try:
            # Calls Stored Procedure with Transaction
            cur.callproc('sp_EnrollStudent', (int(request.form['student_id']), int(request.form['course_id']), request.form['term']))
            conn.commit()
            flash("Student enrolled via Stored Procedure (ACID Transaction committed)!", "success")
        except Error as e:
            conn.rollback()
            flash(f"Enrollment Failed (Transaction Rolled Back): {e}", "danger")

    cur.execute("SELECT student_id, reg_no, full_name FROM Students")
    studs = cur.fetchall()
    cur.execute("SELECT c.*, d.dept_code, f.full_name AS faculty_name FROM Courses c JOIN Departments d ON c.dept_id=d.dept_id JOIN Faculty f ON c.faculty_id=f.faculty_id")
    crs = cur.fetchall()
    cur.close()
    conn.close()

    s_opts = "".join([f"<option value='{s['student_id']}'>{s['reg_no']} - {s['full_name']}</option>" for s in studs])
    c_opts = "".join([f"<option value='{c['course_id']}'>{c['course_code']} - {c['course_title']}</option>" for c in crs])
    c_rows = "".join([f"<tr><td>{c['course_code']}</td><td>{c['course_title']}</td><td>{c['credit_hours']}</td><td>{c['dept_code']}</td><td>{c['faculty_name']}</td></tr>" for c in crs])

    body = f"""
    <div class="row">
      <div class="col-md-4">
        <div class="card shadow-sm">
          <div class="card-header fw-bold">Enroll Student (Stored Procedure)</div>
          <div class="card-body">
            <form method="POST">
              <label class="form-label">Student</label>
              <select class="form-select mb-2" name="student_id">{s_opts}</select>
              <label class="form-label">Course</label>
              <select class="form-select mb-2" name="course_id">{c_opts}</select>
              <label class="form-label">Term</label>
              <input class="form-control mb-3" name="term" value="Fall-2026" required>
              <button class="btn btn-primary w-100">Enroll Student</button>
            </form>
          </div>
        </div>
      </div>
      <div class="col-md-8">
        <div class="card shadow-sm">
          <div class="card-header fw-bold">Available Courses</div>
          <table class="table table-striped mb-0">
            <thead><tr><th>Code</th><th>Title</th><th>Credits</th><th>Dept</th><th>Instructor</th></tr></thead>
            <tbody>{c_rows}</tbody>
          </table>
        </div>
      </div>
    </div>
    """
    return render_template_string(BASE_HTML, content=body)

@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    if request.method == 'POST':
        try:
            cur.execute("INSERT INTO Attendance (enrollment_id, class_date, status) VALUES (%s, %s, %s)",
                        (request.form['enrollment_id'], request.form['class_date'], request.form['status']))
            conn.commit()
            flash("Attendance recorded!", "success")
        except Error as e:
            conn.rollback()
            flash(f"Error: {e}", "danger")

    cur.execute("SELECT e.enrollment_id, s.reg_no, s.full_name, c.course_code FROM Enrollments e JOIN Students s ON e.student_id=s.student_id JOIN Courses c ON e.course_id=c.course_id")
    enrolls = cur.fetchall()
    cur.execute("SELECT * FROM vw_attendance_summary")
    summary = cur.fetchall()
    cur.close()
    conn.close()

    e_opts = "".join([f"<option value='{e['enrollment_id']}'>{e['reg_no']} ({e['full_name']}) - {e['course_code']}</option>" for e in enrolls])
    s_rows = "".join([f"<tr><td>{r['reg_no']}</td><td>{r['student_name']}</td><td>{r['course_code']}</td><td>{r['total_classes']}</td><td>{r['attended_classes']}</td><td><strong>{r['attendance_percentage']}%</strong></td></tr>" for r in summary])

    body = f"""
    <div class="row">
      <div class="col-md-4">
        <div class="card shadow-sm">
          <div class="card-header fw-bold">Mark Class Attendance</div>
          <div class="card-body">
            <form method="POST">
              <select class="form-select mb-2" name="enrollment_id">{e_opts}</select>
              <input class="form-control mb-2" type="date" name="class_date" required>
              <select class="form-select mb-3" name="status">
                <option value="Present">Present</option>
                <option value="Absent">Absent</option>
                <option value="Late">Late</option>
              </select>
              <button class="btn btn-success w-100">Save Attendance</button>
            </form>
          </div>
        </div>
      </div>
      <div class="col-md-8">
        <div class="card shadow-sm">
          <div class="card-header fw-bold">Attendance Percentage Report (SQL View)</div>
          <table class="table table-striped mb-0">
            <thead><tr><th>Reg No</th><th>Student</th><th>Course</th><th>Total</th><th>Attended</th><th>%</th></tr></thead>
            <tbody>{s_rows}</tbody>
          </table>
        </div>
      </div>
    </div>
    """
    return render_template_string(BASE_HTML, content=body)

@app.route('/fees', methods=['GET', 'POST'])
def fees():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    if request.method == 'POST':
        try:
            cur.callproc('sp_PayStudentFee', (int(request.form['fee_id']),))
            conn.commit()
            flash("Fee marked Paid via Stored Procedure & Trigger logged audit!", "success")
        except Error as e:
            conn.rollback()
            flash(f"Transaction Error: {e}", "danger")

    cur.execute("SELECT * FROM vw_student_fee_report")
    fee_rows = cur.fetchall()
    cur.close()
    conn.close()

    rows_html = ""
    for f in fee_rows:
        action = "<span class='badge bg-success'>Paid</span>" if f['status'] == 'Paid' else f"<form method='POST'><input type='hidden' name='fee_id' value='{f['fee_id']}'><button class='btn btn-sm btn-warning'>Mark Paid</button></form>"
        rows_html += f"<tr><td>{f['fee_id']}</td><td>{f['reg_no']}</td><td>{f['full_name']}</td><td>{f['semester_term']}</td><td>Rs. {f['amount']}</td><td>{f['due_date']}</td><td>{action}</td></tr>"

    body = f"""
    <div class="card shadow-sm">
      <div class="card-header fw-bold">Student Fee Management (SQL View + Transaction Procedure + Update Trigger)</div>
      <table class="table table-striped mb-0">
        <thead><tr><th>ID</th><th>Reg No</th><th>Name</th><th>Term</th><th>Amount</th><th>Due Date</th><th>Status / Action</th></tr></thead>
        <tbody>{rows_html}</tbody>
      </table>
    </div>
    """
    return render_template_string(BASE_HTML, content=body)

@app.route('/reports')
def reports():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM System_Audit_Log ORDER BY log_id DESC LIMIT 20")
    logs = cur.fetchall()
    cur.close()
    conn.close()

    log_rows = "".join([f"<tr><td>{l['log_id']}</td><td>{l['table_name']}</td><td>{l['action_type']}</td><td>{l['description']}</td><td>{l['changed_at']}</td></tr>" for l in logs])
    body = f"""
    <div class="card shadow-sm">
      <div class="card-header fw-bold">Database Trigger Audit Trail (System_Audit_Log)</div>
      <table class="table table-sm table-bordered mb-0">
        <thead><tr><th>Log ID</th><th>Table</th><th>Action</th><th>Automated Trigger Description</th><th>Timestamp</th></tr></thead>
        <tbody>{log_rows}</tbody>
      </table>
    </div>
    """
    return render_template_string(BASE_HTML, content=body)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
