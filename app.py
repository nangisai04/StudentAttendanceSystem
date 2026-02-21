from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"


# ---------------- DATABASE SETUP ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    # Admin table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    # Students table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        attendance INTEGER,
        result TEXT
    )
    """)

    # Insert default admin (only once)
    cur.execute("SELECT * FROM admin")
    if cur.fetchone() is None:
        cur.execute("INSERT INTO admin (username,password) VALUES ('admin','admin123')")

    # Insert random students (only once)
    cur.execute("SELECT COUNT(*) FROM students")
    if cur.fetchone()[0] == 0:
        students = [
            ("Ravi", 80, "Pass"),
            ("Sita", 90, "Pass"),
            ("Arjun", 60, "Fail"),
            ("Pooja", 75, "Pass"),
            ("Kiran", 50, "Fail"),
            ("Anjali", 88, "Pass"),
            ("Rahul", 70, "Fail"),
            ("Sneha", 95, "Pass"),
        ]
        cur.executemany("INSERT INTO students (name,attendance,result) VALUES (?,?,?)", students)

    conn.commit()
    conn.close()


# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM admin WHERE username=? AND password=?", (username, password))
        admin = cur.fetchone()
        conn.close()

        if admin:
            session["admin"] = username
            return redirect("/dashboard")
        else:
            return "❌ Wrong Username or Password"

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM students")
    total_students = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM students WHERE attendance >= 75")
    good_attendance = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM students WHERE result='Pass'")
    passed_students = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM students WHERE result='Fail'")
    failed_students = cur.fetchone()[0]

    conn.close()

    return render_template("dashboard.html",
                           total_students=total_students,
                           good_attendance=good_attendance,
                           passed_students=passed_students,
                           failed_students=failed_students)


# ---------------- VIEW STUDENTS ----------------
@app.route("/students")
def students():
    if "admin" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM students")
    students = cur.fetchall()
    conn.close()

    return render_template("students.html", students=students)


# ---------------- ADD STUDENT ----------------
@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if "admin" not in session:
        return redirect("/")

    if request.method == "POST":
        name = request.form["name"]
        attendance = request.form["attendance"]
        result = request.form["result"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO students (name,attendance,result) VALUES (?,?,?)",
                    (name, attendance, result))
        conn.commit()
        conn.close()

        return redirect("/students")

    return render_template("add_student.html")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/")


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
