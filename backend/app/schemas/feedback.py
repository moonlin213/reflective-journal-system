import uuid
from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Any
from datetime import datetime


class TranscriptRead(BaseModel):
    audio_blob_id: uuid.UUID
    text: Optional[str]
    segments: Optional[List[Any]]
    engine: Optional[str]
    lang: Optional[str]
    confidence: Optional[float]
    model_config = {"from_attributes": True}


class AudioBlobRead(BaseModel):
    id: uuid.UUID
    object_key: str
    content_type: Optional[str]
    size_bytes: Optional[int]
    status: Literal["uploaded", "processing", "done", "failed"]
    created_at: datetime
    transcript: Optional[TranscriptRead] = None
    model_config = {"from_attributes": True}


class FeedbackBase(BaseModel):
    text: str
    rating: Optional[int] = Field(None, ge=1, le=5)


class FeedbackCreate(FeedbackBase):
    pass


class FeedbackRead(FeedbackBase):
    id: uuid.UUID
    journal_id: uuid.UUID
    supervisor_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    audio_blob: Optional[AudioBlobRead] = None
    model_config = {"from_attributes": True}

