import uuid
from typing import List, Optional
from datetime import date, timedelta
from sqlalchemy.orm import Session, joinedload, Load
from sqlalchemy import asc, desc
from backend.app import models, schemas
from backend.app.models.journal import (
    journal_pc_competency_unsat,
    journal_cl_competency_unsat,
    journal_pc_special_tech,
    journal_pc_patient_condition,
    journal_cl_lens_type,
)


class JournalRepository:
    """repository for journal db operations"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, journal_id: uuid.UUID, *options) -> Optional[models.Journal]:
        """get a journal by id with optional loader options"""
        query = self.db.query(models.Journal)
        if options:
            query = query.options(*options)
        return query.filter(models.Journal.id == journal_id).first()

    def create(self, journal_in: schemas.JournalCreate, student_id: uuid.UUID) -> models.Journal:
        """create a new journal"""
        
        # 1. Prepare main journal data
        journal_data = journal_in.model_dump(exclude={"case", "self_eval", "extras", "custom_qas"})
        journal_data.update({
            "student_id": student_id,
            "case_summary": journal_in.case.summary,
            "concluding_comments": journal_in.case.concluding_comments,
            "self_eval_good": journal_in.self_eval.good,
            "self_eval_improve": journal_in.self_eval.improve,
            **journal_in.extras.model_dump(exclude={
                "pc_competency_unsat_ids", 
                "cl_competency_unsat_ids", 
                "pc_special_techniques_ids",
                "pc_patient_conditions_ids",
                "cl_lens_types_ids"
            })
        })

        db_journal = models.Journal(**journal_data)
        self.db.add(db_journal)
        self.db.flush()

        # 2. Handle M:N relationships
        extras = journal_in.extras
        if extras.pc_competency_unsat_ids:
            items = self.db.query(models.DictPcCompetency).filter(models.DictPcCompetency.id.in_(extras.pc_competency_unsat_ids)).all()
            db_journal.pc_competencies_unsat.extend(items)
        
        if extras.cl_competency_unsat_ids:
            items = self.db.query(models.DictClCompetency).filter(models.DictClCompetency.id.in_(extras.cl_competency_unsat_ids)).all()
            db_journal.cl_competencies_unsat.extend(items)

        if extras.pc_special_techniques_ids:
            items = self.db.query(models.DictPcSpecialTech).filter(models.DictPcSpecialTech.id.in_(extras.pc_special_techniques_ids)).all()
            db_journal.pc_special_techniques.extend(items)

        if extras.pc_patient_conditions_ids:
            items = self.db.query(models.DictPcPatientCondition).filter(models.DictPcPatientCondition.id.in_(extras.pc_patient_conditions_ids)).all()
            db_journal.pc_patient_conditions.extend(items)
            
        if extras.cl_lens_types_ids:
            items = self.db.query(models.DictClLensType).filter(models.DictClLensType.id.in_(extras.cl_lens_types_ids)).all()
            db_journal.cl_lens_types.extend(items)

        # 3. Handle 1:N Custom QAs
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
            joinedload(models.Journal.pc_competencies_unsat),
            joinedload(models.Journal.cl_competencies_unsat),
            joinedload(models.Journal.pc_special_techniques),
            joinedload(models.Journal.pc_patient_conditions),
            joinedload(models.Journal.cl_lens_types),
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
        # update case fields
        if journal_in.case:
            journal.case_summary = journal_in.case.summary
            journal.concluding_comments = journal_in.case.concluding_comments
        
        # update self-evaluation fields
        if journal_in.self_eval:
            journal.self_eval_good = journal_in.self_eval.good
            journal.self_eval_improve = journal_in.self_eval.improve
        
        # update extras fields
        if journal_in.extras:
            extras = journal_in.extras
            extras_data = extras.model_dump(exclude={
                "pc_competency_unsat_ids", 
                "cl_competency_unsat_ids", 
                "pc_special_techniques_ids",
                "pc_patient_conditions_ids",
                "cl_lens_types_ids"
            }, exclude_unset=True)
            
            for field, value in extras_data.items():
                setattr(journal, field, value)
            
            # update M:N relationships if provided
            if extras.pc_competency_unsat_ids is not None:
                journal.pc_competencies_unsat.clear()
                if extras.pc_competency_unsat_ids:
                    items = self.db.query(models.DictPcCompetency).filter(
                        models.DictPcCompetency.id.in_(extras.pc_competency_unsat_ids)
                    ).all()
                    journal.pc_competencies_unsat.extend(items)
            
            if extras.cl_competency_unsat_ids is not None:
                journal.cl_competencies_unsat.clear()
                if extras.cl_competency_unsat_ids:
                    items = self.db.query(models.DictClCompetency).filter(
                        models.DictClCompetency.id.in_(extras.cl_competency_unsat_ids)
                    ).all()
                    journal.cl_competencies_unsat.extend(items)
            
            if extras.pc_special_techniques_ids is not None:
                journal.pc_special_techniques.clear()
                if extras.pc_special_techniques_ids:
                    items = self.db.query(models.DictPcSpecialTech).filter(
                        models.DictPcSpecialTech.id.in_(extras.pc_special_techniques_ids)
                    ).all()
                    journal.pc_special_techniques.extend(items)
            
            if extras.pc_patient_conditions_ids is not None:
                journal.pc_patient_conditions.clear()
                if extras.pc_patient_conditions_ids:
                    items = self.db.query(models.DictPcPatientCondition).filter(
                        models.DictPcPatientCondition.id.in_(extras.pc_patient_conditions_ids)
                    ).all()
                    journal.pc_patient_conditions.extend(items)
            
            if extras.cl_lens_types_ids is not None:
                journal.cl_lens_types.clear()
                if extras.cl_lens_types_ids:
                    items = self.db.query(models.DictClLensType).filter(
                        models.DictClLensType.id.in_(extras.cl_lens_types_ids)
                    ).all()
                    journal.cl_lens_types.extend(items)
        
        # update custom Q&As (replace all)
        if journal_in.custom_qas is not None:
            # delete existing custom_qas
            self.db.query(models.JournalCustomQA).filter(
                models.JournalCustomQA.journal_id == journal.id
            ).delete()
            
            # add new custom_qas
            for qa_in in journal_in.custom_qas:
                db_qa = models.JournalCustomQA(
                    journal_id=journal.id,
                    **qa_in.model_dump()
                )
                self.db.add(db_qa)

        self.db.commit()
        self.db.refresh(journal)
        return journal

    def submit(self, journal: models.Journal) -> models.Journal:
        """submit a journal, create a version snapshot, and freeze it"""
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

    def delete_by_student_id(self, student_id: uuid.UUID) -> int:
        """delete all journals for a given student (admin use only).
        """
        # first collect all journal ids for this student
        journal_id_rows = (
            self.db.query(models.Journal.id)
            .filter(models.Journal.student_id == student_id)
            .all()
        )
        journal_ids = [row[0] for row in journal_id_rows]
        if not journal_ids:
            return 0

        # delete dependent objects that may block journal deletion
        # 1) follow-up reflections
        self.db.query(models.FollowUp).filter(
            models.FollowUp.journal_id.in_(journal_ids)
        ).delete(synchronize_session=False)

        # 2) ai prompts
        self.db.query(models.Prompt).filter(
            models.Prompt.journal_id.in_(journal_ids)
        ).delete(synchronize_session=False)

        # 3) supervisor formal assessments
        self.db.query(models.JournalSupervisorReflection).filter(
            models.JournalSupervisorReflection.journal_id.in_(journal_ids)
        ).delete(synchronize_session=False)

        # 4) custom q&a entries
        self.db.query(models.JournalCustomQA).filter(
            models.JournalCustomQA.journal_id.in_(journal_ids)
        ).delete(synchronize_session=False)

        # 5) feedback records (audio/transcripts are cascaded via orm, but need manual delete for bulk operations)
        # first handle audio blobs and transcripts attached to feedback
        feedback_id_rows = (
            self.db.query(models.Feedback.id)
            .filter(models.Feedback.journal_id.in_(journal_ids))
            .all()
        )
        feedback_ids = [row[0] for row in feedback_id_rows]

        if feedback_ids:
            # get audio blobs linked to these feedbacks
            audio_blob_id_rows = (
                self.db.query(models.AudioBlob.id)
                .filter(models.AudioBlob.feedback_id.in_(feedback_ids))
                .all()
            )
            audio_blob_ids = [row[0] for row in audio_blob_id_rows]

            if audio_blob_ids:
                # delete transcripts
                self.db.query(models.Transcript).filter(
                    models.Transcript.audio_blob_id.in_(audio_blob_ids)
                ).delete(synchronize_session=False)

                # delete audio blobs
                self.db.query(models.AudioBlob).filter(
                    models.AudioBlob.id.in_(audio_blob_ids)
                ).delete(synchronize_session=False)

        # now delete the feedback itself
        self.db.query(models.Feedback).filter(
            models.Feedback.journal_id.in_(journal_ids)
        ).delete(synchronize_session=False)

        # 6) clear submitted_version_id to avoid FK issues when deleting versions/journals
        self.db.query(models.Journal).filter(
            models.Journal.id.in_(journal_ids)
        ).update(
            {models.Journal.submitted_version_id: None},
            synchronize_session=False,
        )

        # 7) delete version snapshots explicitly (some databases may not have ON DELETE CASCADE)
        self.db.query(models.JournalVersion).filter(
            models.JournalVersion.journal_id.in_(journal_ids)
        ).delete(synchronize_session=False)

        # 8) delete association table entries (M:N relationships)
        # explicitly delete these as bulk delete of journals might not cascade them
        assoc_tables = [
            journal_pc_competency_unsat,
            journal_cl_competency_unsat,
            journal_pc_special_tech,
            journal_pc_patient_condition,
            journal_cl_lens_type,
        ]
        for table in assoc_tables:
            stmt = table.delete().where(table.c.journal_id.in_(journal_ids))
            self.db.execute(stmt)

        # finally delete the journals themselves
        deleted_count = (
            self.db.query(models.Journal)
            .filter(models.Journal.id.in_(journal_ids))
            .delete(synchronize_session=False)
        )

        self.db.commit()
        return deleted_count

