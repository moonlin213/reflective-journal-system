from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app import models, schemas
from backend.app.database import get_db
from backend.app.dependencies import get_current_user
from backend.app.repositories.journal_repository import JournalRepository

router = APIRouter()


@router.get("", response_model=List[schemas.JournalRead])
def list_journals(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
):
    """list journals for the current user"""
    repo = JournalRepository(db)
    # in a real app, this would be more complex with roles (supervisors, convenors)
    journals = repo.list_by_student(student_id=current_user.id, skip=skip, limit=limit)
    return journals


@router.post("", response_model=schemas.JournalRead, status_code=status.HTTP_201_CREATED)
def create_journal(
    journal_in: schemas.JournalCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """create a new journal draft"""
    repo = JournalRepository(db)
    journal = repo.create(journal_in=journal_in, student_id=current_user.id)
    return journal


@router.get("/{journal_id}", response_model=schemas.JournalRead)
def get_journal(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """get a journal by id"""
    repo = JournalRepository(db)
    journal = repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    return journal


@router.put("/{journal_id}", response_model=schemas.JournalRead)
def update_journal(
    journal_id: uuid.UUID,
    journal_in: schemas.JournalUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """update a journal draft"""
    repo = JournalRepository(db)
    journal = repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    if journal.status == "submitted":
        raise HTTPException(status_code=409, detail="Cannot update a submitted journal")
    
    journal = repo.update(journal=journal, journal_in=journal_in)
    return journal


@router.post("/{journal_id}/submit", response_model=schemas.JournalRead)
def submit_journal(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """submit a journal and create a version snapshot"""
    repo = JournalRepository(db)
    journal = repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    if journal.status == "submitted":
        raise HTTPException(status_code=409, detail="Journal already submitted")
        
    journal = repo.submit(journal)
    return journal


