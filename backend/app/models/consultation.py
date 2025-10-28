from datetime import date, time
import uuid
from sqlalchemy import Column, ForeignKey, String, Integer, Date, Time
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base


class Consultation(Base):
    __tablename__ = 'consultations'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    course_code = Column(String, ForeignKey('dict_course.code'), nullable=False)
    clinic_id = Column(Integer, ForeignKey('dict_clinic.id'), nullable=False)
    visit_type_id = Column(Integer, ForeignKey('dict_visit_type.id'), nullable=False)
    clinic_other_text = Column(String, nullable=True)
    visit_other_text = Column(String, nullable=True)
    consultation_date = Column(Date, nullable=False)
    consultation_time = Column(Time, nullable=False)
    patient_initials = Column(String, nullable=False)
    patient_local_id = Column(String, nullable=True)
    patient_age_years = Column(Integer, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
