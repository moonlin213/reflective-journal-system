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

    def list_students_with_stats(self, skip: int = 0, limit: int = 100):
        """
        List all students with their journal stats.
        - total_journals: count of all journals created by the student.
        - needs_feedback_count: count of submitted journals without feedback.
        """
        
        # Subquery to count total journals per student
        total_journals_sq = self.db.query(
            Journal.student_id,
            func.count(Journal.id).label("total_journals")
        ).group_by(Journal.student_id).subquery()

        # Subquery to count journals needing feedback per student
        needs_feedback_sq = self.db.query(
            Journal.student_id,
            func.count(Journal.id).label("needs_feedback_count")
        ).outerjoin(Feedback).filter(
            Journal.status == 'submitted',
            Feedback.id == None
        ).group_by(Journal.student_id).subquery()

        # Main query to get student details and join with stats
        results = self.db.query(
            User.id,
            User.display_name,
            User.email,
            func.coalesce(total_journals_sq.c.total_journals, 0).label("total_journals"),
            func.coalesce(needs_feedback_sq.c.needs_feedback_count, 0).label("needs_feedback_count")
        ).filter(
            User.role == 'student'
        ).outerjoin(
            total_journals_sq, User.id == total_journals_sq.c.student_id
        ).outerjoin(
            needs_feedback_sq, User.id == needs_feedback_sq.c.student_id
        ).offset(skip).limit(limit).all()
        
        return results

