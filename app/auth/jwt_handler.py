from datetime import datetime, timedelta
from typing import Optional, Any, Dict
from jose import JWTError, jwt
from app.config import settings


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None,
    token_type: str = "access",
    include_user_info: bool = True
) -> str:
    """
    Create JWT access token with enhanced flexibility.
    
    Args:
        data: Dictionary containing user claims (e.g., sub, role, name, etc.)
        expires_delta: Custom expiration time (overrides settings)
        token_type: Type of token ('access' or 'refresh')
        include_user_info: Whether to include additional user info in token
        
    Returns:
        Encoded JWT token as string
    """
    to_encode = data.copy()

    # Set expiration time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),           # Issued at
        "type": token_type,                 # access or refresh
    })

    
    return jwt.encode(
        to_encode, 
        settings.SECRET_KEY, 
        algorithm=settings.ALGORITHM
    )


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify JWT token and return payload if valid.
    
    Returns None if token is invalid or expired.
    """
    try:
        payload = jwt.decode(
            token, 
            settings.SECRET_KEY, 
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError as e:
        print("Token verification failed", e)
        return None
    except Exception:
        # Catch any unexpected errors
        return None


