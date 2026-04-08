from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class MembershipOut(BaseModel):
    id: str
    name: str
    description: Optional[str]
    price: float
    duration_days: int
    features: List[str]
    max_classes_per_month: Optional[int]
    is_active: bool
    created_at: datetime

class SubscriptionOut(BaseModel):
    id: str
    start_date: datetime
    end_date: datetime
    status: str
    amount_paid: float
    auto_renew: bool
    
class MembershipCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    duration_days: int
    features: List[str] = []
    max_classes_per_month: Optional[int] = None