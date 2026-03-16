from flask import Flask, render_template, redirect, request, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"


# ---------- DATABASE CONNECTION ----------
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------- INIT DATABASE ----------
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT,
            product_name TEXT,
            amount INTEGER,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()


# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- REGISTER ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO users (name,email,password) VALUES (?,?,?)",
                (name, email, password)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return "Email already exists"

        conn.close()
        return redirect("/login")

    return render_template("registion.html")


# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()

        conn.close()

        if user:
            session["user"] = user["name"]
            return redirect("/dashboard")
        else:
            return "Invalid Login"

    return render_template("login.html")


# ---------- USER DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user" in session:
        return render_template("dashboard.html", name=session["user"])

    return redirect("/login")


# ---------- NEW ORDER ----------
@app.route("/new_order", methods=["GET", "POST"])
def new_order():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        product_name = request.form["product_name"]
        amount = request.form["amount"]

        conn = get_db_connection()

        conn.execute(
            "INSERT INTO orders (user_name,product_name,amount,status) VALUES (?,?,?,?)",
            (session["user"], product_name, amount, "Pending")
        )

        conn.commit()
        conn.close()

        return redirect("/order_history")

    return render_template("new_order.html")


# ---------- ORDER HISTORY ----------
@app.route("/order_history")
def order_history():

    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()

    orders = conn.execute(
        "SELECT * FROM orders WHERE user_name=?",
        (session["user"],)
    ).fetchall()

    conn.close()

    return render_template("order_history.html", orders=orders)


# ---------- PAYMENT ----------
@app.route("/payment")
def payment():

    if "user" not in session:
        return redirect("/login")

    return render_template("paymant.html")


# ---------- USER LOGOUT ----------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


# ---------- ADMIN LOGIN ----------
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["admin"] = "admin"
            return redirect("/admin_dashboard")

        else:
            return "Invalid Admin Login"

    return render_template("admin_login.html")


# ---------- ADMIN DASHBOARD ----------
@app.route("/admin_dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect("/admin_login")

    conn = get_db_connection()

    # total customers
    total_users = conn.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    # total orders
    total_orders = conn.execute(
        "SELECT COUNT(*) FROM orders"
    ).fetchone()[0]

    # total revenue
    total_revenue = conn.execute(
        "SELECT IFNULL(SUM(amount),0) FROM orders"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        total_users=total_users,
        total_orders=total_orders,
        total_revenue=total_revenue
    )


# ---------- ADMIN CUSTOMERS ----------
@app.route("/admin_costmer")
def admin_costmer():

    if "admin" not in session:
        return redirect("/admin_login")

    conn = get_db_connection()

    users = conn.execute(
        "SELECT * FROM users"
    ).fetchall()

    conn.close()

    return render_template("admin_costmer.html", users=users)


# ---------- ADMIN ORDERS ----------
@app.route("/admin_order")
def admin_order():

    if "admin" not in session:
        return redirect("/admin_login")

    conn = get_db_connection()

    orders = conn.execute(
        "SELECT * FROM orders"
    ).fetchall()

    conn.close()

    return render_template("admin_order.html", orders=orders)


# ---------- ADMIN LOGOUT ----------
@app.route("/admin_logout")
def admin_logout():
    session.pop("admin", None)
    return redirect("/admin_login")


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)