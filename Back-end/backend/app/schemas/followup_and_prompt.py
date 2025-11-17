import uuid
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class FollowUpBase(BaseModel):
    learnings: str
    application: str
    next_steps: str


class FollowUpCreate(FollowUpBase):
    pass


class FollowUpRead(FollowUpBase):
    id: uuid.UUID
    journal_id: uuid.UUID
    created_at: datetime
    created_by: Optional[uuid.UUID]

    model_config = {"from_attributes": True}


class PromptRead(BaseModel):
    id: uuid.UUID
    journal_id: uuid.UUID
    questions: List[str]
    adopted_indices: Optional[List[int]]

    model_config = {"from_attributes": True}

