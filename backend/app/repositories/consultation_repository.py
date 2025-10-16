import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.app.models import Consultation
from backend.app.schemas import ConsultationCreate, ConsultationUpdate


class ConsultationRepository:
    """repository for consultation db operations"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, consultation_id: uuid.UUID) -> Optional[Consultation]:
        """get consultation by id"""
        return self.db.query(Consultation).filter(Consultation.id == consultation_id).first()

    def create(self, consultation_in: ConsultationCreate, user_id: uuid.UUID) -> Consultation:
        """create a new consultation"""
        db_consultation = Consultation(
            **consultation_in.model_dump(),
            created_by=user_id
        )
        self.db.add(db_consultation)
        self.db.commit()
        self.db.refresh(db_consultation)
        return db_consultation
    
    def list(self, skip: int = 0, limit: int = 100) -> List[Consultation]:
        """list consultations"""
        return self.db.query(Consultation).offset(skip).limit(limit).all()

