import uuid
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, conlist
from datetime import datetime

from .consultation import ConsultationCreate, ConsultationRead


class StudentBrief(BaseModel):
    id: uuid.UUID
    display_name: str

    class Config:
        from_attributes = True


class PcCompetencyRead(BaseModel):
    id: int
    code: str
    label: str

    class Config:
        from_attributes = True


class JournalSkillRead(BaseModel):
    skill_id: int
    position: int

    class Config:
        from_attributes = True


class JournalCaseCreate(BaseModel):
    summary: str = Field(..., max_length=600)
    concluding_comments: Optional[str] = Field(None, max_length=600)


class JournalSelfEvalCreate(BaseModel):
    good: str = Field(..., max_length=600)
    improve: str = Field(..., max_length=600)


class JournalExtrasCreate(BaseModel):
    # 8521
    cl_type_id: Optional[int] = None
    cl_type_other_text: Optional[str] = None
    cl_main_indication_id: Optional[int] = None
    cl_indication_other_text: Optional[str] = None
    skills_top5_ids: Optional[conlist(int, min_length=5, max_length=5)] = None
    skills_other_text: Optional[str] = None

    # 8522
    pc_consult_type_id: Optional[int] = None
    pc_consult_type_other_text: Optional[str] = None
    pc_competency_unsat_ids: Optional[List[int]] = []


class JournalCustomQARead(BaseModel):
    id: uuid.UUID
    section_code: str
    question: str
    answer: str
    order: int

    class Config:
        from_attributes = True


class JournalCustomQACreate(BaseModel):
    section_code: str
    question: str
    answer: str
    order: int


class JournalCreate(BaseModel):
    course_code: Literal["OPTM8521", "OPTM8522"]
    consultation_id: Optional[uuid.UUID] = None
    consultation: Optional[ConsultationCreate] = None
    case: JournalCaseCreate
    self_eval: JournalSelfEvalCreate
    extras: JournalExtrasCreate
    custom_qas: List[JournalCustomQACreate] = []


class JournalUpdate(BaseModel):
    # Supports partial updates
    case: Optional[JournalCaseCreate] = None
    self_eval: Optional[JournalSelfEvalCreate] = None
    extras: Optional[JournalExtrasCreate] = None


class JournalSupervisorReflectionBase(BaseModel):
    # 8521
    rating_1_to_5: Optional[int] = Field(None, ge=1, le=5)
    considered_for_assessment: Optional[bool] = None
    sup_did_well: Optional[str] = Field(None, max_length=600)
    sup_improve_tips: Optional[str] = Field(None, max_length=600)
    overall_learn_apply: Optional[str] = Field(None, max_length=1500)

    # 8522
    pc_feedback_received: Optional[str] = Field(None, max_length=800)
    pc_steps_for_improvement: Optional[str] = Field(None, max_length=800)

class JournalSupervisorReflectionCreate(JournalSupervisorReflectionBase):
    pass

class JournalSupervisorReflectionRead(JournalSupervisorReflectionBase):
    id: uuid.UUID
    journal_id: uuid.UUID
    locked_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class JournalRead(BaseModel):
    id: uuid.UUID
    student: StudentBrief
    course_code: str # This should be populated from consultation
    status: str
    case_summary: str
    self_eval_good: str
    self_eval_improve: str
    concluding_comments: Optional[str] = None
    
    # 8521
    cl_type_id: Optional[int] = None
    cl_type_other_text: Optional[str] = None
    cl_main_indication_id: Optional[int] = None
    cl_indication_other_text: Optional[str] = None
    skills_other_text: Optional[str] = None

    # 8522
    pc_consult_type_id: Optional[int] = None
    pc_consult_type_other_text: Optional[str] = None
    
    word_count: Optional[int] = None
    submitted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    consultation: Optional[ConsultationRead] = None
    skills: List[JournalSkillRead] = []
    competencies_unsat: List[PcCompetencyRead] = []
    supervisor_reflection: Optional[JournalSupervisorReflectionRead] = None
    custom_qas: List[JournalCustomQARead] = []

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

