from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "fitness_tracker_secret"

# ==========================
# Database Initialization
# ==========================
def init_db():
    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        email TEXT UNIQUE,
        password TEXT,
        height REAL,
        weight REAL,
        goal TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ==========================
# Home Page
# ==========================
@app.route('/')
def index():
    return render_template("index.html")

# ==========================
# Register
# ==========================
@app.route('/register', methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]
        email = request.form["email"]
        password = request.form["password"]
        height = request.form["height"]
        weight = request.form["weight"]
        goal = request.form["goal"]

        conn = sqlite3.connect("fitness.db")
        cursor = conn.cursor()

        # Check if email already exists
        cursor.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cursor.fetchone()

        if user:
            conn.close()
            return "<h2 style='color:red;text-align:center;'>Email already exists! Please use another email.</h2>"

        cursor.execute("""
        INSERT INTO users
        (name, age, gender, email, password, height, weight, goal)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, age, gender, email, password, height, weight, goal))

        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")

# ==========================
# Login
# ==========================
@app.route('/login', methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("fitness.db")
        cursor = conn.cursor()

        cursor.execute("""
        SELECT * FROM users
        WHERE email=? AND password=?
        """, (email, password))

        user = cursor.fetchone()

        conn.close()

        if user:
            session["user_id"] = user[0]
            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            error="Invalid Email or Password"
        )

    return render_template("login.html")

# ==========================
# Home
# ==========================
@app.route('/home')
def home():
    return render_template("home.html")

# ==========================
# Dashboard
# ==========================
@app.route('/dashboard')
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE id=?",
        (session["user_id"],)
    )

    user = cursor.fetchone()

    conn.close()

    return render_template(
        "dashboard.html",
        user=user
    )

# ==========================
# Nutrition
# ==========================
@app.route('/nutrition')
def nutrition():
    return render_template("nutrition.html")

# ==========================
# BMI
# ==========================
@app.route('/bmi')
def bmi():
    return render_template("bmi.html")

# ==========================
# Run App
# ==========================
if __name__ == "__main__":
    app.run(debug=True)