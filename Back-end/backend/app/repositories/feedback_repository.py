import uuid
from typing import List,Optional
from sqlalchemy.orm import Session
from backend.app.models import Feedback
from backend.app.schemas import FeedbackCreate


class FeedbackRepository:
    """repository for feedback db operations"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, feedback_in: FeedbackCreate, journal_id: uuid.UUID, supervisor_id: uuid.UUID) -> Feedback:
        """create a new feedback"""
        db_feedback = Feedback(
            **feedback_in.model_dump(),
            journal_id=journal_id,
            supervisor_id=supervisor_id
        )
        self.db.add(db_feedback)
        self.db.commit()
        self.db.refresh(db_feedback)
        return db_feedback

    def list_by_journal(self, journal_id: uuid.UUID) -> List[Feedback]:
        """list feedback for a specific journal"""
        return self.db.query(Feedback).filter(Feedback.journal_id == journal_id).all()
    
    def get_by_id(self, feedback_id: uuid.UUID) -> Optional[Feedback]:
        """list feedback for a specific journal"""
        return self.db.query(Feedback).filter(Feedback.id == feedback_id).first()

