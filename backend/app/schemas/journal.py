import uuid
from typing import List, Literal, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class JournalBase(BaseModel):
    consultation_id: Optional[uuid.UUID] = None
    case_summary: str
    self_eval_good: str
    self_eval_improve: str
    cl_type_id: Optional[int] = None
    cl_main_indication_id: Optional[int] = None
    cl_other_text: Optional[str] = None
    skill_ids: List[int] = Field(..., max_items=5)


class JournalCreate(JournalBase):
    pass


class JournalUpdate(JournalBase):
    pass


class JournalRead(JournalBase):
    id: uuid.UUID
    student_id: uuid.UUID
    status: Literal["draft", "submitted"]
    submitted_at: Optional[datetime] = None
    word_count: Optional[int] = None
    submitted_version_id: Optional[uuid.UUID] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class JournalVersionRead(BaseModel):
    id: uuid.UUID
    journal_id: uuid.UUID
    version_no: int
    snapshot: dict
    created_at: datetime
    created_by: Optional[uuid.UUID] = None

    model_config = {"from_attributes": True}

