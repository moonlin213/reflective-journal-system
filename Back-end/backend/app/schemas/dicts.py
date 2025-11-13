from pydantic import BaseModel


class DictBase(BaseModel):
    id: int
    code: str
    label: str
    label_zh: str | None = None
    active: bool

    class Config:
        from_attributes = True


class DictCourse(DictBase):
    pass


class DictClinic(DictBase):
    pass


class DictVisitType(DictBase):
    pass


class DictPcConsultType(DictBase):
    pass


class DictPcCompetency(DictBase):
    pass


class DictClCompetency(DictBase):
    pass


class DictPcSpecialTech(DictBase):
    pass


class DictPcPatientCondition(DictBase):
    pass


class DictClLensType(DictBase):
    pass


class DictClType(DictBase):
    pass
