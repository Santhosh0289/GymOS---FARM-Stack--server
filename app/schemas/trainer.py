from pydantic import BaseModel
from typing import Optional, List

class TrainerOut(BaseModel):
    id: str
    specializations: List[str]
    certifications: List[str]
    bio: Optional[str]
    experience_years: int
    hourly_rate: float
    rating: float
    total_sessions: int
    is_available: bool

class TrainerUpdate(BaseModel):
    specializations: Optional[List[str]] = None
    certifications: Optional[List[str]] = None
    bio: Optional[str] = None
    experience_years: Optional[int] = None
    hourly_rate: Optional[float] = None
    availability: Optional[dict] = None