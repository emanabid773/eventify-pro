"""Object-oriented domain models used by EVENTIFY PRO."""
from dataclasses import dataclass
from typing import Optional

@dataclass
class User:
    """Represents an authenticated platform user."""
    id: int
    name: str
    email: str
    role: str

    def can_manage_events(self):
        return self.role in ("admin", "organiser")

    def is_administrator(self):
        return self.role == "admin"

@dataclass
class Event:
    """Encapsulates event information and basic business rules."""
    id: int
    title: str
    category: str
    venue: str
    city: str
    event_date: str
    capacity: int
    price: float
    status: str = "Published"

    def is_bookable(self, available_seats):
        return self.status == "Published" and available_seats > 0

    def calculate_total(self, quantity):
        if quantity < 1:
            raise ValueError("Ticket quantity must be positive.")
        return self.price * quantity

@dataclass
class Booking:
    """Represents a reservation and its ticket allocation."""
    id: int
    booking_code: str
    user_id: int
    event_id: int
    quantity: int
    total: float
    status: str = "Confirmed"

    def cancel(self):
        if self.status == "Cancelled":
            raise ValueError("Booking is already cancelled.")
        self.status = "Cancelled"

    def ticket_summary(self):
        return {
            "booking_code": self.booking_code,
            "event_id": self.event_id,
            "quantity": self.quantity,
            "total": self.total,
            "status": self.status,
        }

@dataclass
class Payment:
    """Stores a payment record; classroom payments are simulated."""
    amount: float
    method: str
    reference: str
    status: str = "Successful (demo)"

    def is_successful(self):
        return self.status.startswith("Successful")

@dataclass
class Ticket:
    """Digital ticket model with a unique booking reference."""
    booking_code: str
    attendee_name: str
    event_title: str

    def get_display_text(self):
        return (f"{self.event_title} | {self.attendee_name} | "
                f"{self.booking_code}")
