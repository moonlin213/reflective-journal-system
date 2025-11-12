import uuid
from typing import List, Optional
from datetime import date, timedelta
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import asc, desc
from backend.app import models, schemas
from .consultation_repository import ConsultationRepository


class JournalRepository:
    """repository for journal db operations"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, journal_id: uuid.UUID,_preloads: List[str] = []) -> Optional[models.Journal]:
        """get a journal by id with optional relationship preloads"""
        query = self.db.query(models.Journal).options(
            joinedload(models.Journal.consultation),
            joinedload(models.Journal.skills),
            joinedload(models.Journal.competencies_unsat),
            joinedload(models.Journal.custom_qas)
        )
        for preload in _preloads:
            query = query.options(joinedload(preload))
        return query.filter(models.Journal.id == journal_id).first()

    def create(self, journal_in: schemas.JournalCreate, student_id: uuid.UUID) -> models.Journal:
        """create a new journal"""
        
        # 1. Handle Consultation
        consultation_id = journal_in.consultation_id
        if not consultation_id and journal_in.consultation:
            consult_repo = ConsultationRepository(self.db)
            new_consult = consult_repo.create(journal_in.consultation, user_id=student_id)
            consultation_id = new_consult.id
        
        # 2. Prepare main journal data
        journal_data = {
            "student_id": student_id,
            "course_code": journal_in.course_code,
            "consultation_id": consultation_id,
            "case_summary": journal_in.case.summary,
            "concluding_comments": journal_in.case.concluding_comments,
            "self_eval_good": journal_in.self_eval.good,
            "self_eval_improve": journal_in.self_eval.improve,
            **journal_in.extras.model_dump()
        }
        
        # Remove empty skills list if it exists
        journal_data.pop('skills_top5_ids', None)
        journal_data.pop('pc_competency_unsat_ids', None)

        db_journal = models.Journal(**journal_data)
        self.db.add(db_journal)
        self.db.flush()

        # 3. Handle M:N relationships
        # 8521 Skills
        if journal_in.extras.skills_top5_ids:
            for i, skill_id in enumerate(journal_in.extras.skills_top5_ids):
                db_skill = models.JournalSkill(journal_id=db_journal.id, skill_id=skill_id, position=i + 1)
                self.db.add(db_skill)
        
        # 8522 Competencies
        if journal_in.extras.pc_competency_unsat_ids:
            # Assumes pc_competency_unsat_ids is a list of competency IDs.
            # The relationship is handled by SQLAlchemy via the secondary table.
            competencies = self.db.query(models.DictPcCompetency).filter(models.DictPcCompetency.id.in_(journal_in.extras.pc_competency_unsat_ids)).all()
            db_journal.competencies_unsat.extend(competencies)

        # 4. Handle 1:N Custom QAs
        if journal_in.custom_qas:
            for qa_in in journal_in.custom_qas:
                db_qa = models.JournalCustomQA(
                    journal_id=db_journal.id,
                    **qa_in.model_dump()
                )
                self.db.add(db_qa)

        self.db.commit()
        self.db.refresh(db_journal)
        return db_journal

    def _build_journal_query(
        self, 
        student_id: Optional[uuid.UUID] = None, 
        student_name: Optional[str] = None,
        course_code: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ):
        """Builds the base query for listing journals with all filters and sorting."""
        query = self.db.query(models.Journal).options(
            joinedload(models.Journal.student),
            joinedload(models.Journal.consultation),
            joinedload(models.Journal.skills),
            joinedload(models.Journal.competencies_unsat),
            joinedload(models.Journal.custom_qas)
        )
        if student_id:
            query = query.filter(models.Journal.student_id == student_id)
        
        if course_code:
            query = query.filter(models.Journal.course_code == course_code)

        if student_name:
            query = query.join(models.User).filter(models.User.display_name.ilike(f"%{student_name}%"))

        if start_date:
            query = query.filter(models.Journal.created_at >= start_date)
        
        if end_date:
            # To include the entire end_date, we can check for less than the next day
            query = query.filter(models.Journal.created_at < end_date + timedelta(days=1))

        # Sorting logic
        if hasattr(models.Journal, sort_by):
            sort_column = getattr(models.Journal, sort_by)
            if sort_order == "asc":
                query = query.order_by(asc(sort_column))
            else:
                query = query.order_by(desc(sort_column))
        
        return query

    def list_journals(
        self, 
        student_id: Optional[uuid.UUID] = None, 
        skip: int = 0, 
        limit: int = 100,
        student_name: Optional[str] = None,
        course_code: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> List[models.Journal]:
        """
        List journals with pagination.
        Filters and sorting are handled by the base query builder.
        """
        query = self._build_journal_query(
            student_id=student_id,
            student_name=student_name,
            course_code=course_code,
            start_date=start_date,
            end_date=end_date,
            sort_by=sort_by,
            sort_order=sort_order
        )
        return query.offset(skip).limit(limit).all()

    def update(self, journal: models.Journal, journal_in: schemas.JournalUpdate) -> models.Journal:
        """update a journal (drafts only)"""
        # This is a simplified update, can be expanded for PATCH later
        if journal_in.case:
            journal.case_summary = journal_in.case.summary
            journal.concluding_comments = journal_in.case.concluding_comments
        if journal_in.self_eval:
            journal.self_eval_good = journal_in.self_eval.good
            journal.self_eval_improve = journal_in.self_eval.improve
        if journal_in.extras:
            extras_data = journal_in.extras.model_dump(exclude_unset=True)
            for field, value in extras_data.items():
                setattr(journal, field, value)

        self.db.commit()
        self.db.refresh(journal)
        return journal

    def submit(self, journal: models.Journal) -> models.Journal:
        """submit a journal, create a version snapshot, and freeze it"""
        # This needs a more detailed snapshot based on the new model
        snapshot_data = schemas.JournalRead.from_orm(journal).model_dump(mode='json')
        
        version_no = self.db.query(models.JournalVersion).filter(models.JournalVersion.journal_id == journal.id).count() + 1

        version = models.JournalVersion(
            journal_id=journal.id,
            version_no=version_no,
            snapshot=snapshot_data,
            created_by=journal.student_id
        )
        self.db.add(version)
        self.db.flush()

        journal.status = "submitted"
        journal.submitted_at = version.created_at
        journal.submitted_version_id = version.id
        
        self.db.commit()
        self.db.refresh(journal)
        return journal

    def add_supervisor_reflection(self, journal: models.Journal, reflection_in: schemas.JournalSupervisorReflectionCreate) -> models.JournalSupervisorReflection:
        """add or update student's supervisor reflection"""
        if journal.supervisor_reflection:
            # Update existing
            update_data = reflection_in.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(journal.supervisor_reflection, field, value)
            reflection = journal.supervisor_reflection
        else:
            # Create new
            reflection = models.JournalSupervisorReflection(
                journal_id=journal.id,
                **reflection_in.model_dump()
            )
            self.db.add(reflection)
        
        self.db.commit()
        self.db.refresh(reflection)
        return reflection

