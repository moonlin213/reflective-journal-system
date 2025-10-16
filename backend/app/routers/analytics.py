from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app import schemas, models
from backend.app.database import get_db
from backend.app.dependencies import get_current_user
from backend.app.repositories.analytics_repository import AnalyticsRepository

router = APIRouter()


@router.get("/overview", response_model=schemas.AnalyticsOverview)
def overview(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """get overview analytics"""
    # permission check (e.g., only convenors) can be added here
    repo = AnalyticsRepository(db)
    analytics_data = repo.get_overview_analytics()
    return analytics_data


