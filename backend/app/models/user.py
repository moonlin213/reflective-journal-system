import uuid
from typing import List

from sqlalchemy import Column, String, Text, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, CITEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, LockVersionMixin


class User(Base, TimestampMixin, LockVersionMixin):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(CITEXT, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(Text)
    role: Mapped[str] = mapped_column(Text)
    display_name: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # relationships
    supervised_students: Mapped[List["Assignment"]] = relationship(
        "Assignment", foreign_keys="[Assignment.supervisor_id]", back_populates="supervisor"
    )
    supervisors: Mapped[List["Assignment"]] = relationship(
        "Assignment", foreign_keys="[Assignment.student_id]", back_populates="student"
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(primary_key=True)
    supervisor_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    supervisor: Mapped["User"] = relationship("User", foreign_keys=[supervisor_id], back_populates="supervised_students")
    student: Mapped["User"] = relationship("User", foreign_keys=[student_id], back_populates="supervisors")

    __table_args__ = (UniqueConstraint("supervisor_id", "student_id", name="uq_supervisor_student"),)

    def __repr__(self) -> str:
        return f"<Assignment(supervisor_id={self.supervisor_id}, student_id={self.student_id})>"
