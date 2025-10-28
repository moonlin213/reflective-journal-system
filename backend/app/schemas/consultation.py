import uuid
from datetime import date, time
from pydantic import BaseModel


class ConsultationBase(BaseModel):
    course_code: str
    clinic_id: int
    visit_type_id: int
    clinic_other_text: str | None = None
    visit_other_text: str | None = None
    consultation_date: date
    consultation_time: time
    patient_initials: str
    patient_local_id: str | None = None
    patient_age_years: int


class ConsultationCreate(ConsultationBase):
    pass


class ConsultationUpdate(ConsultationBase):
    pass


class ConsultationRead(ConsultationBase):
    id: uuid.UUID
    created_by: uuid.UUID

    class Config:
        from_attributes = True

