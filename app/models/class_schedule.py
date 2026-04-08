from beanie import Document, Link
from typing import Optional, List
from datetime import datetime
from app.models.user import User

class ClassSchedule(Document):
    name: str
    description: Optional[str] = None
    trainer: Link[User]
    category: str  # yoga, cardio, strength, etc.
    start_time: datetime
    end_time: datetime
    capacity: int
    enrolled_count: int = 0
    waitlist: List[str] = []  # list of user_ids
    location: Optional[str] = None
    is_recurring: bool = False
    recurrence_rule: Optional[str] = None
    is_cancelled: bool = False

    class Settings:
        name = "classes"