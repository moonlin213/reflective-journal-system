import uuid
from typing import List
from sqlalchemy import Text, Integer, ForeignKey, JSON, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base, TimestampMixin, LockVersionMixin, gen_uuid
from datetime import datetime


class Journal(Base, TimestampMixin, LockVersionMixin):
    __tablename__ = "journals"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    consultation_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("consultations.id"))
    status: Mapped[str] = mapped_column(Text, default="draft")  # 'draft' or 'submitted'
    case_summary: Mapped[str] = mapped_column(Text)
    self_eval_good: Mapped[str] = mapped_column(Text)
    self_eval_improve: Mapped[str] = mapped_column(Text)
    cl_type_id: Mapped[int | None] = mapped_column(ForeignKey("dict_cl_type.id"))
    cl_main_indication_id: Mapped[int | None] = mapped_column(ForeignKey("dict_cl_indication.id"))
    cl_other_text: Mapped[str | None] = mapped_column(Text)
    word_count: Mapped[int | None] = mapped_column(Integer)
    submitted_at: Mapped[datetime | None]
    deleted_at: Mapped[datetime | None]
    submitted_version_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("journal_versions.id"))

    # relationships
    student: Mapped["User"] = relationship("User")
    consultation: Mapped["Consultation"] = relationship("Consultation")
    skills: Mapped[List["JournalSkill"]] = relationship("JournalSkill", back_populates="journal", cascade="all, delete-orphan")


class JournalSkill(Base):
    __tablename__ = "journal_skills"

    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"), primary_key=True)
    skill_id: Mapped[int] = mapped_column(ForeignKey("dict_skill.id"), primary_key=True)
    position: Mapped[int | None]

    journal: Mapped["Journal"] = relationship("Journal", back_populates="skills")
    skill: Mapped["DictSkill"] = relationship("DictSkill")


class JournalVersion(Base):
    __tablename__ = "journal_versions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"))
    version_no: Mapped[int] = mapped_column(Integer)
    snapshot: Mapped[dict] = mapped_column(JSONB)
    created_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    
    __table_args__ = (UniqueConstraint("journal_id", "version_no", name="uq_journal_version"),)

