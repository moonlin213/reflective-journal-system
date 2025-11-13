import logging
from sqlalchemy.orm import Session
from backend.app.database import SessionLocal
from backend.app.models import (
    DictCourse, DictClinic, DictVisitType, DictSkill, DictClType, DictClIndication, User,
    DictPcConsultType, DictPcCompetency, DictClCompetency, DictPcSpecialTech,
    DictPcPatientCondition, DictClLensType
)
from backend.seeds.seed_data import (
    COURSES, CLINICS, VISIT_TYPES, SKILLS, CL_TYPES, CL_INDICATIONS, USERS,
    PC_CONSULT_TYPES, PC_COMPETENCIES, CL_COMPETENCIES, PC_SPECIAL_TECHNIQUES,
    PC_PATIENT_CONDITIONS, CL_LENS_TYPES
)
from backend.app.utils.security import get_password_hash


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_dict(db: Session, model, data: list[dict]):
    """generic function to seed a dictionary table"""
    logger.info(f"seeding {model.__tablename__}...")
    for item_data in data:
        db_item = db.query(model).filter(model.code == item_data["code"]).first()
        if not db_item:
            db_item = model(**item_data)
            db.add(db_item)
    db.commit()

def seed_users(db: Session):
    """seed users"""
    logger.info("seeding users...")
    for user_data in USERS:
        db_user = db.query(User).filter(User.email == user_data["email"]).first()
        if not db_user:
            password = user_data.pop("password")
            user_data["password_hash"] = get_password_hash(password)
            db_user = User(**user_data)
            db.add(db_user)
    db.commit()


def main():
    """main seeding function"""
    logger.info("start seeding...")
    db = SessionLocal()
    
    try:
        seed_dict(db, DictCourse, COURSES)
        seed_dict(db, DictClinic, CLINICS)
        seed_dict(db, DictVisitType, VISIT_TYPES)
        # seed_dict(db, DictSkill, SKILLS)
        seed_dict(db, DictClType, CL_TYPES)
        # seed_dict(db, DictClIndication, CL_INDICATIONS)
        seed_dict(db, DictPcConsultType, PC_CONSULT_TYPES)
        seed_dict(db, DictPcCompetency, PC_COMPETENCIES)
        seed_dict(db, DictClCompetency, CL_COMPETENCIES)
        seed_dict(db, DictPcSpecialTech, PC_SPECIAL_TECHNIQUES)
        seed_dict(db, DictPcPatientCondition, PC_PATIENT_CONDITIONS)
        seed_dict(db, DictClLensType, CL_LENS_TYPES)

        seed_users(db)
        logger.info("seeding finished successfully")
    except Exception as e:
        logger.error(f"error during seeding: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    main()

