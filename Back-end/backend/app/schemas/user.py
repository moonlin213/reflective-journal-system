import uuid
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Literal


class UserBase(BaseModel):
    email: EmailStr
    display_name: str = Field(..., max_length=100)
    role: Literal["student", "supervisor", "convenor"]


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserRead(UserBase):
    id: uuid.UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }


class UserRoleUpdate(BaseModel):
    role: Literal["student", "supervisor", "convenor"]


class StudentStats(BaseModel):
    id: uuid.UUID
    display_name: str
    email: EmailStr
    total_journals: int
    needs_feedback_count: int