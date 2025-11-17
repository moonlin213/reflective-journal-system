import uuid
from sqlalchemy import Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base, gen_uuid


class FollowUp(Base):
    __tablename__ = "followups"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"))
    learnings: Mapped[str] = mapped_column(Text)
    application: Mapped[str] = mapped_column(Text)
    next_steps: Mapped[str] = mapped_column(Text)
    created_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))


class Prompt(Base):
    __tablename__ = "prompts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"))
    model: Mapped[str | None] = mapped_column(Text)
    questions_json: Mapped[dict | None] = mapped_column(JSONB)
    adopted_indices: Mapped[dict | None] = mapped_column(JSONB)

