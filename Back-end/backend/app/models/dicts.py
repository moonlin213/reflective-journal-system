from sqlalchemy import Text, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base


class DictBase(Base):
    __abstract__ = True
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    label: Mapped[str] = mapped_column(Text, nullable=False)
    label_zh: Mapped[str | None] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    course_code: Mapped[str | None] = mapped_column(ForeignKey("dict_course.code"))


class DictCourse(Base):
    __tablename__ = "dict_course"
    code: Mapped[str] = mapped_column(Text, primary_key=True)
    label: Mapped[str] = mapped_column(Text, nullable=False)
    label_zh: Mapped[str | None] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class DictClinic(DictBase):
    __tablename__ = "dict_clinic"

    course_code = None  # type: ignore


class DictVisitType(DictBase):
    __tablename__ = "dict_visit_type"


class DictSkill(DictBase):
    __tablename__ = "dict_skill"


class DictSpecialTech(DictBase):
    __tablename__ = "dict_special_tech"


class DictCondition(DictBase):
    __tablename__ = "dict_condition"


class DictClType(DictBase):
    __tablename__ = "dict_cl_type"

    course_code = None  # type: ignore


class DictClIndication(DictBase):
    __tablename__ = "dict_cl_indication"

    course_code = None  # type: ignore


class DictCompetency(DictBase):
    __tablename__ = "dict_competency"


class DictPcConsultType(DictBase):
    __tablename__ = "dict_pc_consult_type"


class DictPcCompetency(DictBase):
    __tablename__ = "dict_pc_competency"


class DictClCompetency(DictBase):
    __tablename__ = "dict_cl_competency"


class DictPcSpecialTech(DictBase):
    __tablename__ = "dict_pc_special_tech"


class DictPcPatientCondition(DictBase):
    __tablename__ = "dict_pc_patient_condition"


class DictClLensType(DictBase):
    __tablename__ = "dict_cl_lens_type"
