from app.models.booking import Booking, BookingStatus
from app.models.user import User
from datetime import datetime
from typing import List
from fastapi import HTTPException, status
from typing import List
from app.models.user import User
from app.models.booking import Booking, BookingStatus
from app.models.class_schedule import ClassSchedule
from beanie import PydanticObjectId



class BookingService:

    @staticmethod
    async def get_my_bookings(current_user: User) -> List[Booking]:
        """Get all bookings for the current user"""
        bookings = await Booking.find(
            Booking.user.id == current_user.id
        ).sort(-Booking.created_at).to_list()
        return bookings

    @staticmethod
    async def get_all_bookings() -> List[Booking]:
        """Get all bookings (Admin only)"""
        bookings = await Booking.find_all(fetch_links=True).to_list()
        return bookings

    @staticmethod
    async def get_booking(booking_id: str, current_user: User) -> Booking:
        """Get single booking with permission check"""
        booking = await Booking.get(booking_id, fetch_links=True)
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )

        # Allow access if it's the user's own booking or admin
        if str(booking.user.id) != str(current_user.id) and current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

        return booking

    @staticmethod
    async def cancel_booking(booking_id: str, current_user: User) -> dict:
        """Cancel a booking and handle waitlist + spot freeing logic"""
        booking = await Booking.get(booking_id)
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )
        await booking.fetch_link(Booking.user)
        # Permission check
        if str(booking.user.id) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not your booking"
            )

        if booking.status == BookingStatus.cancelled:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking is already cancelled"
            )

        # Update booking status
        booking.status = BookingStatus.cancelled
        await booking.save()

        # If it's a class booking → free up the spot and handle waitlist
        if booking.booking_type == "class" and booking.reference_id:
            gym_class = await ClassSchedule.get(booking.reference_id)
            if gym_class:
                # Decrease enrolled count
                gym_class.enrolled_count = max(0, gym_class.enrolled_count - 1)

                # Promote first person from waitlist if available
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

        return {"message": "Booking cancelled successfully"}
    
    @staticmethod
    async def get_user_upcoming_bookings(user: User) -> List[Booking]:
        all_bookings = await Booking.find(
            Booking.user.id == user.id,
            Booking.status == BookingStatus.confirmed
        ).to_list()
        return [b for b in all_bookings if b.scheduled_at > datetime.utcnow()]

    @staticmethod
    async def get_user_booking_history(user: User) -> List[Booking]:
        return await Booking.find(
            Booking.user.id == user.id
        ).sort(-Booking.created_at).to_list()

    @staticmethod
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
            





# Create instance for easy import
booking_service = BookingService()