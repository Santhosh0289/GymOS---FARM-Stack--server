import bcrypt
from app.models.user import User
from app.auth.jwt_handler import create_access_token
from fastapi import HTTPException, status
from app.models.user import User, UserRole
from app.schemas.user import RegisterRequest
from app.config import settings



# Admin invite code from settings
ADMIN_INVITE_CODE = settings.ADMIN_INVITE_CODE

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))

async def register_user(data: RegisterRequest) -> dict:
    """
    Business logic for user registration with proper role handling.
    """
    # Check if email already exists
    existing = await User.find_one(User.email == data.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    role = data.role

    # Handle invite code logic
    if data.invite_code:
        if data.invite_code == ADMIN_INVITE_CODE:
            role = UserRole.admin
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid invite code"
            )

    # Prevent direct admin registration without invite code
    if data.role == UserRole.admin and not data.invite_code:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin registration requires a valid invite code"
        )

    # Hash password and create user
    hashed_password = hash_password(data.password)
    user = User(
        name=data.name,
        email=data.email,
        hashed_password=hashed_password,
        role=role
    )

    await user.insert()

    return {
        "message": "User registered successfully",
        "id": str(user.id),
        "role": role.value
    }


async def authenticate_and_login(email: str, password: str) -> dict:
    """
    Business logic for login: authenticate user and generate token.
    """
    user = await User.find_one(User.email == email)
    
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate JWT token
    token = create_access_token({"sub": user.email, "role": user.role.value})

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user.role.value,
        "name": user.name
    }


async def get_admin_invite_code() -> dict:
    """Only admins can retrieve the invite code (called from router with dependency)"""
    return {"invite_code": ADMIN_INVITE_CODE}