from fastapi import APIRouter, Depends
from app.services.progress_service import progress_service
from app.schemas.progress import ProgressCreate
from app.models.user import User
from app.auth.dependencies import get_current_user

router = APIRouter(prefix="/api/progress", tags=["progress"])


@router.get("/")
async def get_my_progress(current_user: User = Depends(get_current_user)):
    """Get all progress records for the current user"""
    return await progress_service.get_my_progress(current_user)


@router.post("/")
async def add_progress(
    data: ProgressCreate, 
    current_user: User = Depends(get_current_user)
):
    """Record new progress"""
    record = await progress_service.add_progress(data, current_user)
    return {
        "message": "Progress recorded successfully",
        "id": str(record.id),
        "date": record.date
    }


# Optional: Add this useful endpoint
@router.get("/{progress_id}")
async def get_progress_by_id(
    progress_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get a specific progress record"""
    record = await progress_service.get_progress_by_id(progress_id, current_user)
    return record