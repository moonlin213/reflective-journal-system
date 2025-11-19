import uuid
from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Any
from datetime import datetime


class TranscriptRead(BaseModel):
    audio_blob_id: uuid.UUID
    text: Optional[str] = None
    segments_json: Optional[List[Any]] = Field(None, serialization_alias="segments")
    engine: Optional[str] = None
    lang: Optional[str] = None
    confidence: Optional[float] = None
    
    model_config = {
        "from_attributes": True,
        "populate_by_name": True
    }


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

