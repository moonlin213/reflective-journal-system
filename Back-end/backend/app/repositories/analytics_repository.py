from datetime import date
from collections import defaultdict
from sqlalchemy.orm import Session
from sqlalchemy import func, case, and_
from backend.app.models import (
    Journal,
    Feedback,
    DictPcConsultType,
    DictClType,
    DictPcSpecialTech,
    DictPcPatientCondition,
    DictClLensType,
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

    def get_course_summary(
        self,
        start_date: date | None = None,
        end_date: date | None = None,
        course_code: str | None = None,
    ):
        """summaries per course with overview metrics and exposure counts"""

        base_filters = [Journal.status == "submitted"]
        if start_date or end_date:
            base_filters.append(Journal.consultation_date.isnot(None))
        if start_date:
            base_filters.append(Journal.consultation_date >= start_date)
        if end_date:
            base_filters.append(Journal.consultation_date <= end_date)
        if course_code:
            base_filters.append(Journal.course_code == course_code)

        on_time_case = case(
            (
                and_(
                    Journal.consultation_date.isnot(None),
                    Journal.submitted_at.isnot(None),
                    func.date(Journal.submitted_at) <= Journal.consultation_date + 7,
                ),
                1,
            ),
            else_=0,
        )

        course_rows = (
            self.db.query(
                Journal.course_code.label("course_code"),
                func.count(Journal.id).label("submit_count"),
                func.sum(on_time_case).label("on_time_count"),
            )
            .filter(*base_filters)
            .group_by(Journal.course_code)
            .all()
        )

        if not course_rows:
            return []

        submit_map = {row.course_code: row.submit_count for row in course_rows}
        on_time_map = {row.course_code: row.on_time_count for row in course_rows}

        feedback_rows = (
            self.db.query(
                Journal.course_code.label("course_code"),
                func.count(func.distinct(Journal.id)).label("with_feedback"),
            )
            .join(Feedback, Feedback.journal_id == Journal.id)
            .filter(*base_filters)
            .group_by(Journal.course_code)
            .all()
        )
        feedback_map = {row.course_code: row.with_feedback for row in feedback_rows}

        turnaround_filters = [
            Journal.status == "submitted",
            Journal.submitted_at.isnot(None),
            Feedback.created_at.isnot(None),
        ]
        if start_date or end_date:
            turnaround_filters.append(Journal.consultation_date.isnot(None))
        if start_date:
            turnaround_filters.append(Journal.consultation_date >= start_date)
        if end_date:
            turnaround_filters.append(Journal.consultation_date <= end_date)
        if course_code:
            turnaround_filters.append(Journal.course_code == course_code)

        turnaround_subquery = (
            self.db.query(
                Journal.course_code.label("course_code"),
                (
                    func.extract("epoch", Feedback.created_at - Journal.submitted_at)
                    / 3600
                ).label("hours"),
            )
            .join(Feedback, Feedback.journal_id == Journal.id)
            .filter(*turnaround_filters)
            .subquery()
        )

        median_rows = (
            self.db.query(
                turnaround_subquery.c.course_code,
                func.percentile_cont(0.5).within_group(
                    turnaround_subquery.c.hours.asc()
                ).label("median_hours"),
            )
            .group_by(turnaround_subquery.c.course_code)
            .all()
        )
        median_map = {
            row.course_code: (row.median_hours or 0.0) for row in median_rows
        }

        def build_exposure_map(rows):
            grouped_data = defaultdict(list)
            for row in rows:
                grouped_data[row.course_code].append(
                    {
                        "item_id": row.item_id,
                        "code": row.item_code,
                        "label": row.item_label,
                        "count": row.record_count,
                    }
                )
            return grouped_data

        pc_consult_rows = (
            self.db.query(
                Journal.course_code.label("course_code"),
                DictPcConsultType.id.label("item_id"),
                DictPcConsultType.code.label("item_code"),
                DictPcConsultType.label.label("item_label"),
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
        cl_type_rows = (
            self.db.query(
                Journal.course_code.label("course_code"),
                DictClType.id.label("item_id"),
                DictClType.code.label("item_code"),
                DictClType.label.label("item_label"),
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
        pc_special_rows = (
            self.db.query(
                Journal.course_code.label("course_code"),
                DictPcSpecialTech.id.label("item_id"),
                DictPcSpecialTech.code.label("item_code"),
                DictPcSpecialTech.label.label("item_label"),
                func.count(func.distinct(Journal.id)).label("record_count"),
            )
            .join(Journal.pc_special_techniques)
            .filter(*base_filters)
            .group_by(
                Journal.course_code,
                DictPcSpecialTech.id,
                DictPcSpecialTech.code,
                DictPcSpecialTech.label,
            )
            .all()
        )
        pc_condition_rows = (
            self.db.query(
                Journal.course_code.label("course_code"),
                DictPcPatientCondition.id.label("item_id"),
                DictPcPatientCondition.code.label("item_code"),
                DictPcPatientCondition.label.label("item_label"),
                func.count(func.distinct(Journal.id)).label("record_count"),
            )
            .join(Journal.pc_patient_conditions)
            .filter(*base_filters)
            .group_by(
                Journal.course_code,
                DictPcPatientCondition.id,
                DictPcPatientCondition.code,
                DictPcPatientCondition.label,
            )
            .all()
        )
        cl_lens_rows = (
            self.db.query(
                Journal.course_code.label("course_code"),
                DictClLensType.id.label("item_id"),
                DictClLensType.code.label("item_code"),
                DictClLensType.label.label("item_label"),
                func.count(func.distinct(Journal.id)).label("record_count"),
            )
            .join(Journal.cl_lens_types)
            .filter(*base_filters)
            .group_by(
                Journal.course_code,
                DictClLensType.id,
                DictClLensType.code,
                DictClLensType.label,
            )
            .all()
        )

        pc_consult_exposure = build_exposure_map(pc_consult_rows)
        cl_type_exposure = build_exposure_map(cl_type_rows)
        pc_special_exposure = build_exposure_map(pc_special_rows)
        pc_condition_exposure = build_exposure_map(pc_condition_rows)
        cl_lens_exposure = build_exposure_map(cl_lens_rows)

        def format_exposure(items, submit_total):
            if not items:
                return []
            sorted_items = sorted(items, key=lambda x: x["count"], reverse=True)
            formatted = []
            for item in sorted_items:
                percentage = (item["count"] / submit_total) if submit_total else 0.0
                formatted.append(
                    {
                        "item_id": item["item_id"],
                        "code": item["code"],
                        "label": item["label"],
                        "count": item["count"],
                        "percentage": percentage,
                    }
                )
            return formatted

        summaries = []
        for course, submit_total in submit_map.items():
            if not course:
                continue
            on_time_rate = (
                (on_time_map.get(course) or 0) / submit_total if submit_total else 0.0
            )
            supervisor_coverage = (
                (feedback_map.get(course) or 0) / submit_total if submit_total else 0.0
            )
            median_hours = median_map.get(course, 0.0)

            summaries.append(
                {
                    "course_code": course,
                    "submit_count": submit_total,
                    "on_time_rate": on_time_rate,
                    "supervisor_coverage_rate": supervisor_coverage,
                    "feedback_turnaround_median_hours": median_hours,
                    "pc_consult_types": format_exposure(
                        pc_consult_exposure.get(course, []), submit_total
                    ),
                    "cl_types": format_exposure(
                        cl_type_exposure.get(course, []), submit_total
                    ),
                    "pc_special_techniques": format_exposure(
                        pc_special_exposure.get(course, []), submit_total
                    ),
                    "pc_patient_conditions": format_exposure(
                        pc_condition_exposure.get(course, []), submit_total
                    ),
                    "cl_lens_types": format_exposure(
                        cl_lens_exposure.get(course, []), submit_total
                    ),
                }
            )

        summaries.sort(key=lambda item: item["course_code"])
        return summaries
