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

    def list_cl_competencies(self) -> list[models.DictClCompetency]:
        return self.db.query(models.DictClCompetency).all()

    def list_pc_special_techs(self) -> list[models.DictPcSpecialTech]:
        return self.db.query(models.DictPcSpecialTech).all()

    def list_pc_patient_conditions(self) -> list[models.DictPcPatientCondition]:
        return self.db.query(models.DictPcPatientCondition).all()

    def list_cl_lens_types(self) -> list[models.DictClLensType]:
        return self.db.query(models.DictClLensType).all()

    def list_pc_consult_types(self) -> list[models.DictPcConsultType]:
        return self.db.query(models.DictPcConsultType).all()

    def list_cl_types(self) -> list[models.DictClType]:
        return self.db.query(models.DictClType).all()

