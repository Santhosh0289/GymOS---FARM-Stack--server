from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import get_current_user, require_admin
from app.models.user import User
from app.models.booking import Booking, BookingStatus
from app.models.class_schedule import ClassSchedule
from typing import List

router = APIRouter(prefix="/api/bookings", tags=["bookings"])

@router.get("/my")
async def get_my_bookings(current_user: User = Depends(get_current_user)):
    bookings = await Booking.find(
        Booking.user.id == current_user.id
    ).sort(-Booking.created_at).to_list()
    return bookings

@router.get("/", dependencies=[Depends(require_admin)])
async def get_all_bookings():
    bookings = await Booking.find_all(fetch_links=True).to_list()
    return bookings

@router.patch("/{booking_id}/cancel")
async def cancel_booking(booking_id: str, current_user: User = Depends(get_current_user)):
    booking = await Booking.get(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if str(booking.user.id) != str(current_user.id):
        raise HTTPException(status_code=403, detail="Not your booking")
    if booking.status == BookingStatus.cancelled:
        raise HTTPException(status_code=400, detail="Already cancelled")

    booking.status = BookingStatus.cancelled
    await booking.save()

    # Free up spot in class
    if booking.booking_type == "class":
        gym_class = await ClassSchedule.get(booking.reference_id)
        if gym_class:
            gym_class.enrolled_count = max(0, gym_class.enrolled_count - 1)
            # Promote first person from waitlist
            if gym_class.waitlist:
                next_user_id = gym_class.waitlist.pop(0)
                waitlist_booking = await Booking.find_one(
                    Booking.user.id == next_user_id,
                    Booking.reference_id == booking.reference_id,
                    Booking.status == BookingStatus.waitlisted
                )
                if waitlist_booking:
                    waitlist_booking.status = BookingStatus.confirmed
                    await waitlist_booking.save()
                    gym_class.enrolled_count += 1
            await gym_class.save()

    return {"message": "Booking cancelled"}

@router.get("/{booking_id}")
async def get_booking(booking_id: str, current_user: User = Depends(get_current_user)):
    booking = await Booking.get(booking_id, fetch_links=True)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if str(booking.user.id) != str(current_user.id) and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    return booking