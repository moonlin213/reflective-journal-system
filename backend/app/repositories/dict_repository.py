from sqlalchemy.orm import Session

from backend.app import models


class DictRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_courses(self) -> list[models.DictCourse]:
        return self.db.query(models.DictCourse).all()

    def list_clinics(self) -> list[models.DictClinic]:
        return self.db.query(models.DictClinic).all()

    def list_visit_types(self) -> list[models.DictVisitType]:
        return self.db.query(models.DictVisitType).all()

    def list_pc_competencies(self) -> list[models.DictPcCompetency]:
        return self.db.query(models.DictPcCompetency).all()

