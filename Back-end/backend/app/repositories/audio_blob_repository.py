import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.app.models import AudioBlob


class AudioBlobRepository:
    """repository for AudioBlob db operations"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, feedback_id: uuid.UUID, object_key: str, content_type: str, size_bytes: int) -> AudioBlob:
        """create a new feedback"""
        db_audio_blob = AudioBlob(
            feedback_id=feedback_id,
            object_key=object_key,
            content_type=content_type,
            size_bytes=size_bytes,
            status='uploaded'
        )
        self.db.add(db_audio_blob)
        self.db.commit()
        self.db.refresh(db_audio_blob)
        return db_audio_blob

    def list_by_feedback(self, feedback_id: uuid.UUID) -> List[AudioBlob]:
        """list feedback for a specific journal"""
        return self.db.query(AudioBlob).filter(AudioBlob.feedback_id == feedback_id).all()
    
    def get_by_id(self, audio_blob_id: uuid.UUID) -> Optional[AudioBlob]:
        """get a journal by id"""
        return self.db.query(AudioBlob).filter(AudioBlob.id == audio_blob_id).first()