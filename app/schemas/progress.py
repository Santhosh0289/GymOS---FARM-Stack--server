from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ProgressOut(BaseModel):
    id: str
    date: datetime
    weight_kg: Optional[float]
    body_fat_percentage: Optional[float]
    muscle_mass_kg: Optional[float]
    chest_cm: Optional[float]
    waist_cm: Optional[float]
    hips_cm: Optional[float]
    notes: Optional[str]
    photos: Optional[List[str]]

class ProgressCreate(BaseModel):
    date: datetime
    weight_kg: Optional[float] = None
    body_fat_percentage: Optional[float] = None
    muscle_mass_kg: Optional[float] = None
    chest_cm: Optional[float] = None
    waist_cm: Optional[float] = None
    hips_cm: Optional[float] = None
    notes: Optional[str] = None