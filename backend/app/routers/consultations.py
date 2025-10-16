from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import uuid

from backend.app import schemas, models
from backend.app.database import get_db
from backend.app.dependencies import get_current_user
from backend.app.repositories.consultation_repository import ConsultationRepository

router = APIRouter()


@router.get("", response_model=List[schemas.ConsultationRead])
def list_consultations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """list consultations"""
    repo = ConsultationRepository(db)
    consultations = repo.list(skip=skip, limit=limit)
    return consultations


@router.post("", response_model=schemas.ConsultationRead, status_code=status.HTTP_201_CREATED)
def create_consultation(
    consultation_in: schemas.ConsultationCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """create a new consultation"""
    repo = ConsultationRepository(db)
    consultation = repo.create(consultation_in=consultation_in, user_id=current_user.id)
    return consultation


@router.get("/{consultation_id}", response_model=schemas.ConsultationRead)
def get_consultation(
    consultation_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """get a specific consultation by id"""
    repo = ConsultationRepository(db)
    consultation = repo.get_by_id(consultation_id)
    if not consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")
    return consultation


