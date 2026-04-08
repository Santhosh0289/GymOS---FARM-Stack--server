from app.models.user import User
from app.models.booking import Booking
from app.models.class_schedule import ClassSchedule
from datetime import datetime, timedelta
from typing import List

# In production, connect this to email (SendGrid) or SMS (Twilio)
# For now this is a stub with console logging

async def notify_booking_confirmed(user: User, booking: Booking):
    print(f"[NOTIFY] Booking confirmed for {user.email} — ref: {booking.reference_id}")

async def notify_booking_cancelled(user: User, booking: Booking):
    print(f"[NOTIFY] Booking cancelled for {user.email} — ref: {booking.reference_id}")

async def notify_waitlist_promoted(user: User, booking: Booking):
    print(f"[NOTIFY] {user.email} promoted from waitlist — ref: {booking.reference_id}")

async def get_upcoming_class_reminders() -> List[dict]:
    """Find classes starting within the next 24 hours for reminders."""
    now = datetime.utcnow()
    soon = now + timedelta(hours=24)
    classes = await ClassSchedule.find(
        ClassSchedule.start_time >= now,
        ClassSchedule.start_time <= soon,
        ClassSchedule.is_cancelled == False
    ).to_list()
    return [{"class_id": str(c.id), "name": c.name, "start": c.start_time} for c in classes]