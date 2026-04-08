from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ClassOut(BaseModel):
    id: str
    name: str
    description: Optional[str]
    category: str
    start_time: datetime
    end_time: datetime
    capacity: int
    enrolled_count: int
    location: Optional[str]
    is_cancelled: bool

class ClassCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: str
    start_time: datetime
    end_time: datetime
    capacity: int
    location: Optional[str] = None