from fastapi import HTTPException, status
from typing import List
from app.models.user import User
from app.models.class_schedule import ClassSchedule
from app.models.booking import Booking, BookingType, BookingStatus
from app.schemas.class_schedule import ClassCreate


class ClassService:

    # ====================== CLASS MANAGEMENT ======================

    @staticmethod
    async def list_classes() -> List[ClassSchedule]:
        """List all active (non-cancelled) classes"""
        classes = await ClassSchedule.find(
            ClassSchedule.is_cancelled == False
        ).to_list()
        return classes

    @staticmethod
    async def create_class(data: ClassCreate, trainer: User) -> ClassSchedule:
        """Create a new class (Trainer only)"""
        new_class = ClassSchedule(
            trainer=trainer,
            **data.model_dump()   # Use model_dump() for Pydantic v2
        )
        await new_class.insert()
        return new_class

    @staticmethod
    async def cancel_class(class_id: str, trainer: User) -> dict:
        """Cancel a class and all its confirmed bookings (Trainer only)"""
        gym_class = await ClassSchedule.get(class_id)
        if not gym_class:
            raise HTTPException(status_code=404, detail="Class not found")

        # Optional: Check if trainer owns this class
        if str(gym_class.trainer.id) != str(trainer.id):
            raise HTTPException(
                status_code=403,
                detail="You can only cancel your own classes"
            )

        gym_class.is_cancelled = True
        await gym_class.save()

        # Cancel all confirmed bookings
        bookings = await Booking.find(
            Booking.reference_id == class_id,
            Booking.status == BookingStatus.confirmed
        ).to_list()

        for booking in bookings:
            booking.status = BookingStatus.cancelled
            await booking.save()

        return {
            "message": "Class cancelled successfully",
            "cancelled_bookings": len(bookings)
        }

    # ====================== BOOKING LOGIC ======================

    @staticmethod
    async def book_class(class_id: str, user: User) -> Booking:
        """Book a class for a user (handles capacity & waitlist)"""
        gym_class = await ClassSchedule.get(class_id)
        if not gym_class:
            raise HTTPException(status_code=404, detail="Class not found")

        if gym_class.is_cancelled:
            raise HTTPException(status_code=400, detail="Class is cancelled")

        # Prevent duplicate confirmed booking
        existing = await Booking.find_one(
            Booking.user.id == user.id,
            Booking.reference_id == class_id,
            Booking.status == BookingStatus.confirmed
        )
        if existing:
            raise HTTPException(status_code=400, detail="You have already booked this class")

        # Determine status and update class capacity
        if gym_class.enrolled_count >= gym_class.capacity:
            # Add to waitlist
            if str(user.id) not in gym_class.waitlist:
                gym_class.waitlist.append(str(user.id))
            status = BookingStatus.waitlisted
        else:
            gym_class.enrolled_count += 1
            status = BookingStatus.confirmed

        await gym_class.save()

        # Create booking
        booking = Booking(
            user=user,
            booking_type=BookingType.class_booking,
            reference_id=class_id,
            scheduled_at=gym_class.start_time,
            status=status
        )
        await booking.insert()

        return booking

    @staticmethod
    async def cancel_booking(class_id: str, user: User) -> dict:
        """Cancel user's own booking and free up spot"""
        # Find the confirmed booking
        booking = await Booking.find_one(
            Booking.user.id == user.id,
            Booking.reference_id == class_id,
            Booking.status == BookingStatus.confirmed
        )
        if not booking:
            raise HTTPException(status_code=404, detail="Active booking not found")

        booking.status = BookingStatus.cancelled
        await booking.save()

        # Free up spot in class
        gym_class = await ClassSchedule.get(class_id)
        if gym_class:
            gym_class.enrolled_count = max(0, gym_class.enrolled_count - 1)
            await gym_class.save()

        return {"message": "Booking cancelled successfully"}


# Singleton instance
class_service = ClassService()