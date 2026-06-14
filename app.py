from flask import Flask, render_template, request, redirect, session, flash, jsonify
from utils.db import get_connection
from utils.qr_generator import generate_qr
import config
from datetime import datetime, timedelta
import json

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# ---------------- HOME PAGE ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        mobile = request.form["mobile"]
        email = request.form["email"]
        password = request.form["password"]
        
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT * FROM users WHERE mobile=%s", (mobile,))
        user = cursor.fetchone()
        
        if user:
            flash("Mobile number already registered!", "danger")
            return redirect("/register")
        
        cursor.execute(
            "INSERT INTO users (name, mobile, email, password, role) VALUES (%s,%s,%s,%s,'customer')",
            (name, mobile, email, password)
        )
        conn.commit()
        flash("Registration successful! Please login.", "success")
        return redirect("/login")
    
    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        mobile = request.form["mobile"]
        password = request.form["password"]
        
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute(
            "SELECT * FROM users WHERE mobile=%s AND password=%s",
            (mobile, password)
        )
        user = cursor.fetchone()
        
        if user:
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["role"] = user["role"]
            
            if user["role"] == "admin":
                return redirect("/admin_dashboard")
            else:
                return redirect("/welcome")
        else:
            flash("Invalid credentials!", "danger")
            return redirect("/login")
    
    return render_template("login.html")

# ---------------- WELCOME PAGE ----------------
@app.route("/welcome")
def welcome():
    if "user_id" not in session:
        return redirect("/login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM locations")
    locations = cursor.fetchall()
    
    return render_template(
        "welcome.html",
        username=session["user_name"],
        locations=locations
    )

# ---------------- SEARCH BUSES ----------------
@app.route("/search_buses", methods=["POST"])
def search_buses():
    if "user_id" not in session:
        return redirect("/login")
    
    source = request.form["source"]
    destination = request.form["destination"]
    travel_date = request.form.get("travel_date", datetime.now().strftime("%Y-%m-%d"))
    passengers = int(request.form.get("passengers", 1))
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute(
        """SELECT b.*, l1.name as source_name, l2.name as destination_name 
           FROM buses b 
           JOIN locations l1 ON b.source_id = l1.id 
           JOIN locations l2 ON b.destination_id = l2.id 
           WHERE b.source_id=%s AND b.destination_id=%s""",
        (source, destination)
    )
    
    buses = cursor.fetchall()
    
    session["search_params"] = {
        "source": source,
        "destination": destination,
        "travel_date": travel_date,
        "passengers": passengers
    }
    
    return render_template(
        "available_buses.html", 
        buses=buses,
        username=session["user_name"],
        travel_date=travel_date,
        passengers=passengers
    )

# ---------------- SEAT SELECTION ----------------
@app.route("/seats/<int:bus_id>")
def seats(bus_id):
    if "user_id" not in session:
        return redirect("/login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute(
        """SELECT b.*, l1.name as source_name, l2.name as destination_name 
           FROM buses b 
           JOIN locations l1 ON b.source_id = l1.id 
           JOIN locations l2 ON b.destination_id = l2.id 
           WHERE b.id=%s""",
        (bus_id,)
    )
    bus = cursor.fetchone()
    
    cursor.execute("SELECT * FROM seats WHERE bus_id=%s ORDER BY seat_number", (bus_id,))
    seats = cursor.fetchall()
    
    passengers = session.get("search_params", {}).get("passengers", 1)
    
    return render_template(
        "seats.html", 
        seats=seats, 
        bus=bus,
        passengers=passengers,
        username=session["user_name"]
    )

# ---------------- BOOKING CONFIRMATION ----------------
@app.route("/booking_confirmation", methods=["POST"])
def booking_confirmation():
    if "user_id" not in session:
        return redirect("/login")
    
    bus_id = request.form["bus_id"]
    selected_seats = request.form.getlist("seats")
    
    if not selected_seats:
        flash("Please select at least one seat!", "warning")
        return redirect(f"/seats/{bus_id}")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM buses WHERE id=%s", (bus_id,))
    bus = cursor.fetchone()
    
    total = len(selected_seats) * bus["price"]
    
    session["temp_booking"] = {
        "bus_id": bus_id,
        "seats": selected_seats,
        "total": total,
        "bus_name": bus["name"]
    }
    
    return render_template(
        "booking_confirmation.html",
        bus=bus,
        seats=selected_seats,
        total=total,
        passenger_count=len(selected_seats),
        username=session["user_name"]
    )

# ---------------- FINAL BOOKING ----------------
@app.route("/final_booking", methods=["POST"])
def final_booking():
    if "user_id" not in session or "temp_booking" not in session:
        return redirect("/login")
    
    booking = session["temp_booking"]
    bus_id = booking["bus_id"]
    selected_seats = booking["seats"]
    total = booking["total"]
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    booking_number = f"BUS{datetime.now().strftime('%Y%m%d%H%M%S')}{session['user_id']}"
    travel_date = session.get("search_params", {}).get("travel_date", datetime.now().strftime("%Y-%m-%d"))
    
    cursor.execute(
        """INSERT INTO bookings (booking_number, user_id, bus_id, total_amount, passenger_count, booking_date, travel_date, status) 
           VALUES (%s, %s, %s, %s, %s, NOW(), %s, 'confirmed')""",
        (booking_number, session["user_id"], bus_id, total, len(selected_seats), travel_date)
    )
    booking_id = cursor.lastrowid
    
    for i, seat in enumerate(selected_seats):
        cursor.execute(
            "UPDATE seats SET is_booked=TRUE, booked_by=%s, booking_id=%s WHERE bus_id=%s AND seat_number=%s",
            (session["user_id"], booking_id, bus_id, seat)
        )
        
        passenger_name = request.form.get(f"passenger_name_{i}", "")
        passenger_age = request.form.get(f"passenger_age_{i}", 0)
        passenger_gender = request.form.get(f"passenger_gender_{i}", "")
        
        cursor.execute(
            """INSERT INTO passengers (booking_id, seat_number, passenger_name, passenger_age, passenger_gender) 
               VALUES (%s, %s, %s, %s, %s)""",
            (booking_id, seat, passenger_name, passenger_age, passenger_gender)
        )
    
    conn.commit()
    
    qr_data = f"Booking: {booking_number}\nBus: {booking['bus_name']}\nSeats: {', '.join(selected_seats)}\nTotal: ₹{total}\nDate: {travel_date}"
    qr_file = generate_qr(qr_data, f"ticket_{booking_number}.png")
    
    session.pop("temp_booking", None)
    
    flash("Booking confirmed successfully!", "success")
    
    return render_template(
        "ticket_confirmation.html",
        booking_number=booking_number,
        bus_name=booking["bus_name"],
        seats=selected_seats,
        total=total,
        qr_file=qr_file,
        travel_date=travel_date,
        username=session["user_name"]
    )

# ---------------- MY BOOKINGS ----------------
@app.route("/my_bookings")
def my_bookings():
    if "user_id" not in session:
        return redirect("/login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute(
        """SELECT b.*, bs.name as bus_name, bs.source_id, bs.destination_id,
           l1.name as source_name, l2.name as destination_name,
           GROUP_CONCAT(p.seat_number ORDER BY p.seat_number) as seats
           FROM bookings b 
           JOIN buses bs ON b.bus_id = bs.id
           JOIN locations l1 ON bs.source_id = l1.id
           JOIN locations l2 ON bs.destination_id = l2.id
           LEFT JOIN passengers p ON b.id = p.booking_id
           WHERE b.user_id=%s 
           GROUP BY b.id
           ORDER BY b.booking_date DESC""",
        (session["user_id"],)
    )
    bookings = cursor.fetchall()
    
    return render_template("my_bookings.html", bookings=bookings, username=session["user_name"])

# ---------------- CANCEL BOOKING ----------------
@app.route("/cancel_booking/<int:booking_id>")
def cancel_booking(booking_id):
    if "user_id" not in session:
        return redirect("/login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT seat_number FROM passengers WHERE booking_id=%s", (booking_id,))
    seats = cursor.fetchall()
    
    cursor.execute("SELECT bus_id FROM bookings WHERE id=%s", (booking_id,))
    booking = cursor.fetchone()
    
    for seat in seats:
        cursor.execute(
            "UPDATE seats SET is_booked=FALSE, booked_by=NULL, booking_id=NULL WHERE seat_number=%s AND bus_id=%s",
            (seat["seat_number"], booking["bus_id"])
        )
    
    cursor.execute("UPDATE bookings SET status='cancelled' WHERE id=%s", (booking_id,))
    conn.commit()
    
    flash("Booking cancelled successfully!", "success")
    return redirect("/my_bookings")

# ---------------- CONTACT ----------------
@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        message = request.form["message"]
        
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO messages (name, email, message, created_at) VALUES (%s, %s, %s, NOW())",
            (name, email, message)
        )
        conn.commit()
        
        flash("Message sent successfully! We'll get back to you soon.", "success")
        return redirect("/contact")
    
    return render_template("contact.html" if "user_id" in session else "index.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully!", "success")
    return redirect("/")

# =============== ADMIN SECTION ===============

# ---------------- ADMIN LOGIN ----------------
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute(
            "SELECT * FROM users WHERE name=%s AND password=%s AND role='admin'",
            (username, password)
        )
        admin = cursor.fetchone()
        
        if admin:
            session["user_id"] = admin["id"]
            session["user_name"] = admin["name"]
            session["role"] = "admin"
            return redirect("/admin_dashboard")
        else:
            flash("Invalid admin credentials!", "danger")
            return redirect("/admin_login")
    
    return render_template("admin_login.html")

# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin_dashboard")
def admin_dashboard():
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/admin_login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT COUNT(*) as total FROM users WHERE role='customer'")
    total_users = cursor.fetchone()
    
    cursor.execute("SELECT COUNT(*) as total FROM bookings WHERE status='confirmed'")
    total_bookings = cursor.fetchone()
    
    cursor.execute("SELECT COALESCE(SUM(total_amount), 0) as total FROM bookings WHERE status='confirmed'")
    total_revenue = cursor.fetchone()
    
    cursor.execute("SELECT COUNT(*) as total FROM messages WHERE is_read=0")
    unread_messages = cursor.fetchone()
    
    cursor.execute("SELECT COUNT(*) as total FROM buses")
    total_buses = cursor.fetchone()
    
    cursor.execute(
        """SELECT b.*, u.name as user_name, bs.name as bus_name 
           FROM bookings b 
           JOIN users u ON b.user_id = u.id 
           JOIN buses bs ON b.bus_id = bs.id 
           ORDER BY b.booking_date DESC LIMIT 5"""
    )
    recent_bookings = cursor.fetchall()
    
    return render_template(
        "admin_dashboard.html",
        total_users=total_users['total'],
        total_bookings=total_bookings['total'],
        total_revenue=total_revenue['total'],
        unread_messages=unread_messages['total'],
        total_buses=total_buses['total'],
        recent_bookings=recent_bookings,
        username=session["user_name"]
    )

# ---------------- ADMIN USERS ----------------
@app.route("/admin_users")
def admin_users():
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/admin_login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM users WHERE role='customer' ORDER BY created_at DESC")
    users = cursor.fetchall()
    
    return render_template("admin_users.html", users=users, username=session["user_name"])

# ---------------- ADMIN BOOKINGS ----------------
@app.route("/admin_bookings")
def admin_bookings():
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/admin_login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute(
        """SELECT b.*, u.name as user_name, u.mobile, bs.name as bus_name,
           l1.name as source_name, l2.name as destination_name,
           GROUP_CONCAT(p.seat_number ORDER BY p.seat_number) as seats
           FROM bookings b 
           JOIN users u ON b.user_id = u.id 
           JOIN buses bs ON b.bus_id = bs.id
           JOIN locations l1 ON bs.source_id = l1.id
           JOIN locations l2 ON bs.destination_id = l2.id
           LEFT JOIN passengers p ON b.id = p.booking_id
           GROUP BY b.id
           ORDER BY b.booking_date DESC"""
    )
    bookings = cursor.fetchall()
    
    return render_template("admin_bookings.html", bookings=bookings, username=session["user_name"])

# ---------------- ADMIN MESSAGES ----------------
@app.route("/admin_messages")
def admin_messages():
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/admin_login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM messages ORDER BY created_at DESC")
    messages = cursor.fetchall()
    
    cursor.execute("UPDATE messages SET is_read=1 WHERE is_read=0")
    conn.commit()
    
    return render_template("admin_messages.html", messages=messages, username=session["user_name"])

# ---------------- ADMIN BUSES ----------------
@app.route("/admin_buses")
def admin_buses():
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/admin_login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute(
        """SELECT b.*, l1.name as source_name, l2.name as destination_name 
           FROM buses b 
           JOIN locations l1 ON b.source_id = l1.id 
           JOIN locations l2 ON b.destination_id = l2.id"""
    )
    buses = cursor.fetchall()
    
    return render_template("admin_buses.html", buses=buses, username=session["user_name"])

# ---------------- ADMIN BUS SEATS ----------------
@app.route("/admin_bus/<int:bus_id>")
def admin_bus(bus_id):
    if "user_id" not in session or session.get("role") != "admin":
        return redirect("/admin_login")
    
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT name FROM buses WHERE id=%s", (bus_id,))
    bus = cursor.fetchone()
    
    cursor.execute("SELECT seat_number, is_booked, booked_by FROM seats WHERE bus_id=%s ORDER BY seat_number", (bus_id,))
    seats = cursor.fetchall()
    
    return render_template(
        "admin_bus_seats.html",
        seats=seats,
        bus_name=bus["name"],
        bus_id=bus_id,
        username=session["user_name"]
    )

if __name__ == "__main__":
    app.run(debug=True)