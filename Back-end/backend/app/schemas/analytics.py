from typing import Literal
from pydantic import BaseModel


class AnalyticsOverview(BaseModel):
    submit_count: int
    on_time_rate: float
    supervisor_coverage_rate: float
    feedback_turnaround_median_hours: float

    class Config:
        orm_mode = True


class AnalyticsOverviewResponse(BaseModel):
    overall: AnalyticsOverview
    weekly: AnalyticsOverview | None = None


class ConsultationMixBreakdown(BaseModel):
    consultation_type_id: int | None
    consultation_type_code: str | None
    consultation_type_label: str
    family: Literal["pc", "cl"]
    count: int
    percentage: float
    value: float


class ConsultationMixSeries(BaseModel):
    course_code: str | None
    total: int
    breakdown: list[ConsultationMixBreakdown]


class ConsultationMixResponse(BaseModel):
    group_by: Literal["course", "none"]
    metric: Literal["count", "percentage"]
    series: list[ConsultationMixSeries]


class CourseExposureItem(BaseModel):
    item_id: int | None
    code: str | None
    label: str
    count: int
    percentage: float


class CourseSummary(BaseModel):
    course_code: str
    submit_count: int
    on_time_rate: float
    supervisor_coverage_rate: float
    feedback_turnaround_median_hours: float
    pc_consult_types: list[CourseExposureItem]
    cl_types: list[CourseExposureItem]
    pc_special_techniques: list[CourseExposureItem]
    pc_patient_conditions: list[CourseExposureItem]
    cl_lens_types: list[CourseExposureItem]


class CourseSummaryResponse(BaseModel):
    items: list[CourseSummary]