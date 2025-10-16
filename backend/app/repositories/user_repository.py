from sqlalchemy.orm import Session
from backend.app.models import User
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

