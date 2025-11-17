from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from pydantic import ValidationError

from backend.app import models
from backend.app.config import settings
from backend.app.database import get_db
from backend.app.repositories.user_repository import UserRepository
from backend.app.schemas import auth as auth_schema

reusable_oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    db: Session = Depends(get_db), token: str = Depends(reusable_oauth2)
) -> models.User:
    """get current user from jwt token"""
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM]
        )
        token_data = auth_schema.TokenPayload(**payload)
    except (JWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    
    user_repo = UserRepository(db)
    user = user_repo.get_user_by_email(email=token_data.sub)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def require_supervisor(current_user: models.User = Depends(get_current_user)):
    """Dependency to require 'supervisor' role."""
    if current_user.role != "supervisor":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The user does not have enough privileges",
        )
    return current_user


def require_convenor(current_user: models.User = Depends(get_current_user)):
    """Dependency to require 'convenor' role."""
    if current_user.role != "convenor":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The user does not have enough privileges",
        )
    return current_user

