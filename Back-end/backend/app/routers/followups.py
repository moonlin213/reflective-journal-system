from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app import models, schemas
from backend.app.database import get_db
from backend.app.dependencies import get_current_user
from backend.app.repositories.followup_repository import FollowUpRepository
from backend.app.repositories.journal_repository import JournalRepository

router = APIRouter()


@router.get("/{journal_id}/followups", response_model=List[schemas.FollowUpRead])
def list_followups(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """list follow-ups for a journal"""
    # permission check
    journal_repo = JournalRepository(db)
    journal = journal_repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")

    repo = FollowUpRepository(db)
    return repo.list_by_journal(journal_id=journal_id)


@router.post("/{journal_id}/followups", response_model=schemas.FollowUpRead, status_code=status.HTTP_201_CREATED)
def create_followup(
    journal_id: uuid.UUID,
    followup_in: schemas.FollowUpCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """create a follow-up for a journal"""
    # permission check
    journal_repo = JournalRepository(db)
    journal = journal_repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    if journal.status != "submitted":
        raise HTTPException(status_code=409, detail="Can only add follow-ups to submitted journals")

    repo = FollowUpRepository(db)
    followup = repo.create(followup_in, journal_id=journal_id, student_id=current_user.id)
    return followup


