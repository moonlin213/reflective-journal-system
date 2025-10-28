import uuid
from typing import List
from sqlalchemy import Text, Integer, ForeignKey, JSON, UniqueConstraint, Table, Column, Boolean, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base, TimestampMixin, LockVersionMixin, gen_uuid
from datetime import datetime


class Journal(Base, TimestampMixin, LockVersionMixin):
    __tablename__ = "journals"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    course_code: Mapped[str] = mapped_column(ForeignKey("dict_course.code"))
    consultation_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("consultations.id"))
    status: Mapped[str] = mapped_column(Text, default="draft")  # 'draft' or 'submitted'
    case_summary: Mapped[str] = mapped_column(Text)
    self_eval_good: Mapped[str] = mapped_column(Text)
    self_eval_improve: Mapped[str] = mapped_column(Text)
    concluding_comments: Mapped[str | None] = mapped_column(Text)

    # 8521: CL fields
    cl_type_id: Mapped[int | None] = mapped_column(ForeignKey("dict_cl_type.id"))
    cl_type_other_text: Mapped[str | None] = mapped_column(Text)
    cl_main_indication_id: Mapped[int | None] = mapped_column(ForeignKey("dict_cl_indication.id"))
    cl_indication_other_text: Mapped[str | None] = mapped_column(Text)
    skills_other_text: Mapped[str | None] = mapped_column(Text)

    # 8522: PC fields
    pc_consult_type_id: Mapped[int | None] = mapped_column(ForeignKey("dict_pc_consult_type.id"))
    pc_consult_type_other_text: Mapped[str | None] = mapped_column(Text)

    word_count: Mapped[int | None] = mapped_column(Integer)
    submitted_at: Mapped[datetime | None]
    deleted_at: Mapped[datetime | None]
    submitted_version_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("journal_versions.id"))

    # relationships
    student: Mapped["User"] = relationship("User")
    consultation: Mapped["Consultation"] = relationship("Consultation")
    skills: Mapped[List["JournalSkill"]] = relationship("JournalSkill", back_populates="journal", cascade="all, delete-orphan")
    competencies_unsat: Mapped[List["DictPcCompetency"]] = relationship(secondary="journal_competency_unsat")
    supervisor_reflection: Mapped["JournalSupervisorReflection"] = relationship(back_populates="journal", cascade="all, delete-orphan")
    custom_qas: Mapped[List["JournalCustomQA"]] = relationship(back_populates="journal", cascade="all, delete-orphan")

    __table_args__ = (
        Index('uq_journal_student_consultation', student_id, consultation_id, unique=True, postgresql_where=consultation_id.isnot(None)),
    )


class JournalSkill(Base):
    __tablename__ = "journal_skills"

    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"), primary_key=True)
    skill_id: Mapped[int] = mapped_column(ForeignKey("dict_skill.id"), primary_key=True)
    position: Mapped[int] = mapped_column(Integer, nullable=False)

    journal: Mapped["Journal"] = relationship("Journal", back_populates="skills")
    skill: Mapped["DictSkill"] = relationship("DictSkill")

    __table_args__ = (
        UniqueConstraint('journal_id', 'position', name='uq_journal_skill_position'),
    )


journal_competency_unsat = Table(
    'journal_competency_unsat',
    Base.metadata,
    Column('journal_id', UUID(as_uuid=True), ForeignKey('journals.id'), primary_key=True),
    Column('competency_id', Integer, ForeignKey('dict_pc_competency.id'), primary_key=True)
)


class JournalSupervisorReflection(Base, LockVersionMixin):
    __tablename__ = "journal_sup_reflection"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"), unique=True)

    # 8521 fields
    rating_1_to_5: Mapped[int | None]
    considered_for_assessment: Mapped[bool | None]
    sup_did_well: Mapped[str | None] = mapped_column(Text)
    sup_improve_tips: Mapped[str | None] = mapped_column(Text)
    overall_learn_apply: Mapped[str | None] = mapped_column(Text)

    # 8522 fields
    pc_feedback_received: Mapped[str | None] = mapped_column(Text)
    pc_steps_for_improvement: Mapped[str | None] = mapped_column(Text)
    
    locked_at: Mapped[datetime | None]

    journal: Mapped["Journal"] = relationship("Journal", back_populates="supervisor_reflection")


class JournalCustomQA(Base):
    __tablename__ = "journal_custom_qas"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"))
    section_code: Mapped[str] = mapped_column(Text)
    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)
    order: Mapped[int] = mapped_column(Integer)

    journal: Mapped["Journal"] = relationship("Journal", back_populates="custom_qas")


class JournalVersion(Base):
    __tablename__ = "journal_versions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"))
    version_no: Mapped[int] = mapped_column(Integer)
    snapshot: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    created_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    
    __table_args__ = (UniqueConstraint("journal_id", "version_no", name="uq_journal_version"),)

