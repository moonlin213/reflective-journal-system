from typing import List, Optional
from datetime import date
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Query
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
    page: int = Query(1, ge=1, description="Page number, starting from 1"),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize", description="Number of items per page"),
    user_id: Optional[uuid.UUID] = None,
    course_code: Optional[str] = Query(None, description="Filter by course code"),
    student_name: Optional[str] = Query(None, description="Filter by student name (case-insensitive, partial match)"),
    start_date: Optional[date] = Query(None, description="Filter by journals created on or after this date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Filter by journals created on or before this date (YYYY-MM-DD)"),
    sort_by: str = Query("created_at", description="Sort by field"),
    sort_order: str = Query("desc", description="Sort order ('asc' or 'desc')"),
):
    """
    list journals.
    - students can only list their own journals.
    - supervisors/convenors can list all journals or filter by a specific user_id.
    """
    repo = JournalRepository(db)
    
    query_user_id = None
    if current_user.role == "student":
        query_user_id = current_user.id
    elif current_user.role in ["supervisor", "convenor"]:
        query_user_id = user_id
    else:
        # Should not happen with proper role setup, but as a safeguard
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to access this resource.")

    skip = (page - 1) * page_size
    limit = page_size

    journals = repo.list_journals(
        student_id=query_user_id, 
        skip=skip, 
        limit=limit,
        student_name=student_name,
        course_code=course_code,
        start_date=start_date,
        end_date=end_date,
        sort_by=sort_by,
        sort_order=sort_order
    )
    return journals


@router.post("", response_model=schemas.JournalRead, status_code=status.HTTP_201_CREATED)
def create_journal(
    journal_in: schemas.JournalCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """create a new journal draft"""
    # Basic validation, more complex logic in the repository
    if not journal_in.consultation_id and not journal_in.consultation:
        raise HTTPException(status_code=422, detail="Either consultation_id or consultation object must be provided.")
    
    repo = JournalRepository(db)
    journal = repo.create(journal_in=journal_in, student_id=current_user.id)
    return journal


@router.get("/{journal_id}", response_model=schemas.JournalRead)
def get_journal(
    journal_id: uuid.UUID,
    include: List[str] = Query(None, alias="include"),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """get a journal by id, with optional related data"""
    repo = JournalRepository(db)
    
    preloads = []
    if include:
        if "feedbacks" in include:
            # This assumes a 'feedbacks' relationship exists on the Journal model
            preloads.append("feedbacks") 
        if "studentSupervisorFeedback" in include:
            preloads.append("supervisor_reflection")
        if "customQAs" in include:
            preloads.append("custom_qas")
            
    journal = repo.get_by_id(journal_id, _preloads=preloads)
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


@router.put("/{journal_id}/student-supervisor-feedback", response_model=schemas.JournalSupervisorReflectionRead)
def upsert_student_supervisor_feedback(
    journal_id: uuid.UUID,
    reflection_in: schemas.JournalSupervisorReflectionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """create or update the student's reflection on supervisor feedback"""
    repo = JournalRepository(db)
    journal = repo.get_by_id(journal_id, _preloads=["feedbacks"])
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    
    # Prerequisite check: must have at least one official feedback
    if not journal.feedbacks:
        raise HTTPException(status_code=409, detail="Cannot add reflection before a supervisor has provided feedback.")
        
    reflection = repo.add_supervisor_reflection(journal, reflection_in)
    return reflection


