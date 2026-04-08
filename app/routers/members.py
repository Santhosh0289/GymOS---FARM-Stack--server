from fastapi import APIRouter, Depends
from app.services.member_service import member_service
from app.schemas.member import MemberProfileUpdate
from app.models.user import User
from app.auth.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/api/members", tags=["members"])


@router.get("/me")
async def get_my_profile(current_user: User = Depends(get_current_user)):
    """Get current user's member profile"""
    return await member_service.get_my_profile(current_user)


@router.put("/me")
async def update_my_profile(
    data: MemberProfileUpdate, 
    current_user: User = Depends(get_current_user)
):
    """Update or create current user's member profile"""
    return await member_service.update_my_profile(data, current_user)


@router.get("/", dependencies=[Depends(require_admin)])
async def list_members():
    """List all members - Admin only"""
    return await member_service.list_all_members()