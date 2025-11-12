from typing import List, Optional
from datetime import date
import uuid
import io
import csv
from fastapi import APIRouter, Depends, HTTPException, status, Query
from starlette.responses import StreamingResponse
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


@router.get("/export/csv", response_class=StreamingResponse)
def export_journals_to_csv(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
    export_scope: str = Query("page", enum=["page", "all"], description="Export current page or all matching results"),
    template: str = Query("brief", enum=["brief", "full"], description="Export template: 'brief' for curated columns, 'full' for all data"),
    # All filtering and sorting parameters from list_journals are repeated here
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
    Export journals to a CSV file based on the provided filters.
    """
    repo = JournalRepository(db)

    # Apply the same role-based logic for user_id
    query_user_id = None
    if current_user.role == "student":
        query_user_id = current_user.id
    elif current_user.role in ["supervisor", "convenor"]:
        query_user_id = user_id
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to access this resource.")

    # Build the base query with all filters
    base_query = repo._build_journal_query(
        student_id=query_user_id,
        student_name=student_name,
        course_code=course_code,
        start_date=start_date,
        end_date=end_date,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    # Fetch data based on the export scope
    if export_scope == "page":
        skip = (page - 1) * page_size
        limit = page_size
        journals_data = base_query.offset(skip).limit(limit).all()
    else: # export_scope == "all"
        journals_data = base_query.all()

    # Generate CSV in memory based on the template
    output = io.StringIO()
    writer = csv.writer(output)

    def get_excerpt(text: Optional[str], length: int = 50) -> str:
        if not text:
            return ""
        return text[:length] + "..." if len(text) > length else text

    if template == "brief":
        writer.writerow([
            "journal_id", "student_id", "student_name", "course_code", "status",
            "consultation_date", "consultation_time", "clinic_id", "visit_type_id", "pc_consult_type_id",
            "competencies_unsat_codes", "competencies_unsat_labels",
            "word_count", "submitted_at", "created_at", "updated_at", "has_supervisor_feedback",
            "case_summary_excerpt", "self_improve_excerpt"
        ])
        for journal in journals_data:
            competency_codes = "; ".join([comp.code for comp in journal.competencies_unsat])
            competency_labels = "; ".join([comp.label for comp in journal.competencies_unsat])
            writer.writerow([
                journal.id,
                journal.student.id,
                journal.student.display_name,
                journal.course_code,
                journal.status,
                journal.consultation.consultation_date if journal.consultation else "",
                journal.consultation.consultation_time.strftime("%H:%M:%S") if journal.consultation and journal.consultation.consultation_time else "",
                journal.consultation.clinic_id if journal.consultation else "",
                journal.consultation.visit_type_id if journal.consultation else "",
                journal.pc_consult_type_id,
                competency_codes,
                competency_labels,
                journal.word_count,
                journal.submitted_at,
                journal.created_at,
                journal.updated_at,
                bool(journal.supervisor_reflection),
                get_excerpt(journal.case_summary),
                get_excerpt(journal.self_eval_improve),
            ])
    else:  # template == "full"
        # Define a more comprehensive header for the full export
        writer.writerow([
            "ID", "Student Name", "Course Code", "Status", "Created At", "Updated At", "Submitted At",
            "Case Summary", "Self-Eval Good", "Self-Eval Improve", "Concluding Comments",
            "Word Count", "Has Supervisor Feedback", "Competencies Unsat Labels"
        ])
        for journal in journals_data:
            competency_labels = "; ".join([comp.label for comp in journal.competencies_unsat])
            writer.writerow([
                journal.id,
                journal.student.display_name,
                journal.course_code,
                journal.status,
                journal.created_at,
                journal.updated_at,
                journal.submitted_at,
                journal.case_summary,
                journal.self_eval_good,
                journal.self_eval_improve,
                journal.concluding_comments,
                journal.word_count,
                bool(journal.supervisor_reflection),
                competency_labels,
            ])

    # Create the response
    response = StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv"
    )
    response.headers["Content-Disposition"] = "attachment; filename=journals.csv"
    return response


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

@router.post("/{journal_id}/summary", response_model=schemas.JournalRead)
def summary_journal(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """submit a journal and create a version snapshot"""
    repo = JournalRepository(db)
    journal = repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    if journal.status != "submitted":
        raise HTTPException(status_code=409, detail="Journal not submitted")
        
    # Call summary function
    # generate_summary(journal)
    return {"summary": "summary text"}

@router.post("/{journal_id}/generate_question", response_model=schemas.JournalRead)
def generate_question(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """submit a journal and create a version snapshot"""
    repo = JournalRepository(db)
    journal = repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    if journal.status != "submitted":
        raise HTTPException(status_code=409, detail="Journal not submitted")
        
    # Call question function
    # generate_question(journal)
    return {"1": "First question","2":"Second question" }

