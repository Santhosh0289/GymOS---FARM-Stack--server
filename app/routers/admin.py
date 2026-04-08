from fastapi import APIRouter, Depends
from app.auth.dependencies import require_admin
from app.models.user import User
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.booking import Booking
from app.models.workout import Workout
from datetime import datetime

router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.get("/dashboard")
async def admin_dashboard(admin: User = Depends(require_admin)):
    print(admin.name, admin.email)
    total_members = await User.find(User.role == "member").count()
    total_trainers = await User.find(User.role == "trainer").count()
    active_subs = await Subscription.find(Subscription.status == SubscriptionStatus.active).count()
    total_bookings = await Booking.count()
    return {
        "total_members": total_members,
        "total_trainers": total_trainers,
        "active_subscriptions": active_subs,
        "total_bookings": total_bookings
    }

@router.get("/users")
async def list_all_users(admin: User = Depends(require_admin)):
    users = await User.find_all().to_list()
    return [u.dict(exclude={"hashed_password"}) for u in users]