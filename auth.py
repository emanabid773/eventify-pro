"""Authentication, password hashing and role helpers."""
import hashlib
import hmac
import secrets
from datetime import datetime
from database import execute, query_one
from config import DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 180_000
    ).hex()
    return f"{salt}${digest}"

def verify_password(password, stored):
    try:
        salt, expected = stored.split("$", 1)
        actual = hash_password(password, salt).split("$", 1)[1]
        return hmac.compare_digest(actual, expected)
    except (ValueError, AttributeError):
        return False

def create_user(name, email, password, role="attendee", phone=""):
    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")
    if query_one("SELECT id FROM users WHERE lower(email)=lower(?)", (email,)):
        raise ValueError("An account with this email already exists.")
    return execute(
        """INSERT INTO users(name,email,password_hash,role,phone,created_at)
           VALUES(?,?,?,?,?,?)""",
        (name.strip(), email.strip().lower(), hash_password(password),
         role, phone.strip(), datetime.now().isoformat(timespec="seconds"))
    )

def authenticate(email, password):
    user = query_one("SELECT * FROM users WHERE lower(email)=lower(?)",
                     (email.strip(),))
    if user and verify_password(password, user["password_hash"]):
        return dict(user)
    return None

def ensure_default_admin():
    if not query_one("SELECT id FROM users WHERE lower(email)=lower(?)",
                     (DEFAULT_ADMIN_EMAIL,)):
        create_user("System Administrator", DEFAULT_ADMIN_EMAIL,
                    DEFAULT_ADMIN_PASSWORD, "admin")

def require_role(user, *roles):
    return bool(user and user.get("role") in roles)
