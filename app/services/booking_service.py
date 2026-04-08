from app.models.booking import Booking, BookingStatus
from app.models.user import User
from datetime import datetime
from typing import List

async def get_user_upcoming_bookings(user: User) -> List[Booking]:
    all_bookings = await Booking.find(
        Booking.user.id == user.id,
        Booking.status == BookingStatus.confirmed
    ).to_list()
    return [b for b in all_bookings if b.scheduled_at > datetime.utcnow()]

async def get_user_booking_history(user: User) -> List[Booking]:
    return await Booking.find(
        Booking.user.id == user.id
    ).sort(-Booking.created_at).to_list()

async def mark_completed_bookings():
    """Mark past confirmed bookings as completed."""
    now = datetime.utcnow()
    past = await Booking.find(
        Booking.status == BookingStatus.confirmed
    ).to_list()
    for b in past:
        if b.scheduled_at < now:
            b.status = BookingStatus.completed
            await b.save()