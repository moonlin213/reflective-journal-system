import uuid
from typing import List, Literal, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class JournalSkillRead(BaseModel):
    skill_id: int
    position: int | None

    class Config:
        from_attributes = True

class JournalBase(BaseModel):
    status: str
    case_summary: str
    self_eval_good: str
    self_eval_improve: str
    consultation_id: uuid.UUID | None = None
    skill_ids: list[int] = []


class JournalCreate(JournalBase):
    pass


class JournalUpdate(JournalBase):
    pass


class JournalRead(JournalBase):
    id: uuid.UUID
    student_id: uuid.UUID
    skills: list[JournalSkillRead] = []

    class Config:
        from_attributes = True


class JournalVersionRead(BaseModel):
    id: uuid.UUID
    journal_id: uuid.UUID
    version_no: int
    snapshot: dict
    created_at: datetime
    created_by: Optional[uuid.UUID] = None

    model_config = {"from_attributes": True}

