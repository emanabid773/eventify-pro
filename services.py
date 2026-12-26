"""Business logic for events, bookings, payments, reviews and reports."""
from datetime import datetime
from uuid import uuid4
from database import execute, query_all, query_one, scalar

def create_event(data, organiser_id):
    if int(data["capacity"]) < 1:
        raise ValueError("Capacity must be at least one.")
    if float(data["price"]) < 0:
        raise ValueError("Ticket price cannot be negative.")
    return execute(
        """INSERT INTO events(title,category,description,venue,city,event_date,
           event_time,capacity,price,organiser_id,status,image_url,created_at)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (data["title"], data["category"], data["description"], data["venue"],
         data["city"], str(data["event_date"]), str(data["event_time"]),
         int(data["capacity"]), float(data["price"]), organiser_id,
         data.get("status", "Published"), data.get("image_url", ""),
         datetime.now().isoformat(timespec="seconds"))
    )

def update_event(event_id, data):
    execute(
        """UPDATE events SET title=?,category=?,description=?,venue=?,city=?,
           event_date=?,event_time=?,capacity=?,price=?,status=?,image_url=?
           WHERE id=?""",
        (data["title"], data["category"], data["description"], data["venue"],
         data["city"], str(data["event_date"]), str(data["event_time"]),
         int(data["capacity"]), float(data["price"]), data["status"],
         data.get("image_url", ""), event_id)
    )

def delete_event(event_id):
    if scalar("SELECT COUNT(*) FROM bookings WHERE event_id=?", (event_id,)):
        raise ValueError("This event has bookings. Cancel it instead of deleting.")
    execute("DELETE FROM reviews WHERE event_id=?", (event_id,))
    execute("DELETE FROM events WHERE id=?", (event_id,))

def list_events(search="", category="All", status="Published"):
    sql = "SELECT e.*,u.name AS organiser FROM events e LEFT JOIN users u ON e.organiser_id=u.id WHERE 1=1"
    params = []
    if status != "All":
        sql += " AND e.status=?"
        params.append(status)
    if category != "All":
        sql += " AND e.category=?"
        params.append(category)
    if search:
        sql += " AND (e.title LIKE ? OR e.city LIKE ? OR e.venue LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term])
    sql += " ORDER BY e.event_date,e.event_time"
    return query_all(sql, tuple(params))

def get_event(event_id):
    return query_one("SELECT * FROM events WHERE id=?", (event_id,))

def seats_remaining(event_id):
    event = get_event(event_id)
    if not event:
        return 0
    booked = scalar(
        "SELECT COALESCE(SUM(quantity),0) FROM bookings WHERE event_id=? AND status='Confirmed'",
        (event_id,))
    return max(0, int(event["capacity"]) - int(booked))

def make_booking(user_id, event_id, quantity, payment_method="Demo payment"):
    event = get_event(event_id)
    if not event or event["status"] != "Published":
        raise ValueError("This event is not available for booking.")
    quantity = int(quantity)
    if quantity < 1 or quantity > 10:
        raise ValueError("You can book between 1 and 10 tickets at a time.")
    if quantity > seats_remaining(event_id):
        raise ValueError("Not enough seats are available.")
    code = "EVT-" + uuid4().hex[:10].upper()
    total = float(event["price"]) * quantity
    booking_id = execute(
        """INSERT INTO bookings(booking_code,user_id,event_id,quantity,total,
           status,booked_at) VALUES(?,?,?,?,?,'Confirmed',?)""",
        (code, user_id, event_id, quantity, total,
         datetime.now().isoformat(timespec="seconds"))
    )
    execute(
        """INSERT INTO payments(booking_id,method,reference,amount,status,paid_at)
           VALUES(?,?,?,?,?,?)""",
        (booking_id, payment_method, "DEMO-" + uuid4().hex[:8].upper(),
         total, "Successful (demo)", datetime.now().isoformat(timespec="seconds"))
    )
    add_notification(user_id, f"Booking {code} confirmed for {event['title']}.")
    return booking_id, code

def cancel_booking(booking_id, user_id=None):
    booking = query_one("SELECT * FROM bookings WHERE id=?", (booking_id,))
    if not booking:
        raise ValueError("Booking not found.")
    if user_id is not None and booking["user_id"] != user_id:
        raise PermissionError("You cannot cancel another user's booking.")
    if booking["status"] == "Cancelled":
        raise ValueError("This booking is already cancelled.")
    execute("UPDATE bookings SET status='Cancelled' WHERE id=?", (booking_id,))
    add_notification(booking["user_id"],
                     f"Booking {booking['booking_code']} was cancelled.")

def user_bookings(user_id):
    return query_all(
        """SELECT b.*,e.title,e.event_date,e.event_time,e.venue,e.city,e.category
           FROM bookings b JOIN events e ON e.id=b.event_id
           WHERE b.user_id=? ORDER BY b.booked_at DESC""", (user_id,))

def all_bookings():
    return query_all(
        """SELECT b.*,u.name AS customer,u.email,e.title,e.event_date
           FROM bookings b JOIN users u ON u.id=b.user_id
           JOIN events e ON e.id=b.event_id ORDER BY b.booked_at DESC""")

def add_notification(user_id, message):
    execute("INSERT INTO notifications(user_id,message,created_at) VALUES(?,?,?)",
            (user_id, message, datetime.now().isoformat(timespec="seconds")))

def notifications(user_id):
    return query_all(
        "SELECT * FROM notifications WHERE user_id=? ORDER BY created_at DESC",
        (user_id,))

def mark_notifications_read(user_id):
    execute("UPDATE notifications SET is_read=1 WHERE user_id=?", (user_id,))

def add_review(user_id, event_id, rating, comment):
    if not 1 <= int(rating) <= 5:
        raise ValueError("Rating must be from 1 to 5.")
    if not query_one(
        "SELECT id FROM bookings WHERE user_id=? AND event_id=? AND status='Confirmed'",
        (user_id, event_id)):
        raise ValueError("Only attendees with a confirmed booking can review.")
    execute(
        """INSERT INTO reviews(user_id,event_id,rating,comment,created_at)
           VALUES(?,?,?,?,?) ON CONFLICT(user_id,event_id) DO UPDATE SET
           rating=excluded.rating,comment=excluded.comment,created_at=excluded.created_at""",
        (user_id,event_id,int(rating),comment,
         datetime.now().isoformat(timespec="seconds"))
    )

def event_reviews(event_id):
    return query_all(
        """SELECT r.*,u.name FROM reviews r JOIN users u ON u.id=r.user_id
           WHERE r.event_id=? ORDER BY r.created_at DESC""", (event_id,))

def dashboard_metrics():
    return {
        "events": scalar("SELECT COUNT(*) FROM events"),
        "published": scalar("SELECT COUNT(*) FROM events WHERE status='Published'"),
        "users": scalar("SELECT COUNT(*) FROM users WHERE role!='admin'"),
        "bookings": scalar("SELECT COUNT(*) FROM bookings WHERE status='Confirmed'"),
        "revenue": scalar("SELECT COALESCE(SUM(total),0) FROM bookings WHERE status='Confirmed'"),
        "tickets": scalar("SELECT COALESCE(SUM(quantity),0) FROM bookings WHERE status='Confirmed'")
    }

def organiser_events(user_id):
    return query_all("SELECT * FROM events WHERE organiser_id=? ORDER BY event_date",
                     (user_id,))

def organiser_booking_list(user_id):
    return query_all(
        """SELECT b.*,u.name AS customer,u.email,e.title,e.event_date
           FROM bookings b JOIN events e ON e.id=b.event_id
           JOIN users u ON u.id=b.user_id WHERE e.organiser_id=?
           ORDER BY b.booked_at DESC""", (user_id,))
