import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)

# Set SECRET_KEY in Render's Environment settings.
app.secret_key = os.environ.get("SECRET_KEY", "local-development-only-change-me")

# On Render, set DATABASE_PATH to /var/data/students.db after attaching a disk.
# Locally, the database stays beside this app.py file.
DATABASE = os.environ.get(
    "DATABASE_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")
)


def get_db_connection():
    conn = sqlite3.connect(DATABASE, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    # Create the parent directory if DATABASE_PATH points to a new folder.
    db_dir = os.path.dirname(DATABASE)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    conn = get_db_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                regno TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                course TEXT NOT NULL,
                address TEXT
            )
        """)
        conn.commit()
    finally:
        conn.close()


@app.route("/", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        regno = request.form["regno"].strip()
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        course = request.form["course"]
        address = request.form["address"].strip()

        conn = get_db_connection()
        try:
            conn.execute("""
                INSERT INTO students
                (regno, name, email, phone, course, address)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (regno, name, email, phone, course, address))
            conn.commit()
            flash("Student registered successfully!")
        except sqlite3.IntegrityError:
            flash("Registration number already exists!")
        finally:
            conn.close()

        return redirect(url_for("register"))

    return render_template("register.html")


@app.route("/students")
def students():
    conn = get_db_connection()
    try:
        student_list = conn.execute(
            "SELECT * FROM students ORDER BY id DESC"
        ).fetchall()
    finally:
        conn.close()

    return render_template("students.html", students=student_list)


# Run database initialization when Gunicorn imports this module.
create_table()


if __name__ == "__main__":
    app.run(debug=True)
