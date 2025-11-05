from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from backend.app import schemas
from backend.app.database import get_db
from backend.app.repositories.user_repository import UserRepository
from backend.app.utils.security import create_access_token, verify_password

router = APIRouter()


@router.post("/register", response_model=schemas.UserRead, status_code=status.HTTP_201_CREATED)
def register(user_in: schemas.RegisterRequest, db: Session = Depends(get_db)):
    """register a new user"""
    user_repo = UserRepository(db)
    user = user_repo.get_user_by_email(email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
    user = user_repo.create_user(user_in=user_in)
    return user


@router.post("/login", response_model=schemas.LoginResponse)
def login(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    """login user and return tokens"""
    user_repo = UserRepository(db)
    user = user_repo.get_user_by_email(email=form_data.username)
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_data = {"sub": user.email, "role": user.role}
    access_token = create_access_token(access_token_data)
    # in a real app, you'd create and store a refresh token
    return schemas.LoginResponse(
        access_token=access_token,
        refresh_token=access_token,
        user_id=user.id,
        role=user.role,
    )


@router.post("/refresh", response_model=schemas.AuthTokens)
def refresh():
    """refresh token endpoint (placeholder)"""
    # this would normally take a refresh token and issue a new access token
    raise HTTPException(status_code=501, detail="Not implemented")


