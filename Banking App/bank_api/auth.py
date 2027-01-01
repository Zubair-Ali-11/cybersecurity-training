"""Password hashing and JWT authentication."""
import os
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from database import get_db
from models import User

# The key that signs tokens. Set the SECRET_KEY environment variable in real use.
# The random fallback means old tokens stop working when the server restarts.
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_urlsafe(32)
ALGORITHM = "HS256"
TOKEN_MINUTES = 30

# Reads the "Authorization: Bearer <token>" header.
# tokenUrl also powers the "Authorize" button in /docs.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    data = password.encode()
    if len(data) > 72:  # too long to be a registered password
        return False
    return bcrypt.checkpw(data, password_hash.encode())


def create_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),  # "subject": who the token belongs to
        "exp": datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    """Add this to any endpoint that requires login."""
    error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Checks both the signature and the expiry time.
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise error

    user = db.get(User, user_id)
    if user is None:
        raise error
    return user


def user_has_permission(user: User, permission_name: str) -> bool:
    """True if ANY of the user's roles carries this permission.
    E.g. user.roles = [admin], admin.permissions = [users:list, ...]"""
    return any(
        permission.name == permission_name
        for role in user.roles
        for permission in role.permissions
    )


def require_permission(permission_name: str):
    """Dependency FACTORY: call it with a permission name to get a
    dependency for that specific permission, e.g.:
        Depends(require_permission("users:list"))
    This lets one function cover any permission, instead of writing
    a separate require_admin()-style check for each one."""

    def checker(user: User = Depends(get_current_user)) -> User:
        if not user_has_permission(user, permission_name):
            raise HTTPException(403, f"Missing permission: {permission_name}")
        return user

    return checker
