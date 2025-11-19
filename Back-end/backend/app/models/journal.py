import uuid
from typing import List
from datetime import date, time, datetime
from sqlalchemy import Text, Integer, ForeignKey, JSON, UniqueConstraint, Table, Column, Boolean, Index, Date, Time
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base, TimestampMixin, LockVersionMixin, gen_uuid

from .dicts import (
    DictPcCompetency, DictClCompetency, DictPcSpecialTech,
    DictPcPatientCondition, DictClLensType
)
from .user import User


class Journal(Base, TimestampMixin, LockVersionMixin):
    __tablename__ = "journals"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    course_code: Mapped[str] = mapped_column(ForeignKey("dict_course.code"))
    clinic_id: Mapped[int | None] = mapped_column(ForeignKey("dict_clinic.id"))
    visit_type_id: Mapped[int | None] = mapped_column(ForeignKey("dict_visit_type.id"))
    clinic_other_text: Mapped[str | None] = mapped_column(Text)
    visit_other_text: Mapped[str | None] = mapped_column(Text)
    consultation_date: Mapped[date | None] = mapped_column(Date)
    consultation_time: Mapped[time | None] = mapped_column(Time)
    patient_initials: Mapped[str | None] = mapped_column(Text)
    patient_local_id: Mapped[str | None] = mapped_column(Text)
    patient_age_years: Mapped[int | None]
    
    status: Mapped[str] = mapped_column(Text, default="draft")  # 'draft' or 'submitted'
    case_summary: Mapped[str] = mapped_column(Text)
    self_eval_good: Mapped[str] = mapped_column(Text)
    self_eval_improve: Mapped[str] = mapped_column(Text)
    concluding_comments: Mapped[str | None] = mapped_column(Text)

    # 8521: CL fields
    cl_type_id: Mapped[int | None] = mapped_column(ForeignKey("dict_cl_type.id"))
    cl_type_other_text: Mapped[str | None] = mapped_column(Text)

    # 8522: PC fields
    pc_consult_type_id: Mapped[int | None] = mapped_column(ForeignKey("dict_pc_consult_type.id"))
    pc_consult_type_other_text: Mapped[str | None] = mapped_column(Text)

    word_count: Mapped[int | None] = mapped_column(Integer)
    submitted_at: Mapped[datetime | None]
    deleted_at: Mapped[datetime | None]
    submitted_version_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("journal_versions.id"))
    
    # ai-generated feedback fields
    ai_summary: Mapped[str | None] = mapped_column(Text)
    ai_questions: Mapped[List[str] | None] = mapped_column(JSON)

    # relationships
    student: Mapped["User"] = relationship("User")
    pc_competencies_unsat: Mapped[List[DictPcCompetency]] = relationship(secondary="journal_pc_competency_unsat")
    cl_competencies_unsat: Mapped[List[DictClCompetency]] = relationship(secondary="journal_cl_competency_unsat")
    pc_special_techniques: Mapped[List[DictPcSpecialTech]] = relationship(secondary="journal_pc_special_tech")
    pc_patient_conditions: Mapped[List[DictPcPatientCondition]] = relationship(secondary="journal_pc_patient_condition")
    cl_lens_types: Mapped[List[DictClLensType]] = relationship(secondary="journal_cl_lens_type")

    supervisor_reflection: Mapped["JournalSupervisorReflection"] = relationship(back_populates="journal", cascade="all, delete-orphan")
    feedbacks: Mapped[List["Feedback"]] = relationship(back_populates="journal", cascade="all, delete-orphan")
    custom_qas: Mapped[List["JournalCustomQA"]] = relationship(back_populates="journal", cascade="all, delete-orphan")

    __table_args__ = (
        # Index('uq_journal_student_consultation', student_id, consultation_id, unique=True, postgresql_where=consultation_id.isnot(None)),
    )


journal_competency_unsat = Table(
    'journal_competency_unsat',
    Base.metadata,
    Column('journal_id', UUID(as_uuid=True), ForeignKey('journals.id'), primary_key=True),
    Column('competency_id', Integer, ForeignKey('dict_pc_competency.id'), primary_key=True)
)

journal_pc_competency_unsat = Table(
    'journal_pc_competency_unsat',
    Base.metadata,
    Column('journal_id', UUID(as_uuid=True), ForeignKey('journals.id'), primary_key=True),
    Column('competency_id', Integer, ForeignKey('dict_pc_competency.id'), primary_key=True)
)

journal_cl_competency_unsat = Table(
    'journal_cl_competency_unsat',
    Base.metadata,
    Column('journal_id', UUID(as_uuid=True), ForeignKey('journals.id'), primary_key=True),
    Column('competency_id', Integer, ForeignKey('dict_cl_competency.id'), primary_key=True)
)

journal_pc_special_tech = Table(
    'journal_pc_special_tech',
    Base.metadata,
    Column('journal_id', UUID(as_uuid=True), ForeignKey('journals.id'), primary_key=True),
    Column('technique_id', Integer, ForeignKey('dict_pc_special_tech.id'), primary_key=True)
)

journal_pc_patient_condition = Table(
    'journal_pc_patient_condition',
    Base.metadata,
    Column('journal_id', UUID(as_uuid=True), ForeignKey('journals.id'), primary_key=True),
    Column('condition_id', Integer, ForeignKey('dict_pc_patient_condition.id'), primary_key=True)
)

journal_cl_lens_type = Table(
    'journal_cl_lens_type',
    Base.metadata,
    Column('journal_id', UUID(as_uuid=True), ForeignKey('journals.id'), primary_key=True),
    Column('lens_type_id', Integer, ForeignKey('dict_cl_lens_type.id'), primary_key=True)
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


class JournalCustomQA(Base, TimestampMixin):
    __tablename__ = "journal_custom_qas"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"), index=True)
    section_code: Mapped[str]
    question: Mapped[str]
    answer: Mapped[str]
    order: Mapped[int]

    journal: Mapped["Journal"] = relationship(back_populates="custom_qas")


class JournalVersion(Base):
    __tablename__ = "journal_versions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    journal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("journals.id"))
    version_no: Mapped[int] = mapped_column(Integer)
    snapshot: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    created_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    
    __table_args__ = (UniqueConstraint("journal_id", "version_no", name="uq_journal_version"),)

