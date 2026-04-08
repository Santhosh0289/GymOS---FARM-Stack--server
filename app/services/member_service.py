from app.models.member import Member
from app.models.user import User
from app.models.subscription import Subscription, SubscriptionStatus
from datetime import datetime

async def get_or_create_member(user: User) -> Member:
    member = await Member.find_one(Member.user.id == user.id)
    if not member:
        member = Member(user=user)
        await member.insert()
    return member

async def get_active_subscription(user: User):
    return await Subscription.find_one(
        Subscription.user.id == user.id,
        Subscription.status == SubscriptionStatus.active,
        fetch_links=True
    )

async def check_subscription_expiry():
    """Call this periodically to mark expired subscriptions."""
    now = datetime.utcnow()
    active_subs = await Subscription.find(
        Subscription.status == SubscriptionStatus.active
    ).to_list()
    for sub in active_subs:
        if sub.end_date < now:
            sub.status = SubscriptionStatus.expired
            await sub.save()