from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_user, require_admin
from app.models.membership import Membership
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.user import User
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/memberships", tags=["memberships"])

class MembershipCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    duration_days: int
    features: List[str] = []
    max_classes_per_month: Optional[int] = None

@router.get("/")
async def list_memberships():
    return await Membership.find(Membership.is_active == True).to_list()

@router.post("/", dependencies=[Depends(require_admin)])
async def create_membership(data: MembershipCreate):
    plan = Membership(**data.dict())
    await plan.insert()
    return {"message": "Membership plan created", "id": str(plan.id)}

@router.post("/{membership_id}/subscribe")
async def subscribe(membership_id: str, current_user: User = Depends(get_current_user)):
    plan = await Membership.get(membership_id)
    if not plan:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Plan not found")
    start = datetime.utcnow()
    end = start + timedelta(days=plan.duration_days)
    sub = Subscription(user=current_user, membership=plan, start_date=start,
                       end_date=end, amount_paid=plan.price)
    await sub.insert()
    return {"message": "Subscribed successfully", "expires": end}

@router.get("/my-subscription")
async def my_subscription(current_user: User = Depends(get_current_user)):
    sub = await Subscription.find_one(
        Subscription.user.id == current_user.id,
        Subscription.status == SubscriptionStatus.active,
        fetch_links=True
    )
    return sub