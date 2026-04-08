from fastapi import HTTPException, status
from datetime import datetime, timedelta
from typing import List, Optional

from app.models.membership import Membership
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.user import User
from app.schemas.membership import MembershipCreate


class MembershipService:

    @staticmethod
    async def list_active_memberships() -> List[Membership]:
        """List all active membership plans"""
        memberships = await Membership.find(
            Membership.is_active == True
        ).to_list()
        return memberships

    @staticmethod
    async def create_membership(data: MembershipCreate) -> Membership:
        """Create a new membership plan (Admin only)"""
        plan = Membership(**data.model_dump())
        await plan.insert()
        return plan

    @staticmethod
    async def subscribe_to_plan(membership_id: str, user: User) -> Subscription:
        """Subscribe user to a membership plan"""
        plan = await Membership.get(membership_id)
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Membership plan not found"
            )

        if not plan.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This membership plan is no longer active"
            )

        # Check if user already has an active subscription
        existing_active = await Subscription.find_one(
            Subscription.user.id == user.id,
            Subscription.status == SubscriptionStatus.active
        )
        if existing_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already have an active subscription"
            )

        start_date = datetime.utcnow()
        end_date = start_date + timedelta(days=plan.duration_days)

        subscription = Subscription(
            user=user,
            membership=plan,
            start_date=start_date,
            end_date=end_date,
            amount_paid=plan.price,
            status=SubscriptionStatus.active
        )

        await subscription.insert()

        return subscription

    @staticmethod
    async def get_my_subscription(user: User) -> Optional[Subscription]:
        """Get current user's active subscription"""
        subscription = await Subscription.find_one(
            Subscription.user.id == user.id,
            Subscription.status == SubscriptionStatus.active,
            fetch_links=True
        )
        return subscription


# Global service instance
membership_service = MembershipService()