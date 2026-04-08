from fastapi import APIRouter, Depends
from app.services.class_service import class_service
from app.schemas.class_schedule import ClassCreate
from app.models.user import User
from app.auth.dependencies import get_current_user, require_trainer

router = APIRouter(prefix="/api/classes", tags=["classes"])


@router.get("/")
async def list_classes(current_user: User = Depends(get_current_user)):
    """List all active classes"""
    return await class_service.list_classes()


@router.post("/")
async def create_class(
    data: ClassCreate,
    current_user: User = Depends(require_trainer)
):
    """Create a new class (Trainer only)"""
    new_class = await class_service.create_class(data, current_user)
    return {
        "message": "Class created successfully",
        "id": str(new_class.id)
    }


@router.post("/{class_id}/book")
async def book_class(
    class_id: str,
    current_user: User = Depends(get_current_user)
):
    """Book a class for current user"""
    booking = await class_service.book_class(class_id, current_user)
    return {
        "message": "Booking created",
        "booking_id": str(booking.id),
        "status": booking.status
    }


@router.delete("/{class_id}/cancel-booking")
async def cancel_booking(
    class_id: str,
    current_user: User = Depends(get_current_user)
):
    """Cancel user's own booking"""
    return await class_service.cancel_booking(class_id, current_user)


@router.post("/{class_id}/cancel")   # or use DELETE /classes/{class_id}
async def cancel_class(
    class_id: str,
    current_user: User = Depends(require_trainer)
):
    """Cancel entire class (Trainer only)"""
    return await class_service.cancel_class(class_id, current_user)