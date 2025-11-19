import uuid
from typing import List
from sqlalchemy import Text, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base, TimestampMixin, LockVersionMixin, gen_uuid


class Feedback(Base, TimestampMixin, LockVersionMixin):
    __tablename__ = "feedback"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"))
    supervisor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    text: Mapped[str] = mapped_column(Text)
    rating: Mapped[int | None]
    
    # relationships
    journal: Mapped["Journal"] = relationship("Journal")
    supervisor: Mapped["User"] = relationship("User")
    audio_blob: Mapped["AudioBlob"] = relationship("AudioBlob", back_populates="feedback", uselist=False, cascade="all, delete-orphan")


class AudioBlob(Base, TimestampMixin):
    __tablename__ = "audio_blobs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    feedback_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("feedback.id"))
    object_key: Mapped[str] = mapped_column(Text)
    content_type: Mapped[str | None] = mapped_column(Text)
    size_bytes: Mapped[int | None]
    status: Mapped[str] = mapped_column(Text, default="uploaded")

    # relationships
    feedback: Mapped["Feedback"] = relationship("Feedback", back_populates="audio_blob")
    transcript: Mapped["Transcript"] = relationship("Transcript", back_populates="audio_blob", uselist=False, cascade="all, delete-orphan")


class Transcript(Base):
    __tablename__ = "transcripts"
    
    audio_blob_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("audio_blobs.id"), primary_key=True)
    text: Mapped[str | None] = mapped_column(Text)
    segments_json: Mapped[dict | None] = mapped_column(JSONB)
    engine: Mapped[str | None] = mapped_column(Text)
    lang: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[float | None]

    # relationships
    audio_blob: Mapped["AudioBlob"] = relationship("AudioBlob", back_populates="transcript")

