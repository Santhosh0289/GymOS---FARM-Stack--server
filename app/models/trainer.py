from beanie import Document, Link
from typing import Optional, List
from datetime import datetime
from app.models.user import User

class Trainer(Document):
    user: Link[User]
    specializations: List[str] = []
    certifications: List[str] = []
    bio: Optional[str] = None
    experience_years: int = 0
    hourly_rate: float = 0.0
    availability: dict = {}  # {"monday": ["09:00-10:00", "14:00-15:00"], ...}
    rating: float = 0.0
    total_sessions: int = 0
    is_available: bool = True

    class Settings:
        name = "trainers"