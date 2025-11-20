import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from backend.app import schemas, models
from backend.app.database import get_db
from backend.app.dependencies import require_convenor, require_supervisor
from backend.app.repositories.user_repository import UserRepository
from backend.app.repositories.journal_repository import JournalRepository

router = APIRouter()


@router.get("/students-stats", response_model=list[schemas.StudentStats], dependencies=[Depends(require_supervisor)])
def list_students_with_stats(
    page: int = Query(1, ge=1, description="Page number, starting from 1"),
    page_size: int = Query(100, ge=1, le=200, alias="pageSize", description="Number of items per page"),
    search_name: str = Query(None, alias="searchName", description="Search by student display name (case-insensitive)"),
    db: Session = Depends(get_db),
):
    """
    retrieve a list of students with their journal statistics.
    accessible only by supervisors and convenors.
    
    statistics:
    - total_journals: total count of all journals created by the student
    - needs_feedback_count: count of submitted journals without any feedbacks
    """
    user_repo = UserRepository(db)
    
    skip = (page - 1) * page_size
    limit = page_size

    students_stats = user_repo.list_students_with_stats(skip=skip, limit=limit, search_name=search_name)
    return students_stats


@router.get("/{user_id}", response_model=schemas.UserRead, dependencies=[Depends(require_supervisor)])
def get_user_by_id(
    user_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Get a user by user ID.
    Accessible only by supervisors and convenors.
    """
    user_repo = UserRepository(db)
    user = user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("", response_model=list[schemas.UserRead], dependencies=[Depends(require_convenor)])
def list_users(
    page: int = Query(1, ge=1, description="Page number, starting from 1"),
    page_size: int = Query(100, ge=1, le=200, alias="pageSize", description="Number of items per page"),
    db: Session = Depends(get_db),
):
    """
    Retrieve users with pagination (page and pageSize).
    """
    user_repo = UserRepository(db)
    
    skip = (page - 1) * page_size
    limit = page_size
    
    users = user_repo.get_multi(skip=skip, limit=limit)
    return users


@router.post("", response_model=schemas.UserRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_convenor)])
def create_user(
    user_in: schemas.UserCreate,
    db: Session = Depends(get_db),
):
    """
    Create new user.
    """
    user_repo = UserRepository(db)
    user = user_repo.get_user_by_email(email=user_in.email)
    if user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
    user = user_repo.create_user(user_in=user_in)
    return user


@router.put("/{user_id}/role", response_model=schemas.UserRead, dependencies=[Depends(require_convenor)])
def update_user_role(
    user_id: uuid.UUID,
    role_in: schemas.UserRoleUpdate,
    db: Session = Depends(get_db),
):
    """
    Update a user's role.
    """
    user_repo = UserRepository(db)
    user = user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    updated_user = user_repo.update_role(user=user, role=role_in.role)
    return updated_user


@router.delete("/{user_id}", response_model=schemas.UserRead, dependencies=[Depends(require_convenor)])
def delete_user(
    user_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    Delete a user.
    """
    user_repo = UserRepository(db)
    user = user_repo.delete_by_id(user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.delete(
    "/{user_id}/journals",
    dependencies=[Depends(require_convenor)],
)
def delete_student_journals(
    user_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    """
    delete all journals (and related data) for a given student user_id.
    accessible only by convenors (admin role).
    """
    user_repo = UserRepository(db)
    user = user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role != "student":
        raise HTTPException(status_code=400, detail="Target user is not a student")

    journal_repo = JournalRepository(db)
    try:
        deleted_count = journal_repo.delete_by_student_id(user_id)
    except Exception as e:
        # surface internal error details to client for easier debugging
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"failed to delete journals for user {user_id}: {e}",
        ) from e

    return {
        "user_id": str(user_id),
        "deleted_journals": deleted_count,
    }
