from datetime import date
from collections import defaultdict
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.app.models import (
    Journal,
    Feedback,
    DictPcConsultType,
    DictClType,
)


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

    def get_consultation_mix(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
        course_code: str | None = None,
        group_by: str = "course",
        metric: str = "count",
    ):
        """aggregate consultation mix grouped by course and consultation type"""

        base_filters = [
            Journal.status == "submitted",
            Journal.consultation_date.isnot(None),
        ]

        if start_date:
            base_filters.append(Journal.consultation_date >= start_date)
        if end_date:
            base_filters.append(Journal.consultation_date <= end_date)
        if course_code:
            base_filters.append(Journal.course_code == course_code)

        pc_rows = (
            self.db.query(
                Journal.course_code.label("course_code"),
                DictPcConsultType.id.label("type_id"),
                DictPcConsultType.code.label("type_code"),
                DictPcConsultType.label.label("type_label"),
                func.count(Journal.id).label("record_count"),
            )
            .join(DictPcConsultType, Journal.pc_consult_type_id == DictPcConsultType.id)
            .filter(Journal.pc_consult_type_id.isnot(None), *base_filters)
            .group_by(
                Journal.course_code,
                DictPcConsultType.id,
                DictPcConsultType.code,
                DictPcConsultType.label,
            )
            .all()
        )

        cl_rows = (
            self.db.query(
                Journal.course_code.label("course_code"),
                DictClType.id.label("type_id"),
                DictClType.code.label("type_code"),
                DictClType.label.label("type_label"),
                func.count(Journal.id).label("record_count"),
            )
            .join(DictClType, Journal.cl_type_id == DictClType.id)
            .filter(Journal.cl_type_id.isnot(None), *base_filters)
            .group_by(
                Journal.course_code,
                DictClType.id,
                DictClType.code,
                DictClType.label,
            )
            .all()
        )

        datapoints: list[dict] = []
        for row in pc_rows:
            datapoints.append(
                {
                    "course_code": row.course_code,
                    "type_id": row.type_id,
                    "type_code": row.type_code,
                    "type_label": row.type_label,
                    "family": "pc",
                    "count": row.record_count,
                }
            )
        for row in cl_rows:
            datapoints.append(
                {
                    "course_code": row.course_code,
                    "type_id": row.type_id,
                    "type_code": row.type_code,
                    "type_label": row.type_label,
                    "family": "cl",
                    "count": row.record_count,
                }
            )

        if not datapoints:
            return {
                "group_by": group_by,
                "metric": metric,
                "series": [],
            }

        grouped: dict[str | None, list[dict]] = defaultdict(list)

        if group_by == "course":
            for point in datapoints:
                grouped[point["course_code"]].append(point)
        else:
            aggregate_map: dict[tuple, dict] = {}
            for point in datapoints:
                key = (point["type_id"], point["type_code"], point["type_label"], point["family"])
                target = aggregate_map.setdefault(
                    key,
                    {
                        "course_code": None,
                        "type_id": point["type_id"],
                        "type_code": point["type_code"],
                        "type_label": point["type_label"],
                        "family": point["family"],
                        "count": 0,
                    },
                )
                target["count"] += point["count"]
            grouped[None] = list(aggregate_map.values())

        series: list[dict] = []
        for course_key, points in grouped.items():
            total = sum(p["count"] for p in points)
            sorted_points = sorted(points, key=lambda p: (p["family"], p["type_label"] or "", p["type_code"] or ""))
            breakdown = []
            for point in sorted_points:
                percentage = (point["count"] / total) if total else 0.0
                value = point["count"] if metric == "count" else percentage
                breakdown.append(
                    {
                        "consultation_type_id": point["type_id"],
                        "consultation_type_code": point["type_code"],
                        "consultation_type_label": point["type_label"],
                        "family": point["family"],
                        "count": point["count"],
                        "percentage": percentage,
                        "value": value,
                    }
                )
            series.append(
                {
                    "course_code": course_key if group_by == "course" else None,
                    "total": total,
                    "breakdown": breakdown,
                }
            )

        series.sort(key=lambda item: item["course_code"] or "")

        return {
            "group_by": group_by,
            "metric": metric,
            "series": series,
        }

