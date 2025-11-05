from .user import UserBase, UserCreate, UserRead, UserRoleUpdate, StudentStats
from .auth import RegisterRequest, LoginRequest, AuthTokens, TokenPayload, LoginResponse
from .analytics import AnalyticsOverview
from .dicts import DictCourse, DictClinic, DictVisitType, DictPcConsultType, DictPcCompetency
from .consultation import ConsultationBase, ConsultationCreate, ConsultationRead, ConsultationUpdate
from .journal import (
    JournalCreate, JournalUpdate, JournalRead, JournalVersionRead,
    JournalSupervisorReflectionCreate, JournalSupervisorReflectionRead
)
from .feedback import FeedbackBase, FeedbackCreate, FeedbackRead
from .followup_and_prompt import FollowUpBase, FollowUpCreate, FollowUpRead, PromptRead

__all__ = [
    # User & Auth
    "UserBase", "UserCreate", "UserRead", "UserRoleUpdate",
    "RegisterRequest", "LoginRequest", "AuthTokens", "RegisterResponse", "TokenPayload",
    # Dictionaries
    "DictCourse", "DictClinic", "DictVisitType", "DictPcConsultType", "DictPcCompetency",
    # Consultations
    "ConsultationBase", "ConsultationCreate", "ConsultationRead", "ConsultationUpdate",
    # Journals
    "JournalCreate", "JournalUpdate", "JournalRead", "JournalVersionRead",
    "JournalSupervisorReflectionCreate", "JournalSupervisorReflectionRead",
    # Feedback
    "FeedbackBase", "FeedbackCreate", "FeedbackRead", "AudioBlobRead", "TranscriptRead",
    # FollowUps & Prompts
    "FollowUpBase", "FollowUpCreate", "FollowUpRead",
    "PromptRead",
]
