from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.app.models import Journal, Feedback


class AnalyticsRepository:
    """repository for analytics/reporting db operations"""

    def __init__(self, db: Session):
        self.db = db

    def get_overview_analytics(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
    ):
        """get overview analytics for the dashboard"""

        filters = self._build_filters(start_date, end_date)

        submit_count = self._count_submissions(filters)
        on_time_rate = self._calc_on_time_rate(filters, submit_count)
        supervisor_coverage_rate = self._calc_supervisor_coverage(filters, submit_count)
        feedback_turnaround_median_hours = self._calc_feedback_turnaround(filters)

        return {
            "submit_count": submit_count,
            "on_time_rate": on_time_rate,
            "supervisor_coverage_rate": supervisor_coverage_rate,
            "feedback_turnaround_median_hours": feedback_turnaround_median_hours,
        }

    def _build_filters(
        self,
        start_date: date | None,
        end_date: date | None,
    ):
        filters = [Journal.status == "submitted"]

        if start_date and end_date:
            reference_date = func.coalesce(
                Journal.consultation_date,
                func.date(Journal.submitted_at),
            )
            filters.extend(
                [
                    reference_date >= start_date,
                    reference_date < end_date,
                ]
            )

        return filters

    def _count_submissions(self, filters):
        count_result = self.db.query(func.count(Journal.id)).filter(*filters).scalar()
        return count_result or 0

    def _calc_on_time_rate(self, filters, submit_count):
        if submit_count == 0:
            return 0.0

        on_time_filters = filters + [
            Journal.consultation_date.isnot(None),
            Journal.submitted_at.isnot(None),
            func.date(Journal.submitted_at) <= Journal.consultation_date + 7,
        ]

        on_time_total = (
            self.db.query(func.count(Journal.id)).filter(*on_time_filters).scalar() or 0
        )
        return on_time_total / submit_count

    def _calc_supervisor_coverage(self, filters, submit_count):
        if submit_count == 0:
            return 0.0

        coverage_total = (
            self.db.query(func.count(func.distinct(Journal.id)))
            .join(Feedback, Feedback.journal_id == Journal.id)
            .filter(*filters)
            .scalar()
            or 0
        )
        return coverage_total / submit_count

    def _calc_feedback_turnaround(self, filters):
        turnaround_filters = list(filters) + [
            Journal.submitted_at.isnot(None),
            Feedback.created_at.isnot(None),
        ]

        turnaround_subquery = (
            self.db.query(
                (
                    func.extract("epoch", Feedback.created_at - Journal.submitted_at)
                    / 3600
                ).label("hours")
            )
            .join(Journal, Feedback.journal_id == Journal.id)
            .filter(*turnaround_filters)
            .subquery()
        )

        median_hours_result = (
            self.db.query(
                func.percentile_cont(0.5).within_group(
                    turnaround_subquery.c.hours.asc()
                )
            ).scalar()
            or 0.0
        )

        return median_hours_result

