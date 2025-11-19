from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.app.models import User, Journal, Feedback
from backend.app.schemas import UserCreate
from backend.app.utils.security import get_password_hash


class UserRepository:
    """user repository for db operations"""

    def __init__(self, db: Session):
        self.db = db

    def get_user_by_email(self, email: str) -> User | None:
        """get user by email"""
        return self.db.query(User).filter(User.email == email).first()

    def create_user(self, user_in: UserCreate) -> User:
        """create user"""
        hashed_password = get_password_hash(user_in.password)
        db_user = User(
            email=user_in.email,
            password_hash=hashed_password,
            role=user_in.role,
            display_name=user_in.display_name,
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def get_by_id(self, user_id: int) -> User | None:
        """get user by id"""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_multi(self, skip: int = 0, limit: int = 100) -> list[User]:
        """get multiple users"""
        return self.db.query(User).offset(skip).limit(limit).all()

    def update_role(self, user: User, role: str) -> User:
        """update user role"""
        user.role = role
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete_by_id(self, user_id: int) -> User | None:
        """delete user by id"""
        user = self.get_by_id(user_id)
        if user:
            self.db.delete(user)
            self.db.commit()
        return user

    def list_students_with_stats(self, skip: int = 0, limit: int = 100, search_name: str = None):
        """
        list all students with their journal stats.
        - total_journals: count of SUBMITTED journals by the student
        - needs_feedback_count: count of submitted journals without any feedbacks
        
        Args:
            skip: number of records to skip (for pagination)
            limit: maximum number of records to return
            search_name: filter by student display name (case-insensitive partial match)
        """
        
        # subquery to count total SUBMITTED journals per student
        total_journals_sq = self.db.query(
            Journal.student_id,
            func.count(Journal.id).label("total_journals")
        ).filter(
            Journal.status == 'submitted'  # only count submitted journals
        ).group_by(Journal.student_id).subquery()

        # subquery to count journals needing feedback per student
        # a journal needs feedback if it's submitted and has NO feedbacks
        needs_feedback_sq = self.db.query(
            Journal.student_id,
            func.count(Journal.id).label("needs_feedback_count")
        ).outerjoin(
            Feedback, 
            Journal.id == Feedback.journal_id
        ).filter(
            Journal.status == 'submitted',
            Feedback.id.is_(None)  # use is_(None) instead of == None for better SQL
        ).group_by(Journal.student_id).subquery()

        # main query to get student details and join with stats
        query = self.db.query(
            User.id,
            User.display_name,
            User.email,
            func.coalesce(total_journals_sq.c.total_journals, 0).label("total_journals"),
            func.coalesce(needs_feedback_sq.c.needs_feedback_count, 0).label("needs_feedback_count")
        ).filter(
            User.role == 'student'
        )
        
        # apply search filter if provided
        if search_name:
            query = query.filter(User.display_name.ilike(f"%{search_name}%"))
        
        # join with subqueries
        query = query.outerjoin(
            total_journals_sq, User.id == total_journals_sq.c.student_id
        ).outerjoin(
            needs_feedback_sq, User.id == needs_feedback_sq.c.student_id
        )
        
        # apply pagination
        results = query.offset(skip).limit(limit).all()
        
        return results

