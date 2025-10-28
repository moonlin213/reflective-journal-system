import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app import schemas
from backend.app.database import get_db
from backend.app.dependencies import require_convenor
from backend.app.repositories.user_repository import UserRepository

router = APIRouter()


@router.get("", response_model=list[schemas.UserRead], dependencies=[Depends(require_convenor)])
def list_users(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
):
    """
    Retrieve users.
    """
    user_repo = UserRepository(db)
    users = user_repo.get_multi(skip=skip, limit=limit)
    return users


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
