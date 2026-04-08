from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import get_current_user, require_admin, require_trainer
from app.models.user import User
from app.models.class_schedule import ClassSchedule
from app.models.booking import Booking, BookingType, BookingStatus
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/api/classes", tags=["classes"])

class ClassCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: str
    start_time: datetime
    end_time: datetime
    capacity: int
    location: Optional[str] = None

@router.get("/")
async def list_classes(current_user: User = Depends(get_current_user)):
    classes = await ClassSchedule.find(ClassSchedule.is_cancelled == False).to_list()
    return classes

@router.post("/")
async def create_class(data: ClassCreate, current_user: User = Depends(require_trainer)):
    new_class = ClassSchedule(trainer=current_user, **data.dict())
    await new_class.insert()
    return {"message": "Class created", "id": str(new_class.id)}

@router.post("/{class_id}/book")
async def book_class(class_id: str, current_user: User = Depends(get_current_user)):
    gym_class = await ClassSchedule.get(class_id)
    if not gym_class:
        raise HTTPException(status_code=404, detail="Class not found")
    if gym_class.enrolled_count >= gym_class.capacity:
        # Add to waitlist
        gym_class.waitlist.append(str(current_user.id))
        await gym_class.save()
        booking = Booking(user=current_user, booking_type=BookingType.class_booking,
                          reference_id=class_id, scheduled_at=gym_class.start_time,
                          status=BookingStatus.waitlisted)
    else:
        gym_class.enrolled_count += 1
        await gym_class.save()
        booking = Booking(user=current_user, booking_type=BookingType.class_booking,
                          reference_id=class_id, scheduled_at=gym_class.start_time)
    await booking.insert()
    return {"message": "Booking created", "status": booking.status}

@router.delete("/{class_id}/cancel-booking")
async def cancel_booking(class_id: str, current_user: User = Depends(get_current_user)):
    booking = await Booking.find_one(
        Booking.user.id == current_user.id,
        Booking.reference_id == class_id,
        Booking.status == BookingStatus.confirmed
    )
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    booking.status = BookingStatus.cancelled
    await booking.save()
    gym_class = await ClassSchedule.get(class_id)
    if gym_class:
        gym_class.enrolled_count = max(0, gym_class.enrolled_count - 1)
        await gym_class.save()
    return {"message": "Booking cancelled"}