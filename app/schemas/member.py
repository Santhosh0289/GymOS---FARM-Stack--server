from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class MemberOut(BaseModel):
    id: str
    phone: Optional[str]
    address: Optional[str]
    emergency_contact: Optional[dict]
    health_conditions: Optional[List[str]]
    fitness_goals: Optional[List[str]]
    join_date: datetime
    notes: Optional[str]