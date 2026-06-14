import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Dushyanth789",
        database="bus_booking"
    )

    if conn.is_connected():
        print("✅ Database Connected Successfully")

    conn.close()

except mysql.connector.Error as err:
    print(f"❌ Database Error: {err}")

except Exception as e:
    print(f"❌ Unexpected Error: {e}")