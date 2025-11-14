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