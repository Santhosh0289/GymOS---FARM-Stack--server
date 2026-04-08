from beanie import Document, Link
from typing import Optional, List
from datetime import datetime
from app.models.user import User

class Progress(Document):
    user: Link[User]
    date: datetime
    weight_kg: Optional[float] = None
    body_fat_percentage: Optional[float] = None
    muscle_mass_kg: Optional[float] = None
    chest_cm: Optional[float] = None
    waist_cm: Optional[float] = None
    hips_cm: Optional[float] = None
    notes: Optional[str] = None
    photos: Optional[List[str]] = []

    class Settings:
        name = "progress"