from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
import bcrypt
from app.models.user import User, UserRole
from app.auth.jwt_handler import create_access_token
from app.auth.dependencies import require_admin
from pydantic import BaseModel, EmailStr
from typing import Optional
import os
from app.config import settings

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Store in .env — only admin knows this
ADMIN_INVITE_CODE = settings.ADMIN_INVITE_CODE

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.member
    invite_code: Optional[str] = None

@router.post("/register")
async def register(data: RegisterRequest):
    existing = await User.find_one(User.email == data.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Determine role
    role = data.role
    if data.invite_code:
        if data.invite_code == ADMIN_INVITE_CODE:
            role = UserRole.admin
        else:
            raise HTTPException(status_code=403, detail="Invalid invite code")

    # Prevent selecting admin role without invite code
    if data.role == UserRole.admin and not data.invite_code:
        raise HTTPException(status_code=403, detail="Admin registration requires invite code")

    hashed = hash_password(data.password)
    user = User(name=data.name, email=data.email, hashed_password=hashed, role=role)
    await user.insert()
    return {"message": "User registered successfully", "id": str(user.id)}

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = await User.find_one(User.email == form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user.email, "role": user.role})
    return {"access_token": token, "token_type": "bearer", "role": user.role, "name": user.name}

@router.get("/invite-code", dependencies=[Depends(require_admin)])
async def get_invite_code():
    """Only existing admins can view the invite code"""
    return {"invite_code": ADMIN_INVITE_CODE}