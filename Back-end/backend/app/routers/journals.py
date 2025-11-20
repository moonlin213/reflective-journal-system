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
    export a single journal to a .docx file with all available data.
    includes patient info, consultation details, self-evaluation, competencies,
    ai feedback, supervisor feedback, audio transcripts, and custom Q&A.
    """
    repo = JournalRepository(db)
    
    # fetch journal with all necessary related data
    journal = repo.get_by_id(
        journal_id, 
        joinedload(models.Journal.student),
        joinedload(models.Journal.pc_competencies_unsat),
        joinedload(models.Journal.cl_competencies_unsat),
        joinedload(models.Journal.pc_special_techniques),
        joinedload(models.Journal.pc_patient_conditions),
        joinedload(models.Journal.cl_lens_types),
        joinedload(models.Journal.supervisor_reflection),
        joinedload(models.Journal.feedbacks).joinedload(models.Feedback.audio_blob).joinedload(models.AudioBlob.transcript),
        joinedload(models.Journal.custom_qas)
    )

    # authorization check
    if not journal:
        raise HTTPException(status_code=status.HTTP_404, detail="Journal not found")
    if current_user.role == "student" and journal.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access this journal")

    # helper function to get dictionary label
    def get_dict_label(dict_model, dict_id):
        if dict_id is None:
            return ""
        item = db.query(dict_model).filter(dict_model.id == dict_id).first()
        return item.label if item else ""

    # --- document generation ---
    doc = Document()
    doc.add_heading(f"Reflective Journal - {journal.student.display_name}", level=0)
    
    # metadata section
    doc.add_heading("Journal Information", level=1)
    meta_table = doc.add_table(rows=1, cols=2)
    meta_table.style = 'Table Grid'
    meta_data = [
        ("Course Code", journal.course_code),
        ("Status", journal.status),
        ("Submission Time", journal.submitted_at.strftime("%Y-%m-%d %H:%M:%S") if journal.submitted_at else "Not submitted"),
        ("Last Modified Time", journal.updated_at.strftime("%Y-%m-%d %H:%M:%S") if journal.updated_at else ""),
        ("Word Count", str(journal.word_count) if journal.word_count else ""),
    ]
    for i, (key, value) in enumerate(meta_data):
        if i == 0:
            meta_table.cell(0, 0).text = key
            meta_table.cell(0, 1).text = value
        else:
            row_cells = meta_table.add_row().cells
            row_cells[0].text = key
            row_cells[1].text = value
    
    # patient information
    doc.add_heading("Patient Information", level=1)
    patient_table = doc.add_table(rows=1, cols=2)
    patient_table.style = 'Table Grid'
    patient_data = [
        ("Patient ID", journal.patient_local_id or ""),
        ("Patient Initials", journal.patient_initials or ""),
        ("Patient Age", str(journal.patient_age_years) if journal.patient_age_years is not None else ""),
    ]
    for i, (key, value) in enumerate(patient_data):
        if i == 0:
            patient_table.cell(0, 0).text = key
            patient_table.cell(0, 1).text = value
        else:
            row_cells = patient_table.add_row().cells
            row_cells[0].text = key
            row_cells[1].text = value
    
    # consultation information
    doc.add_heading("Consultation Information", level=1)
    consult_table = doc.add_table(rows=1, cols=2)
    consult_table.style = 'Table Grid'
    
    # get dictionary labels
    clinic_label = get_dict_label(models.DictClinic, journal.clinic_id)
    if journal.clinic_other_text:
        clinic_label += f" ({journal.clinic_other_text})"
    
    visit_type_label = get_dict_label(models.DictVisitType, journal.visit_type_id)
    if journal.visit_other_text:
        visit_type_label += f" ({journal.visit_other_text})"
    
    consult_data = [
        ("Consultation Date", str(journal.consultation_date) if journal.consultation_date else ""),
        ("Consultation Time", journal.consultation_time.strftime("%H:%M:%S") if journal.consultation_time else ""),
        ("Clinic", clinic_label),
        ("Visit Type", visit_type_label),
        ("Consultation Type", get_dict_label(models.DictPcConsultType, journal.pc_consult_type_id) + 
         (f" ({journal.pc_consult_type_other_text})" if journal.pc_consult_type_other_text else "")),
    ]
    for i, (key, value) in enumerate(consult_data):
        if i == 0:
            consult_table.cell(0, 0).text = key
            consult_table.cell(0, 1).text = value
        else:
            row_cells = consult_table.add_row().cells
            row_cells[0].text = key
            row_cells[1].text = value
    
    # student self-reflection
    doc.add_heading("Student Self-Reflection", level=1)
    
    doc.add_heading("Case Summary", level=2)
    doc.add_paragraph(journal.case_summary or "")

    doc.add_heading("What I did well", level=2)
    doc.add_paragraph(journal.self_eval_good or "")
    
    doc.add_heading("What I could improve on", level=2)
    doc.add_paragraph(journal.self_eval_improve or "")
    
    if journal.concluding_comments:
        doc.add_heading("Concluding Comments", level=2)
        doc.add_paragraph(journal.concluding_comments)

    # student self-assessment
    doc.add_heading("Student Self-Assessment", level=1)
    
    # unsatisfactory competencies
    if journal.pc_competencies_unsat:
        doc.add_paragraph("Unsatisfactory competencies:", style='List Bullet')
        for competency in journal.pc_competencies_unsat:
            doc.add_paragraph(f"• {competency.label}")
    
    # special techniques performed
    if journal.pc_special_techniques:
        doc.add_paragraph("Special techniques performed:", style='List Bullet')
        for technique in journal.pc_special_techniques:
            doc.add_paragraph(f"• {technique.label}")
    
    # patient conditions observed
    if journal.pc_patient_conditions:
        doc.add_paragraph("Patient conditions observed:", style='List Bullet')
        for condition in journal.pc_patient_conditions:
            doc.add_paragraph(f"• {condition.label}")
    
    # CL specific fields
    cl_type_label = get_dict_label(models.DictClType, journal.cl_type_id)
    if journal.cl_type_other_text:
        cl_type_label += f" ({journal.cl_type_other_text})"
    if cl_type_label:
        doc.add_paragraph(f"Contact Lens Type: {cl_type_label}")
    
    if journal.cl_lens_types:
        doc.add_paragraph("Contact Lens Types Used:")
        for lens_type in journal.cl_lens_types:
            doc.add_paragraph(f"• {lens_type.label}", style='List Bullet')
    
    if journal.cl_competencies_unsat:
        doc.add_paragraph("CL Unsatisfactory Competencies:")
        for competency in journal.cl_competencies_unsat:
            doc.add_paragraph(f"• {competency.label}", style='List Bullet')
    
    # ai prompts
    if journal.ai_summary or journal.ai_questions:
        doc.add_heading("AI Prompts", level=1)
        
        if journal.ai_summary:
            doc.add_heading("AI Summary", level=2)
            doc.add_paragraph(journal.ai_summary)
        
        if journal.ai_questions:
            doc.add_heading("AI-Generated Questions", level=2)
            for i, question in enumerate(journal.ai_questions, 1):
                doc.add_paragraph(f"{i}. {question}")
    
    # supervisor feedback (new feedbacks system)
    if journal.feedbacks:
        doc.add_heading("Supervisor Feedback", level=1)
        for i, feedback in enumerate(journal.feedbacks, 1):
            doc.add_heading(f"Feedback #{i}", level=2)
            doc.add_paragraph(f"Rating: {feedback.rating}/5" if feedback.rating else "No rating")
            
            if feedback.text:
                doc.add_paragraph(f"Written Feedback:")
                doc.add_paragraph(feedback.text)
            
            # audio transcript
            if feedback.audio_blob and feedback.audio_blob.transcript:
                transcript = feedback.audio_blob.transcript
                doc.add_paragraph(f"Audio Transcription ({transcript.lang or 'unknown language'}):")
                doc.add_paragraph(transcript.text or "No transcription available")
                if transcript.confidence:
                    doc.add_paragraph(f"Confidence: {transcript.confidence:.2%}", style='Caption')
    
    # supervisor reflection (formal assessment)
    if journal.supervisor_reflection:
        doc.add_heading("Supervisor Formal Assessment", level=1)
        reflection = journal.supervisor_reflection
        
        if reflection.rating_1_to_5:
            doc.add_paragraph(f"Overall Rating: {reflection.rating_1_to_5}/5")
        
        if reflection.considered_for_assessment is not None:
            doc.add_paragraph(f"Considered for Assessment: {'Yes' if reflection.considered_for_assessment else 'No'}")
        
        if reflection.sup_did_well:
            doc.add_heading("What the student did well", level=2)
            doc.add_paragraph(reflection.sup_did_well)
        
        if reflection.sup_improve_tips:
            doc.add_heading("Areas for improvement", level=2)
            doc.add_paragraph(reflection.sup_improve_tips)
        
        if reflection.overall_learn_apply:
            doc.add_heading("Overall learning and application", level=2)
            doc.add_paragraph(reflection.overall_learn_apply)
        
        if reflection.pc_feedback_received:
            doc.add_heading("PC Feedback received", level=2)
            doc.add_paragraph(reflection.pc_feedback_received)
        
        if reflection.pc_steps_for_improvement:
            doc.add_heading("PC Steps for improvement", level=2)
            doc.add_paragraph(reflection.pc_steps_for_improvement)
        
        if reflection.locked_at:
            doc.add_paragraph(f"Assessment locked at: {reflection.locked_at.strftime('%Y-%m-%d %H:%M:%S')}", style='Caption')
    
    # custom Q&A
    if journal.custom_qas:
        doc.add_heading("Custom Questions & Answers", level=1)
        for qa in journal.custom_qas:
            doc.add_heading(f"Q: {qa.question}", level=2)
            doc.add_paragraph(f"A: {qa.answer}")

    # save document to stream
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
    if not journal or (current_user.role != "supervisor" and journal.student_id != current_user.id):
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

