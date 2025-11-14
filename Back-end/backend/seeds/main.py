import logging
from sqlalchemy.orm import Session
from backend.app.database import SessionLocal
from backend.app.models import (
    DictCourse,
    DictClinic,
    DictVisitType,
    DictSkill,
    DictClType,
    DictClIndication,
    User,
    DictPcConsultType,
    DictPcCompetency,
    DictClCompetency,
    DictPcSpecialTech,
    DictPcPatientCondition,
    DictClLensType,
    Journal,
    Feedback,
)
from backend.seeds.seed_data import (
    COURSES,
    CLINICS,
    VISIT_TYPES,
    SKILLS,
    CL_TYPES,
    CL_INDICATIONS,
    USERS,
    PC_CONSULT_TYPES,
    PC_COMPETENCIES,
    CL_COMPETENCIES,
    PC_SPECIAL_TECHNIQUES,
    PC_PATIENT_CONDITIONS,
    CL_LENS_TYPES,
    SAMPLE_JOURNALS,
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
        if db_user:
            continue
        payload = user_data.copy()
        password = payload.pop("password")
        payload["password_hash"] = get_password_hash(password)
        db_user = User(**payload)
        db.add(db_user)
    db.commit()


def seed_sample_journals(db: Session):
    """seed sample journals and feedback for analytics testing"""
    if not SAMPLE_JOURNALS:
        return

    logger.info("seeding sample journals...")
    students = {
        user.email: user
        for user in db.query(User).filter(User.role == "student").all()
    }
    supervisors = {
        user.email: user
        for user in db.query(User).filter(User.role == "supervisor").all()
    }

    clinic_map = {item.code: item.id for item in db.query(DictClinic).all()}
    visit_map = {item.code: item.id for item in db.query(DictVisitType).all()}
    cl_type_map = {item.code: item.id for item in db.query(DictClType).all()}
    pc_consult_map = {
        item.code: item.id for item in db.query(DictPcConsultType).all()
    }

    pc_comp_map = {item.code: item for item in db.query(DictPcCompetency).all()}
    pc_special_map = {item.code: item for item in db.query(DictPcSpecialTech).all()}
    pc_condition_map = {
        item.code: item for item in db.query(DictPcPatientCondition).all()
    }
    cl_lens_map = {item.code: item for item in db.query(DictClLensType).all()}

    for entry in SAMPLE_JOURNALS:
        student = students.get(entry["student_email"])
        if not student:
            logger.warning(
                "skip sample journal %s because student %s is missing",
                entry["slug"],
                entry["student_email"],
            )
            continue

        existing = (
            db.query(Journal)
            .filter(
                Journal.case_summary == entry["case_summary"],
                Journal.consultation_date == entry.get("consultation_date"),
            )
            .first()
        )
        if existing:
            continue

        journal = Journal(
            student_id=student.id,
            course_code=entry["course_code"],
            clinic_id=clinic_map.get(entry.get("clinic_code")),
            visit_type_id=visit_map.get(entry.get("visit_type_code")),
            consultation_date=entry.get("consultation_date"),
            consultation_time=entry.get("consultation_time"),
            patient_initials=entry.get("patient_initials"),
            patient_local_id=entry.get("patient_local_id"),
            patient_age_years=entry.get("patient_age_years"),
            status=entry.get("status", "draft"),
            case_summary=entry["case_summary"],
            self_eval_good=entry.get(
                "self_eval_good", "Auto-seeded journal self-eval good"
            ),
            self_eval_improve=entry.get(
                "self_eval_improve", "Auto-seeded journal self-eval improve"
            ),
            concluding_comments=entry.get("concluding_comments"),
            word_count=entry.get("word_count"),
            submitted_at=entry.get("submitted_at"),
        )
        journal.pc_consult_type_id = pc_consult_map.get(
            entry.get("pc_consult_type_code")
        )
        journal.cl_type_id = cl_type_map.get(entry.get("cl_type_code"))

        if entry.get("pc_competency_codes"):
            journal.pc_competencies_unsat = [
                pc_comp_map[code]
                for code in entry["pc_competency_codes"]
                if code in pc_comp_map
            ]
        if entry.get("pc_special_technique_codes"):
            journal.pc_special_techniques = [
                pc_special_map[code]
                for code in entry["pc_special_technique_codes"]
                if code in pc_special_map
            ]
        if entry.get("pc_patient_condition_codes"):
            journal.pc_patient_conditions = [
                pc_condition_map[code]
                for code in entry["pc_patient_condition_codes"]
                if code in pc_condition_map
            ]
        if entry.get("cl_lens_type_codes"):
            journal.cl_lens_types = [
                cl_lens_map[code]
                for code in entry["cl_lens_type_codes"]
                if code in cl_lens_map
            ]

        db.add(journal)
        db.flush()

        feedback_data = entry.get("feedback")
        if feedback_data:
            supervisor = supervisors.get(feedback_data["supervisor_email"])
            if not supervisor:
                logger.warning(
                    "skip feedback for %s due to missing supervisor %s",
                    entry["slug"],
                    feedback_data["supervisor_email"],
                )
            else:
                existing_feedback = (
                    db.query(Feedback)
                    .filter(
                        Feedback.journal_id == journal.id,
                        Feedback.supervisor_id == supervisor.id,
                    )
                    .first()
                )
                if not existing_feedback:
                    feedback = Feedback(
                        journal_id=journal.id,
                        supervisor_id=supervisor.id,
                        text=feedback_data["text"],
                        rating=feedback_data["rating"],
                    )
                    if feedback_data.get("created_at"):
                        feedback.created_at = feedback_data["created_at"]
                        feedback.updated_at = feedback_data["created_at"]
                    db.add(feedback)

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
        seed_sample_journals(db)
        logger.info("seeding finished successfully")
    except Exception as e:
        logger.error(f"error during seeding: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    main()

