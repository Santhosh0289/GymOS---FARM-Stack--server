from beanie import Document
from typing import Optional, List
from datetime import datetime

class Membership(Document):
    name: str
    description: Optional[str] = None
    price: float
    duration_days: int
    features: List[str] = []
    max_classes_per_month: Optional[int] = None
    is_active: bool = True
    created_at: datetime = datetime.utcnow()

    class Settings:
        name = "memberships"