import uuid
from datetime import date, time, datetime
from pydantic import BaseModel, Field


class ConsultationBase(BaseModel):
    course_code: str = Field(..., examples=["OPTM8521"])
    clinic_id: int
    visit_type_id: int
    consultation_date: date
    consultation_time: time
    patient_initials: str
    patient_local_id: str | None = None
    patient_age_years: int = Field(..., ge=0, le=120)


class ConsultationCreate(ConsultationBase):
    pass


class ConsultationUpdate(ConsultationBase):
    pass


class ConsultationRead(ConsultationBase):
    id: uuid.UUID
    created_by: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }

