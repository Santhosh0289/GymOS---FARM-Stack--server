from beanie import Document, Link
from pydantic import Field
from typing import Optional, List
from datetime import datetime
from app.models.user import User

class EmergencyContact(Document):
    name: str
    phone: str
    relationship: str

class Member(Document):
    user: Link[User]
    date_of_birth: Optional[datetime] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[dict] = None
    health_conditions: Optional[List[str]] = []
    fitness_goals: Optional[List[str]] = []
    join_date: datetime = datetime.utcnow()
    notes: Optional[str] = None

    class Settings:
        name = "members"