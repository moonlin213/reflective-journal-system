from .base import Base
from .user import User, Assignment
from .dicts import (
    DictCourse, DictClinic, DictVisitType, DictSkill, DictSpecialTech,
    DictCondition, DictClType, DictClIndication, DictCompetency,
    DictPcConsultType, DictPcCompetency
)
from .consultation import Consultation
from .journal import (
    Journal, JournalSkill, JournalVersion,
    JournalSupervisorReflection, JournalCustomQA
)
from .feedback import Feedback, AudioBlob, Transcript
from .followup_and_prompt import FollowUp, Prompt
