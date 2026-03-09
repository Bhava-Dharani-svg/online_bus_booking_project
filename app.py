from flask import Flask, render_template, request, redirect, session
from utils.db import get_connection
from utils.qr_generator import generate_qr
import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


# ---------------- HOME PAGE ----------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------- ADMIN LOGIN ----------------
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s AND role='admin'",
            (username, password),
        )

        admin = cursor.fetchone()

        if admin:
            session["user"] = username
            session["role"] = "admin"
            return redirect("/admin_dashboard")

        return "Invalid Admin Login"

    return render_template("admin_login.html")


# ---------------- CUSTOMER LOGIN ----------------
@app.route("/customer_login", methods=["GET", "POST"])
def customer_login():

    if request.method == "POST":
        name = request.form["name"]
        mobile = request.form["mobile"]
        email = request.form["email"]

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE mobile=%s", (mobile,))
        user = cursor.fetchone()

        if not user:
            cursor.execute(
                "INSERT INTO users (name, mobile, email, role) VALUES (%s,%s,%s,'customer')",
                (name, mobile, email),
            )
            conn.commit()

        session["user"] = name
        session["role"] = "customer"

        return redirect("/dashboard")

    return render_template("customer_login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM locations")
    locations = cursor.fetchall()

    return render_template(
        "dashboard.html",
        locations=locations,
        username=session["user"]
    )


# ---------------- BUS LIST ----------------
@app.route("/buses", methods=["POST"])
def buses():

    source = request.form["source"]
    destination = request.form["destination"]

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM buses WHERE source_id=%s AND destination_id=%s",
        (source, destination),
    )

    buses = cursor.fetchall()

    return render_template("buses.html", buses=buses)


# ---------------- SEATS ----------------
@app.route("/seats/<int:bus_id>")
def seats(bus_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM seats WHERE bus_id=%s", (bus_id,))
    seats = cursor.fetchall()

    return render_template("seats.html", seats=seats, bus_id=bus_id)


# ---------------- SUMMARY ----------------
@app.route("/summary", methods=["POST"])
def summary():

    bus_id = request.form["bus_id"]
    selected_seats = request.form.getlist("seats")

    adult = int(request.form["adult"])
    child = int(request.form["child"])

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT price FROM buses WHERE id=%s", (bus_id,))
    bus = cursor.fetchone()

    price = bus["price"]

    total = (adult * price) + (child * price * 0.5)

    for seat in selected_seats:
        cursor.execute(
            "UPDATE seats SET is_booked=TRUE WHERE bus_id=%s AND seat_number=%s",
            (bus_id, seat),
        )

    conn.commit()

    qr_file = generate_qr(f"Pay {total} to 9876543210", "payment_qr.png")

    return render_template(
        "summary.html",
        username=session["user"],
        adult=adult,
        child=child,
        seats=selected_seats,
        total=total,
        qr=qr_file,
    )


@app.route("/admin_dashboard")
def admin_dashboard():

    if "user" not in session or session.get("role") != "admin":
        return redirect("/")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id, name FROM buses")
    buses = cursor.fetchall()

    return render_template("admin_dashboard.html", buses=buses)


# ---------------- ADMIN BUS SEATS ----------------
@app.route("/admin_bus/<int:bus_id>")
def admin_bus(bus_id):

    if "user" not in session or session.get("role") != "admin":
        return redirect("/")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT name FROM buses WHERE id=%s", (bus_id,))
    bus = cursor.fetchone()

    cursor.execute("SELECT seat_number, is_booked FROM seats WHERE bus_id=%s", (bus_id,))
    seats = cursor.fetchall()

    return render_template(
        "admin_bus_seats.html",
        seats=seats,
        bus_name=bus["name"]
    )



# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
