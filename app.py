import sqlite3
from flask import Flask, render_template, request, redirect, session,flash

app = Flask(__name__)
app.secret_key = "restaurant_secret"

ADMIN_PASSWORD = "kiran"

# ---------------- DATABASE ----------------
def get_db():
    return sqlite3.connect("database.db")

def init_db():
    db = get_db()
    c = db.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        phone TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        item TEXT,
        address TEXT,
        payment TEXT,
        time DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    db.commit()
    db.close()

init_db()

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html", username=session.get("username"))

# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    if request.method == "POST":
        try:
            db = get_db()
            db.execute(
                "INSERT INTO users(name,email,password,phone) VALUES(?,?,?,?)",
                (
                    request.form["username"],
                    request.form["email"],
                    request.form["password"],
                    request.form["phone"]
                )
            )
            db.commit()
            db.close()
            return redirect("/signin")
        except sqlite3.IntegrityError:
            error = "Email already registered"
    return render_template("signup.html", error=error)

# ---------------- SIGNIN ----------------
@app.route("/signin", methods=["GET", "POST"])
def signin():
    error = None
    if request.method == "POST":
        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (request.form["email"], request.form["password"])
        ).fetchone()
        db.close()

        if user:
            session["username"] = user[1]
            session["phone"] = user[4]
            return redirect("/")
        else:
            error = "Invalid login"
    return render_template("signin.html", error=error)

# ---------------- BUY ----------------
@app.route("/buy/<item>")
def buy(item):
    if "username" not in session:
        return redirect("/signin")

    session["item"] = item
    return redirect("/order")

# ---------------- ORDER ----------------
@app.route("/order", methods=["GET", "POST"])
def order():
    if "username" not in session:
        return redirect("/signin")

    if request.method == "POST":
        db = get_db()
        db.execute(
            "INSERT INTO orders(name,phone,item,address,payment) VALUES(?,?,?,?,?)",
            (
                session["username"],
                session["phone"],
                session["item"],
                request.form["address"],
                request.form["payment"]
            )
        )
        db.commit()
        db.close()
        flash("✅ Order placed successfully!", "success")
        return redirect("/")

    return render_template("order.html", item=session.get("item"))

# ---------------- ADMIN ----------------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form["password"] == ADMIN_PASSWORD:
            db = get_db()
            orders = db.execute(
                "SELECT * FROM orders ORDER BY time DESC"
            ).fetchall()
            db.close()
            return render_template("admin_dashboard.html", orders=orders)
    return render_template("admin_login.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
