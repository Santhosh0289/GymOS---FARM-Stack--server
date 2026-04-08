from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime

from app.models.user import User
from app.models.member import Member
from app.models.subscription import Subscription, SubscriptionStatus
from app.schemas.member import MemberProfileUpdate


class MemberService:

    @staticmethod
    async def get_my_profile(current_user: User) -> dict:
        """Get current user's member profile (or basic user info if profile doesn't exist)"""
        member = await Member.find_one(
            Member.user.id == current_user.id, 
            fetch_links=True
        )
        
        if not member:
            # Return basic user info without sensitive data
            user_data = current_user.model_dump(exclude={"hashed_password"})
            return {"user": user_data, "profile": None}
        
        return member

    @staticmethod
    async def update_my_profile(data: MemberProfileUpdate, current_user: User) -> dict:
        """Update or create member profile"""
        member = await Member.find_one(Member.user.id == current_user.id)

        if not member:
            # Create new member profile
            member = Member(
                user=current_user,
                **data.model_dump(exclude_none=True)
            )
            await member.insert()
            return {"message": "Member profile created successfully"}
        else:
            # Update existing member profile
            await member.set(data.model_dump(exclude_none=True))
            return {"message": "Member profile updated successfully"}

    @staticmethod
    async def list_all_members() -> List[Member]:
        """List all members (Admin only)"""
        members = await Member.find_all(fetch_links=True).to_list()
        return members

    @staticmethod
    async def get_or_create_member(user: User) -> Member:
        """Get existing member or create new one"""
        member = await Member.find_one(Member.user.id == user.id)
        if not member:
            member = Member(user=user)
            await member.insert()
        return member

    @staticmethod
    async def get_active_subscription(user: User):
        """Get user's currently active subscription"""
        return await Subscription.find_one(
            Subscription.user.id == user.id,
            Subscription.status == SubscriptionStatus.active,
            fetch_links=True
        )

    @staticmethod
    async def check_and_expire_subscriptions():
        """Mark expired subscriptions as expired. Best called via background task or cron."""
        now = datetime.utcnow()
        
        active_subs = await Subscription.find(
            Subscription.status == SubscriptionStatus.active
        ).to_list()

        expired_count = 0
        for sub in active_subs:
            if sub.end_date < now:
                sub.status = SubscriptionStatus.expired
                await sub.save()
                expired_count += 1

        return {"message": f"Checked subscriptions. {expired_count} expired."}


# Global service instance
member_service = MemberService()