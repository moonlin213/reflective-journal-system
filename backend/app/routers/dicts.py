from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app import schemas
from backend.app.database import get_db
from backend.app.repositories.dict_repository import DictRepository

router = APIRouter()


@router.get("/{dict_type}", response_model=List[schemas.DictItem])
def get_dict(
    dict_type: str,
    course: str | None = None,
    active: bool | None = True,
    db: Session = Depends(get_db),
):
    """get dictionary items by type"""
    repo = DictRepository(db)
    items = repo.get_dict_items(dict_type=dict_type, course_code=course, active=active)
    return items


