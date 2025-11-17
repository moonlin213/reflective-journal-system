import uuid
from typing import List
from sqlalchemy.orm import Session
from backend.app.models import FollowUp
from backend.app.schemas import FollowUpCreate


class FollowUpRepository:
    """repository for followup db operations"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, followup_in: FollowUpCreate, journal_id: uuid.UUID, student_id: uuid.UUID) -> FollowUp:
        """create a new followup"""
        db_followup = FollowUp(
            **followup_in.model_dump(),
            journal_id=journal_id,
            created_by=student_id
        )
        self.db.add(db_followup)
        self.db.commit()
        self.db.refresh(db_followup)
        return db_followup

    def list_by_journal(self, journal_id: uuid.UUID) -> List[FollowUp]:
        """list followups for a specific journal"""
        return self.db.query(FollowUp).filter(FollowUp.journal_id == journal_id).all()

