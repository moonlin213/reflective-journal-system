import uuid
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, conlist
from datetime import datetime, date, time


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
    
    # 8522
    pc_consult_type_id: Optional[int] = None
    pc_consult_type_other_text: Optional[str] = None
    
    pc_competency_unsat_ids: Optional[List[int]] = []
    cl_competency_unsat_ids: Optional[List[int]] = []
    pc_special_techniques_ids: Optional[List[int]] = []
    pc_patient_conditions_ids: Optional[List[int]] = []
    cl_lens_types_ids: Optional[List[int]] = []


class JournalCustomQARead(BaseModel):
    id: uuid.UUID
    section_code: str
    question: str
    answer: str
    order: int

    class Config:
        from_attributes = True


class JournalCustomQACreate(BaseModel):
#    section_code: str
    question: str
    answer: str
    order: int


class JournalCreate(BaseModel):
    course_code: Literal["OPTM8512/22", "OPTM8521"]

    clinic_id: Optional[int] = None
    visit_type_id: Optional[int] = None
    clinic_other_text: Optional[str] = None
    visit_other_text: Optional[str] = None
    consultation_date: Optional[date] = None
    consultation_time: Optional[time] = None
    patient_initials: Optional[str] = None
    patient_local_id: Optional[str] = None
    patient_age_years: Optional[int] = None

    case: JournalCaseCreate
    self_eval: JournalSelfEvalCreate
    extras: JournalExtrasCreate
    custom_qas: List[JournalCustomQACreate] = []


class JournalUpdate(BaseModel):
    clinic_id: Optional[int] = None
    visit_type_id: Optional[int] = None
    clinic_other_text: Optional[str] = None
    visit_other_text: Optional[str] = None
    consultation_date: Optional[date] = None
    consultation_time: Optional[time] = None
    patient_initials: Optional[str] = None
    patient_local_id: Optional[str] = None
    patient_age_years: Optional[int] = None
    
    case: Optional[JournalCaseCreate] = None
    self_eval: Optional[JournalSelfEvalCreate] = None
    extras: Optional[JournalExtrasCreate] = None
    custom_qas: Optional[List[JournalCustomQACreate]] = None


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
    course_code: str
    status: str

    clinic_id: Optional[int] = None
    visit_type_id: Optional[int] = None
    clinic_other_text: Optional[str] = None
    visit_other_text: Optional[str] = None
    consultation_date: Optional[date] = None
    consultation_time: Optional[time] = None
    patient_initials: Optional[str] = None
    patient_local_id: Optional[str] = None
    patient_age_years: Optional[int] = None

    case_summary: str
    self_eval_good: str
    self_eval_improve: str
    concluding_comments: Optional[str] = None
    
    cl_type_id: Optional[int] = None
    cl_type_other_text: Optional[str] = None
    pc_consult_type_id: Optional[int] = None
    pc_consult_type_other_text: Optional[str] = None
    
    word_count: Optional[int] = None
    submitted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    # ai-generated feedback fields
    ai_summary: Optional[str] = None
    ai_questions: Optional[List[str]] = None
    
    pc_competencies_unsat: List[PcCompetencyRead] = []
    cl_competencies_unsat: List[PcCompetencyRead] = [] 
    pc_special_techniques: List[PcCompetencyRead] = [] 
    pc_patient_conditions: List[PcCompetencyRead] = [] 
    cl_lens_types: List[PcCompetencyRead] = []         

    supervisor_reflection: Optional[JournalSupervisorReflectionRead] = None
    feedbacks: List["FeedbackRead"] = []  # forward reference to avoid circular import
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


# resolve forward references after all models are defined
def _rebuild_models():
    from .feedback import FeedbackRead
    JournalRead.model_rebuild()

_rebuild_models()

