from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import get_current_user, require_admin
from app.models.user import User
from app.models.booking import Booking, BookingStatus
from app.services.booking_service import booking_service
from app.models.class_schedule import ClassSchedule
from typing import List

router = APIRouter(prefix="/api/bookings", tags=["bookings"])

@router.get("/my")
async def get_my_bookings(current_user: User = Depends(get_current_user)):
    """Get current user's bookings"""
    return await booking_service.get_my_bookings(current_user)


@router.get("/", dependencies=[Depends(require_admin)])
async def get_all_bookings():
    """Get all bookings - Admin only"""
    return await booking_service.get_all_bookings()


@router.get("/{booking_id}")
async def get_booking(booking_id: str, current_user: User = Depends(get_current_user)):
    """Get a specific booking"""
    return await booking_service.get_booking(booking_id, current_user)


@router.patch("/{booking_id}/cancel")
async def cancel_booking(booking_id: str, current_user: User = Depends(get_current_user)):
    """Cancel a booking"""
    return await booking_service.cancel_booking(booking_id, current_user)
    booking = await Booking.get(booking_id, fetch_links=True)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if str(booking.user.id) != str(current_user.id) and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    return booking