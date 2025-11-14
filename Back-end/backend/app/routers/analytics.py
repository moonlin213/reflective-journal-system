from datetime import date, timedelta
from typing import Literal
from fastapi import APIRouter, Depends, Query, HTTPException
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


@router.get("/consultation-mix", response_model=schemas.ConsultationMixResponse)
def consultation_mix(
    from_date: date | None = Query(
        default=None,
        alias="from",
        description="inclusive start date filter (consultation_date)",
    ),
    to_date: date | None = Query(
        default=None,
        alias="to",
        description="inclusive end date filter (consultation_date)",
    ),
    course_code: str | None = Query(
        default=None,
        description="optional course code filter, e.g. OPTM8521",
    ),
    group_by: Literal["course", "none"] = Query(
        default="course",
        description="group results per course series or aggregate overall",
    ),
    metric: Literal["count", "percentage"] = Query(
        default="count",
        description="return values as absolute counts or percentages",
    ),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """consultation mix across pc/cl consultation types with optional course grouping"""
    if from_date and to_date and from_date > to_date:
        raise HTTPException(status_code=400, detail="'from' date must be before 'to' date")

    repo = AnalyticsRepository(db)
    analytics_data = repo.get_consultation_mix(
        start_date=from_date,
        end_date=to_date,
        course_code=course_code,
        group_by=group_by,
        metric=metric,
    )
    return analytics_data


@router.get("/course-summary", response_model=schemas.CourseSummaryResponse)
def course_summary(
    from_date: date | None = Query(
        default=None,
        alias="from",
        description="inclusive start date filter (consultation_date)",
    ),
    to_date: date | None = Query(
        default=None,
        alias="to",
        description="inclusive end date filter (consultation_date)",
    ),
    course_code: str | None = Query(
        default=None,
        description="optional course code to focus on a single course",
    ),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """course-level summary including overview metrics and exposure counts"""
    if from_date and to_date and from_date > to_date:
        raise HTTPException(status_code=400, detail="'from' date must be before 'to' date")

    repo = AnalyticsRepository(db)
    summaries = repo.get_course_summary(
        start_date=from_date,
        end_date=to_date,
        course_code=course_code,
    )
    return {"items": summaries}


