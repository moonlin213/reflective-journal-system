from sqlalchemy.orm import Session
from backend.app.models import (
    DictCourse, DictClinic, DictVisitType, DictSkill, DictSpecialTech,
    DictCondition, DictClType, DictClIndication, DictCompetency
)

class DictRepository:
    """repository for dictionary table operations"""

    def __init__(self, db: Session):
        self.db = db
        self.model_map = {
            "course": DictCourse,
            "clinic": DictClinic,
            "visit_type": DictVisitType,
            "skill": DictSkill,
            "special_tech": DictSpecialTech,
            "condition": DictCondition,
            "cl_type": DictClType,
            "cl_indication": DictClIndication,
            "competency": DictCompetency,
        }

    def get_dict_items(self, dict_type: str, course_code: str | None, active: bool | None):
        """get items from a specific dictionary table"""
        model = self.model_map.get(dict_type)
        if not model:
            return []

        query = self.db.query(model)

        if active is not None and hasattr(model, 'active'):
            query = query.filter(model.active == active)

        if course_code and hasattr(model, 'course_code'):
            query = query.filter(model.course_code == course_code)

        return query.all()

