from fastapi import APIRouter, Depends
from app.services.membership_service import membership_service
from app.schemas.membership import MembershipCreate
from app.models.user import User
from app.auth.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/api/memberships", tags=["memberships"])


@router.get("/")
async def list_memberships():
    """List all active membership plans"""
    return await membership_service.list_active_memberships()


@router.post("/", dependencies=[Depends(require_admin)])
async def create_membership(data: MembershipCreate):
    """Create a new membership plan (Admin only)"""
    plan = await membership_service.create_membership(data)
    return {
        "message": "Membership plan created successfully",
        "id": str(plan.id)
    }


@router.post("/{membership_id}/subscribe")
async def subscribe(
    membership_id: str, 
    current_user: User = Depends(get_current_user)
):
    """Subscribe to a membership plan"""
    subscription = await membership_service.subscribe_to_plan(membership_id, current_user)
    
    return {
        "message": "Subscribed successfully",
        "subscription_id": str(subscription.id),
        "expires": subscription.end_date
    }


@router.get("/my-subscription")
async def my_subscription(current_user: User = Depends(get_current_user)):
    """Get current user's active subscription"""
    subscription = await membership_service.get_my_subscription(current_user)
    if not subscription:
        return {"message": "No active subscription found"}
    return subscription