
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "student-registration-secret"

DATABASE = "students.db"


# Connect to SQLite database
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create student table
def create_table():
    conn = get_db_connection()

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
    conn.close()


# Home page - Student Registration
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


# Display all student details
@app.route("/students")
def students():

    conn = get_db_connection()

    student_list = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        "students.html",
        students=student_list
    )


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
