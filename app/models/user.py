from beanie import Document
from pydantic import EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    member = "member"
    trainer = "trainer"
    admin = "admin"

class User(Document):
    name: str
    email: EmailStr
    hashed_password: str
    role: UserRole = UserRole.member
    is_active: bool = True
    created_at: datetime = datetime.utcnow()
    profile_image: Optional[str] = None

    class Settings:
        name = "users"