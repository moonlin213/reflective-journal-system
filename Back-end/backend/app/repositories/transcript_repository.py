import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.app.models import Transcript


class TranscriptRepository:
    """repository for Transcript db operations"""

    def __init__(self, db: Session):
        self.db = db

    def create(self, audio_blob_id: uuid.UUID, text: str, segments_json: dict, engine: str, lang: str, confidence: float ) -> Transcript:
        """create a new feedback"""
        db_transcript = Transcript(
            audio_blob_id=audio_blob_id,
            text=text,
            segments_json=segments_json,
            engine=engine,
            lang=lang,
            confidence=confidence
        )
        self.db.add(db_transcript)
        self.db.commit()
        self.db.refresh(db_transcript)
        return db_transcript
    
    def get_by_id(self, transcript_id: uuid.UUID) -> Optional[Transcript]:
        """get a journal by id"""
        return self.db.query(Transcript).filter(Transcript.id == transcript_id).first()