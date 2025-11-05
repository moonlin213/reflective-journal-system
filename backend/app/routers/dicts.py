from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app import schemas
from backend.app.database import get_db
from backend.app.repositories.dict_repository import DictRepository

router = APIRouter()


@router.get("/courses", response_model=list[schemas.DictCourse])
def list_courses(db: Session = Depends(get_db)):
    repo = DictRepository(db)
    return repo.list_courses()


@router.get("/clinics", response_model=list[schemas.DictClinic])
def list_clinics(db: Session = Depends(get_db)):
    repo = DictRepository(db)
    return repo.list_clinics()


@router.get("/visit_types", response_model=list[schemas.DictVisitType])
def list_visit_types(db: Session = Depends(get_db)):
    repo = DictRepository(db)
    return repo.list_visit_types()


@router.get("/pc_competencies", response_model=list[schemas.DictPcCompetency])
def list_pc_competencies(db: Session = Depends(get_db)):
    repo = DictRepository(db)
    return repo.list_pc_competencies()


