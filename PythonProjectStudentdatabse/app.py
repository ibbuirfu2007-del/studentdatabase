from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "student_management_secret_key"


# -----------------------------
# MySQL Connection
# -----------------------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="irfan",
        database="student_db"
    )


# -----------------------------
# Home Page
# -----------------------------
@app.route("/")
def home():

    if "user" not in session:
        return redirect("/login")

    return redirect("/students")


# -----------------------------
# Register
# -----------------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()

        # Check email already exists
        cur.execute(
            "SELECT * FROM users WHERE email=%s",
            (email,)
        )

        user = cur.fetchone()

        if user:
            flash("Email already exists")
            cur.close()
            conn.close()
            return redirect("/register")

        # Insert new user
        cur.execute(
            "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",
            (name, email, password)
        )

        conn.commit()

        cur.close()
        conn.close()

        flash("Registration Successful")
        return redirect("/login")

    return render_template("register.html")


# -----------------------------
# Login
# -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cur.fetchone()

        cur.close()
        conn.close()

        if user:
            session["user"] = user[1]
            session["user_id"] = user[0]

            flash("Login Successful")
            return redirect("/students")

        flash("Invalid Email or Password")

    return render_template("login.html")

# -----------------------------
# Student List
# -----------------------------
@app.route("/students")
def students():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("index.html", students=students)


# -----------------------------
# Add Student
# -----------------------------
@app.route("/add", methods=["GET", "POST"])
def add():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        name = request.form["name"]
        department = request.form["department"]
        age = request.form["age"]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO students(name, department, age) VALUES(%s, %s, %s)",
            (name, department, age)
        )

        conn.commit()

        cur.close()
        conn.close()

        flash("Student Added Successfully")

        return redirect("/students")

    return render_template("add.html")


# -----------------------------
# Edit Student
# -----------------------------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        department = request.form["department"]
        age = request.form["age"]

        cur.execute("""
            UPDATE students
            SET
                name=%s,
                department=%s,
                age=%s
            WHERE id=%s
        """, (name, department, age, id))

        conn.commit()

        cur.close()
        conn.close()

        flash("Student Updated Successfully")

        return redirect("/students")

    cur.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

    student = cur.fetchone()

    cur.close()
    conn.close()

    return render_template("edit.html", student=student)


# -----------------------------
# Delete Student
# -----------------------------
@app.route("/delete/<int:id>")
def delete(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    conn.commit()

    cur.close()
    conn.close()

    flash("Student Deleted Successfully")

    return redirect("/students")

# -----------------------------
# Search Student
# -----------------------------
@app.route("/search", methods=["GET", "POST"])
def search():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    students = []

    if request.method == "POST":

        keyword = request.form["keyword"]

        cur.execute(
            """
            SELECT * FROM students
            WHERE name LIKE %s
               OR department LIKE %s
            """,
            ("%" + keyword + "%", "%" + keyword + "%")
        )

        students = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("search.html", students=students)


# -----------------------------
# Dashboard
# -----------------------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM students")
    total_students = cur.fetchone()[0]

    cur.close()
    conn.close()

    return render_template(
        "dashboard.html",
        username=session["user"],
        total_students=total_students
    )


# -----------------------------
# Logout
# -----------------------------
@app.route("/logout")
def logout():

    session.clear()

    flash("Logged Out Successfully")

    return redirect("/login")


# -----------------------------
# Run Application
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)