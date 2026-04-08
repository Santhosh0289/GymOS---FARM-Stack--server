from beanie import Document, Link
from typing import Optional
from datetime import datetime
from enum import Enum
from app.models.user import User
from app.models.membership import Membership

class SubscriptionStatus(str, Enum):
    active = "active"
    expired = "expired"
    frozen = "frozen"
    cancelled = "cancelled"

class Subscription(Document):
    user: Link[User]
    membership: Link[Membership]
    start_date: datetime
    end_date: datetime
    status: SubscriptionStatus = SubscriptionStatus.active
    amount_paid: float
    payment_method: Optional[str] = None
    auto_renew: bool = False
    frozen_at: Optional[datetime] = None
    frozen_days: int = 0

    class Settings:
        name = "subscriptions"