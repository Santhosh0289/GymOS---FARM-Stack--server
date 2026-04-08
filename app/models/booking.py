from beanie import Document, Link
from typing import Optional
from datetime import datetime
from enum import Enum
from app.models.user import User

class BookingType(str, Enum):
    class_booking = "class"
    trainer_session = "trainer_session"

class BookingStatus(str, Enum):
    confirmed = "confirmed"
    cancelled = "cancelled"
    completed = "completed"
    waitlisted = "waitlisted"

class Booking(Document):
    user: Link[User]
    booking_type: BookingType
    reference_id: str  # class_id or trainer_id
    scheduled_at: datetime
    status: BookingStatus = BookingStatus.confirmed
    notes: Optional[str] = None
    created_at: datetime = datetime.utcnow()

    class Settings:
        name = "bookings"