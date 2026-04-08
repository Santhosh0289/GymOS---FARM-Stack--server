from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import get_current_user, require_admin
from app.models.user import User
from app.models.member import Member
from pydantic import BaseModel
from typing import Optional, List

router = APIRouter(prefix="/api/members", tags=["members"])

class MemberProfileUpdate(BaseModel):
    phone: Optional[str] = None
    address: Optional[str] = None
    fitness_goals: Optional[List[str]] = None
    health_conditions: Optional[List[str]] = None
    emergency_contact: Optional[dict] = None

@router.get("/me")
async def get_my_profile(current_user: User = Depends(get_current_user)):
    member = await Member.find_one(Member.user.id == current_user.id, fetch_links=True)
    if not member:
        return {"user": current_user.dict(exclude={"hashed_password"})}
    return member

@router.put("/me")
async def update_my_profile(data: MemberProfileUpdate, current_user: User = Depends(get_current_user)):
    member = await Member.find_one(Member.user.id == current_user.id)
    if not member:
        member = Member(user=current_user, **data.dict(exclude_none=True))
        await member.insert()
    else:
        await member.set(data.dict(exclude_none=True))
    return {"message": "Profile updated"}

@router.get("/", dependencies=[Depends(require_admin)])
async def list_members():
    members = await Member.find_all().to_list()
    return members