from app.models.class_schedule import ClassSchedule
from app.models.booking import Booking, BookingStatus, BookingType
from app.models.user import User
from fastapi import HTTPException

async def book_class_for_user(class_id: str, user: User) -> Booking:
    gym_class = await ClassSchedule.get(class_id)
    if not gym_class:
        raise HTTPException(status_code=404, detail="Class not found")
    if gym_class.is_cancelled:
        raise HTTPException(status_code=400, detail="Class is cancelled")

    # Check duplicate booking
    existing = await Booking.find_one(
        Booking.user.id == user.id,
        Booking.reference_id == class_id,
        Booking.status == BookingStatus.confirmed
    )
    if existing:
        raise HTTPException(status_code=400, detail="Already booked")

    if gym_class.enrolled_count >= gym_class.capacity:
        gym_class.waitlist.append(str(user.id))
        await gym_class.save()
        status = BookingStatus.waitlisted
    else:
        gym_class.enrolled_count += 1
        await gym_class.save()
        status = BookingStatus.confirmed

    booking = Booking(
        user=user,
        booking_type=BookingType.class_booking,
        reference_id=class_id,
        scheduled_at=gym_class.start_time,
        status=status
    )
    await booking.insert()
    return booking

async def cancel_class(class_id: str, trainer_user: User):
    gym_class = await ClassSchedule.get(class_id)
    if not gym_class:
        raise HTTPException(status_code=404, detail="Class not found")
    gym_class.is_cancelled = True
    await gym_class.save()

    # Cancel all bookings
    bookings = await Booking.find(
        Booking.reference_id == class_id,
        Booking.status == BookingStatus.confirmed
    ).to_list()
    for b in bookings:
        b.status = BookingStatus.cancelled
        await b.save()
    return {"cancelled_bookings": len(bookings)}