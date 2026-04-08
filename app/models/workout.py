from beanie import Document, Link
from typing import Optional, List
from datetime import datetime
from app.models.user import User

class Exercise(Document):
    name: str
    sets: Optional[int] = None
    reps: Optional[int] = None
    weight_kg: Optional[float] = None
    duration_minutes: Optional[int] = None
    distance_km: Optional[float] = None
    notes: Optional[str] = None

class Workout(Document):
    user: Link[User]
    title: str
    date: datetime
    exercises: List[dict] = []
    total_duration_minutes: Optional[int] = None
    calories_burned: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime = datetime.utcnow()

    class Settings:
        name = "workouts"