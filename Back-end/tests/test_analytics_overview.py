from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import dependencies
from backend.app.routers import analytics as analytics_module
from backend.app.schemas.analytics import AnalyticsOverview

client = TestClient(app)

def _override_db():
    yield None

class DummyUser:
    def __init__(self, role="convenor"):
        self.role = role
        self.id = "dummy"

def test_analytics_overview_ok(monkeypatch):
    app.dependency_overrides[dependencies.get_db] = _override_db
    app.dependency_overrides[dependencies.get_current_user] = lambda: DummyUser(role="convenor")

    class DummyRepo:
        def __init__(self, db): pass
        def get_overview_analytics(self):
            return AnalyticsOverview(
                submit_count=1234,
                on_time_rate=0.81,
                supervisor_coverage_rate=0.87,
                feedback_turnaround_median_hours=48.0,
            )

    monkeypatch.setattr(analytics_module, "AnalyticsRepository", DummyRepo)

    r = client.get("/analytics/overview")
    assert r.status_code == 200
    body = r.json()
    assert body["submit_count"] == 1234
    assert 0 <= body["on_time_rate"] <= 1
    assert 0 <= body["supervisor_coverage_rate"] <= 1
    assert body["feedback_turnaround_median_hours"] == 48.0
