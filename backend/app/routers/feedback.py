from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app import models, schemas
from backend.app.database import get_db
from backend.app.dependencies import get_current_user
from backend.app.repositories.feedback_repository import FeedbackRepository
from backend.app.repositories.journal_repository import JournalRepository

router = APIRouter()


@router.get("/journals/{journal_id}/feedback", response_model=List[schemas.FeedbackRead])
def list_feedback(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """list feedback for a journal"""
    # permission check: user should have access to the journal
    journal_repo = JournalRepository(db)
    journal = journal_repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id: # simplified for now
        raise HTTPException(status_code=404, detail="Journal not found")

    repo = FeedbackRepository(db)
    return repo.list_by_journal(journal_id)


@router.post("/journals/{journal_id}/feedback", response_model=schemas.FeedbackRead, status_code=status.HTTP_201_CREATED)
def create_feedback(
    journal_id: uuid.UUID,
    feedback_in: schemas.FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """create feedback for a journal (supervisors only)"""
    if current_user.role != "supervisor":
        raise HTTPException(status_code=403, detail="Only supervisors can create feedback")
    
    repo = FeedbackRepository(db)
    feedback = repo.create(feedback_in, journal_id=journal_id, supervisor_id=current_user.id)
    return feedback


@router.post("/feedback/{feedback_id}/audio")
def request_audio_upload(feedback_id: str):
    """request presigned url for audio upload (placeholder)"""
    # logic to generate presigned URL for MinIO/S3
    raise HTTPException(status_code=501, detail="Not implemented")


@router.post("/feedback/{feedback_id}/transcribe")
def start_transcribe(feedback_id: str):
    """start audio transcription (placeholder)"""
    # logic to trigger background task for transcription
    raise HTTPException(status_code=501, detail="Not implemented")


