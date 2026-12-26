"""SQLite persistence layer: schema creation, queries and transaction helpers."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from config import DB_PATH

def connect():
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

@contextmanager
def transaction():
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def initialize_database():
    schema = [
        """CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'attendee',
            phone TEXT DEFAULT '', created_at TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS events(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, category TEXT NOT NULL, description TEXT,
            venue TEXT NOT NULL, city TEXT NOT NULL, event_date TEXT NOT NULL,
            event_time TEXT NOT NULL, capacity INTEGER NOT NULL,
            price REAL NOT NULL DEFAULT 0, organiser_id INTEGER,
            status TEXT NOT NULL DEFAULT 'Published',
            image_url TEXT DEFAULT '', created_at TEXT NOT NULL,
            FOREIGN KEY(organiser_id) REFERENCES users(id))""",
        """CREATE TABLE IF NOT EXISTS bookings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_code TEXT UNIQUE NOT NULL, user_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL, quantity INTEGER NOT NULL,
            total REAL NOT NULL, status TEXT NOT NULL DEFAULT 'Confirmed',
            booked_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(event_id) REFERENCES events(id))""",
        """CREATE TABLE IF NOT EXISTS payments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL, method TEXT NOT NULL,
            reference TEXT NOT NULL, amount REAL NOT NULL,
            status TEXT NOT NULL, paid_at TEXT NOT NULL,
            FOREIGN KEY(booking_id) REFERENCES bookings(id))""",
        """CREATE TABLE IF NOT EXISTS notifications(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, message TEXT NOT NULL,
            is_read INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id))""",
        """CREATE TABLE IF NOT EXISTS reviews(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, event_id INTEGER NOT NULL,
            rating INTEGER NOT NULL, comment TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            UNIQUE(user_id,event_id),
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(event_id) REFERENCES events(id))"""
    ]
    with transaction() as conn:
        for statement in schema:
            conn.execute(statement)

def query_all(sql, params=()):
    with connect() as conn:
        return conn.execute(sql, params).fetchall()

def query_one(sql, params=()):
    with connect() as conn:
        return conn.execute(sql, params).fetchone()

def execute(sql, params=()):
    with transaction() as conn:
        cursor = conn.execute(sql, params)
        return cursor.lastrowid

def scalar(sql, params=()):
    row = query_one(sql, params)
    return row[0] if row else 0

def table_exists(name):
    return bool(query_one(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ))
