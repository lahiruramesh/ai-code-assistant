from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from ..database.models import User
from ..database.service import DatabaseService

security = HTTPBearer()
db_service = DatabaseService()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> User:
    """
    Authenticate the current user from the Authorization header.

    The token should be the user's session token that was returned
    during OAuth login. This ensures the caller can only act as themselves.
    """
    token = credentials.credentials

    # Look up user by their session token
    user = await db_service.get_user_by_session_token(token)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    )
) -> Optional[User]:
    """
    Optionally authenticate the current user.
    Returns None if no valid credentials are provided.
    """
    if credentials is None:
        return None

    token = credentials.credentials
    user = await db_service.get_user_by_session_token(token)
    return user
