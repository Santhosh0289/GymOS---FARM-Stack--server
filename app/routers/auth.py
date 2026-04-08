from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas.user import RegisterRequest,LoginRequest
from app.models.user import User, UserRole
from app.auth.dependencies import require_admin
from pydantic import BaseModel, EmailStr
from typing import Optional
import os
from app.config import settings
from app.services.auth_service import (
    register_user,
    authenticate_and_login,
    get_admin_invite_code
)


router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register")
async def register(data: RegisterRequest):
    return await register_user(data)

@router.post("/login")
async def login(form_data: LoginRequest):
    print(form_data.email, form_data.password)
    return await authenticate_and_login(
        email=form_data.email,
        password=form_data.password
    )

@router.get("/invite-code", dependencies=[Depends(require_admin)])
async def get_invite_code():
    """Only existing admins can view the invite code"""
    return await get_admin_invite_code()