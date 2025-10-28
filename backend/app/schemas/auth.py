from pydantic import BaseModel, EmailStr, Field

from .user import UserCreate, UserRead


class RegisterRequest(UserCreate):
    pass


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthTokens(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    role: str
    exp: int


class RegisterResponse(BaseModel):
    user: UserRead
    tokens: AuthTokens

