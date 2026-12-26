"""Presentation helpers, ticket QR generation and export utilities."""
from io import BytesIO
import pandas as pd
import qrcode

def money(value):
    return f"PKR {float(value):,.0f}"

def dataframe_download(rows, filename="eventify_report.csv"):
    frame = pd.DataFrame([dict(row) for row in rows])
    return frame.to_csv(index=False).encode("utf-8"), filename

def ticket_qr(booking_code, event_title, attendee):
    payload = (f"EVENTIFY PRO TICKET\nBooking: {booking_code}\n"
               f"Event: {event_title}\nAttendee: {attendee}\n"
               "Present this code at the event entrance.")
    image = qrcode.make(payload)
    output = BytesIO()
    image.save(output, format="PNG")
    output.seek(0)
    return output

def safe_text(value):
    return str(value or "").strip()

def status_badge(status):
    return "🟢" if status in ("Published", "Confirmed") else "⚪"
