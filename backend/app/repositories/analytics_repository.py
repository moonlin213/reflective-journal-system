from sqlalchemy.orm import Session
from sqlalchemy import func, text
from backend.app.models import Journal, Feedback


class AnalyticsRepository:
    """repository for analytics/reporting db operations"""

    def __init__(self, db: Session):
        self.db = db

    def get_overview_analytics(self):
        """get overview analytics for the dashboard"""
        
        # for simplicity, we are not filtering by date/course in this MVP implementation
        
        # 1. submit count
        submit_count = self.db.query(Journal).filter(Journal.status == "submitted").count()

        # 2. on time rate (placeholder logic: submitted within 7 days of consultation)
        # in a real app, this would be based on course-specific deadlines
        on_time_submissions = self.db.query(Journal).join(Journal.consultation).filter(
            Journal.status == "submitted",
            Journal.submitted_at <= Journal.consultation.consultation_date + text("INTERVAL '7 days'")
        ).count()
        on_time_rate = (on_time_submissions / submit_count) if submit_count > 0 else 0.0

        # 3. supervisor coverage rate
        journals_with_feedback = self.db.query(Journal.id).filter(
            Journal.status == "submitted"
        ).join(Feedback).distinct().count()
        supervisor_coverage_rate = (journals_with_feedback / submit_count) if submit_count > 0 else 0.0
        
        # 4. feedback turnaround median hours
        # using percentile_cont for median calculation
        turnaround_subquery = self.db.query(
            func.extract('epoch', Feedback.created_at - Journal.submitted_at) / 3600
        ).join(Journal).subquery()
        
        median_hours_result = self.db.query(
            func.percentile_cont(0.5).within_group(turnaround_subquery.c.anon_1.asc())
        ).scalar()
        
        return {
            "submit_count": submit_count,
            "on_time_rate": on_time_rate,
            "supervisor_coverage_rate": supervisor_coverage_rate,
            "feedback_turnaround_median_hours": median_hours_result or 0.0
        }

