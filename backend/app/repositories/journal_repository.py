import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.app.models import Journal, JournalSkill, JournalVersion, consultation
from backend.app.schemas import JournalCreate, JournalUpdate


class JournalRepository:
    """repository for journal db operations"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, journal_id: uuid.UUID) -> Optional[Journal]:
        """get a journal by id"""
        return self.db.query(Journal).filter(Journal.id == journal_id).first()

    def create(self, journal_in: JournalCreate, student_id: uuid.UUID) -> Journal:
        """create a new journal"""
        
        journal_data = journal_in.model_dump(exclude={"skill_ids"})
        db_journal = Journal(**journal_data, student_id=student_id, status="draft")
        
        self.db.add(db_journal)
        self.db.flush()  # flush to get the journal id

        if journal_in.skill_ids:
            for skill_id in journal_in.skill_ids:
                db_skill = JournalSkill(journal_id=db_journal.id, skill_id=skill_id)
                self.db.add(db_skill)

        self.db.commit()
        self.db.refresh(db_journal)
        return db_journal

    def list_by_student(self, student_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[Journal]:
        """list journals for a specific student"""
        return self.db.query(Journal).filter(Journal.student_id == student_id).offset(skip).limit(limit).all()

    def update(self, journal: Journal, journal_in: JournalUpdate) -> Journal:
        """update a journal"""
        update_data = journal_in.model_dump(exclude_unset=True, exclude={"skill_ids"})
        for field, value in update_data.items():
            setattr(journal, field, value)

        if journal_in.skill_ids is not None:
            # simple delete and recreate for skills
            self.db.query(JournalSkill).filter(JournalSkill.journal_id == journal.id).delete()
            for skill_id in journal_in.skill_ids:
                db_skill = JournalSkill(journal_id=journal.id, skill_id=skill_id)
                self.db.add(db_skill)

        self.db.commit()
        self.db.refresh(journal)
        return journal
        
    def submit(self, journal: Journal) -> Journal:
        """submit a journal, create a version snapshot, and freeze it"""
        # 1. create snapshot
        snapshot_data = {
            "case_summary": journal.case_summary,
            "self_eval_good": journal.self_eval_good,
            "self_eval_improve": journal.self_eval_improve,
            "skill_ids": [skill.skill_id for skill in journal.skills]
        }
        
        # get next version number
        version_no = self.db.query(JournalVersion).filter(JournalVersion.journal_id == journal.id).count() + 1

        version = JournalVersion(
            journal_id=journal.id,
            version_no=version_no,
            snapshot=snapshot_data,
            created_by=journal.student_id
        )
        self.db.add(version)
        self.db.flush()

        # 2. update journal status
        journal.status = "submitted"
        journal.submitted_at = version.created_at
        journal.submitted_version_id = version.id
        
        self.db.commit()
        self.db.refresh(journal)
        return journal

