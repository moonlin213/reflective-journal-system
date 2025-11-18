from typing import List, Optional
from datetime import date
import uuid
import io
import csv
from fastapi import APIRouter, Depends, HTTPException, status, Query
from starlette.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload
from docx import Document
from docx.shared import Pt

from backend.app import models, schemas
from backend.app.database import get_db
from backend.app.dependencies import get_current_user
from backend.app.repositories.journal_repository import JournalRepository
from backend.app.utils.ai_client import ai_client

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
            "pc_competencies_unsat_codes", "pc_competencies_unsat_labels",
            "cl_competencies_unsat_codes", "cl_competencies_unsat_labels",
            "word_count", "submitted_at", "created_at", "updated_at", "has_supervisor_feedback",
            "case_summary_excerpt", "self_improve_excerpt"
        ])
        for journal in journals_data:
            pc_competency_codes = "; ".join([comp.code for comp in journal.pc_competencies_unsat])
            pc_competency_labels = "; ".join([comp.label for comp in journal.pc_competencies_unsat])
            cl_competency_codes = "; ".join([comp.code for comp in journal.cl_competencies_unsat])
            cl_competency_labels = "; ".join([comp.label for comp in journal.cl_competencies_unsat])
            writer.writerow([
                journal.id,
                journal.student.id,
                journal.student.display_name,
                journal.course_code,
                journal.status,
                journal.consultation_date,
                journal.consultation_time.strftime("%H:%M:%S") if journal.consultation_time else "",
                journal.clinic_id,
                journal.visit_type_id,
                journal.pc_consult_type_id,
                pc_competency_codes,
                pc_competency_labels,
                cl_competency_codes,
                cl_competency_labels,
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
            "Word Count", "Has Supervisor Feedback", "PC Competencies Unsat", "CL Competencies Unsat"
        ])
        for journal in journals_data:
            pc_competency_labels = "; ".join([comp.label for comp in journal.pc_competencies_unsat])
            cl_competency_labels = "; ".join([comp.label for comp in journal.cl_competencies_unsat])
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
                pc_competency_labels,
                cl_competency_labels,
            ])

    # Create the response
    response = StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv"
    )
    response.headers["Content-Disposition"] = "attachment; filename=journals.csv"
    return response


@router.get("/{journal_id}/export/docx", response_class=StreamingResponse)
def export_journal_to_docx(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Export a single journal to a .docx file.
    """
    repo = JournalRepository(db)
    
    # Fetch journal with all necessary related data using class-bound attributes
    journal = repo.get_by_id(
        journal_id, 
        joinedload(models.Journal.student),
        joinedload(models.Journal.pc_competencies_unsat),
        joinedload(models.Journal.cl_competencies_unsat),
        joinedload(models.Journal.pc_special_techniques),
        joinedload(models.Journal.pc_patient_conditions),
        joinedload(models.Journal.cl_lens_types),
        joinedload(models.Journal.supervisor_reflection),
        joinedload(models.Journal.custom_qas)
    )

    # Authorization check
    if not journal:
        raise HTTPException(status_code=status.HTTP_404, detail="Journal not found")
    if current_user.role == "student" and journal.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access this journal")

    # --- Document Generation ---
    doc = Document()
    doc.add_heading(f"Reflection Journal: {journal.student.display_name}", level=0)
    
    # Consultation Details
    doc.add_heading("Consultation Details", level=1)
    # This section is updated to use flattened fields from the journal model
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Table Grid'
    table.cell(0, 0).text = "Course"
    table.cell(0, 1).text = journal.course_code
    
    row_data = [
        ("Date", str(journal.consultation_date) if journal.consultation_date else ""),
        ("Time", journal.consultation_time.strftime("%H:%M") if journal.consultation_time else ""),
        ("Patient Initials", journal.patient_initials or ""),
        ("Patient Age", str(journal.patient_age_years) if journal.patient_age_years is not None else ""),
    ]
    for key, value in row_data:
        row_cells = table.add_row().cells
        row_cells[0].text = key
        row_cells[1].text = value
    
    # Case Summary
    doc.add_heading("Case Summary", level=1)
    doc.add_paragraph(journal.case_summary or "")

    # Self Evaluation
    doc.add_heading("Self Evaluation", level=1)
    doc.add_heading("What went well?", level=2)
    doc.add_paragraph(journal.self_eval_good or "")
    doc.add_heading("What could be improved?", level=2)
    doc.add_paragraph(journal.self_eval_improve or "")

    # Skills and Competencies
    if journal.pc_competencies_unsat or journal.cl_competencies_unsat:
        doc.add_heading("Skills & Competencies", level=1)
        if journal.pc_competencies_unsat:
            doc.add_paragraph("PC Unsatisfactory Competencies:")
            for competency in journal.pc_competencies_unsat:
                doc.add_paragraph(competency.label, style='List Bullet')
        if journal.cl_competencies_unsat:
            doc.add_paragraph("CL Unsatisfactory Competencies:")
            for competency in journal.cl_competencies_unsat:
                doc.add_paragraph(competency.label, style='List Bullet')

    # Concluding Comments
    if journal.concluding_comments:
        doc.add_heading("Concluding Comments", level=1)
        doc.add_paragraph(journal.concluding_comments)

    file_stream = io.BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)

    headers = {
        'Content-Disposition': f'attachment; filename="journal_{journal.student.display_name}_{journal.created_at.date()}.docx"'
    }
    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers=headers
    )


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
    include: List[str] = Query(None, alias="include"),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """get a journal by id, with optional related data"""
    repo = JournalRepository(db)
    
    options = []
    if include:
        if "feedbacks" in include:
            options.append(joinedload(models.Journal.feedbacks)) 
        if "studentSupervisorFeedback" in include:
            options.append(joinedload(models.Journal.supervisor_reflection))
        if "customQAs" in include:
            options.append(joinedload(models.Journal.custom_qas))
            
    journal = repo.get_by_id(journal_id, *options)
    # Students can only fetch their own journals
    if not journal or (current_user.role == "student" and journal.student_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Journal not found")
    # Supervisors and convenors can view any journal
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
    # The 'feedbacks' relationship might need to be re-evaluated.
    # For now, let's assume it still exists for the logic to pass.
    # If it was removed, this will need another fix.
    journal = repo.get_by_id(journal_id, joinedload(models.Journal.feedbacks))
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    
    # Prerequisite check: must have at least one official feedback
    if not journal.feedbacks:
        raise HTTPException(status_code=409, detail="Cannot add reflection before a supervisor has provided feedback.")
        
    reflection = repo.add_supervisor_reflection(journal, reflection_in)
    return reflection

@router.post("/{journal_id}/summary", response_model=schemas.JournalRead)
async def summary_journal(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    generate AI summary for a journal entry
    """
    repo = JournalRepository(db)
    journal = repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    # if journal.status != "submitted":
    #     raise HTTPException(status_code=409, detail="Journal not submitted")
    
    # call AI service to generate summary
    summary = await ai_client.generate_summary(journal, max_words=160)
    
    if summary:
        # save summary to database
        journal.ai_summary = summary
        db.commit()
        db.refresh(journal)
    else:
        raise HTTPException(status_code=500, detail="Failed to generate AI summary")
    
    return journal

@router.post("/{journal_id}/generate_question", response_model=schemas.JournalRead)
async def generate_question(
    journal_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    generate AI reflective questions for a journal entry
    """
    repo = JournalRepository(db)
    journal = repo.get_by_id(journal_id)
    if not journal or journal.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Journal not found")
    # if journal.status != "submitted":
    #     raise HTTPException(status_code=409, detail="Journal not submitted")
    
    # call AI service to generate questions
    questions = await ai_client.generate_questions(journal)
    
    if questions:
        # save questions to database
        journal.ai_questions = questions
        db.commit()
        db.refresh(journal)
    else:
        raise HTTPException(status_code=500, detail="Failed to generate AI questions")
    
    return journal

