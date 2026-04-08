from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.progress import Progress
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/api/progress", tags=["progress"])

class ProgressCreate(BaseModel):
    date: datetime
    weight_kg: Optional[float] = None
    body_fat_percentage: Optional[float] = None
    muscle_mass_kg: Optional[float] = None
    chest_cm: Optional[float] = None
    waist_cm: Optional[float] = None
    hips_cm: Optional[float] = None
    notes: Optional[str] = None

@router.get("/")
async def get_my_progress(current_user: User = Depends(get_current_user)):
    records = await Progress.find(Progress.user.id == current_user.id).sort(Progress.date).to_list()
    return records

@router.post("/")
async def add_progress(data: ProgressCreate, current_user: User = Depends(get_current_user)):
    record = Progress(user=current_user, **data.dict())
    await record.insert()
    return {"message": "Progress recorded", "id": str(record.id)}