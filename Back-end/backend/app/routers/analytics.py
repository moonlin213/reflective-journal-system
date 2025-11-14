from datetime import date, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app import schemas, models
from backend.app.database import get_db
from backend.app.dependencies import get_current_user
from backend.app.repositories.analytics_repository import AnalyticsRepository

router = APIRouter()


@router.get("/overview", response_model=schemas.AnalyticsOverviewResponse)
def overview(
    week_start: date | None = Query(
        default=None,
        description="optional monday date to fetch metrics for that week",
        example="2025-03-03",
    ),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """get overview analytics"""
    # permission check (e.g., only convenors) can be added here
    repo = AnalyticsRepository(db)
    overall = repo.get_overview_analytics()
    weekly = None

    if week_start:
        week_end = week_start + timedelta(days=7)
        weekly = repo.get_overview_analytics(week_start, week_end)

    return {"overall": overall, "weekly": weekly}


