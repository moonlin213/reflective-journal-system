# backend/tests/test_api.py
# These tests avoid hitting real DB/auth by overriding dependencies and repositories.

from fastapi.testclient import TestClient
from uuid import uuid4

from backend.app.main import app
from backend.app import dependencies  # for get_current_user override

# ---------- helpers ----------

class DummyUser:
    def __init__(self, role: str):
        self.id = uuid4()
        self.role = role
        # the code sometimes checks .email/.display_name in other paths; add if needed
        self.email = "dummy@student.unsw.edu.au"
        self.display_name = "Dummy Student"

def override_db():
    # a generator that yields a dummy "db" then closes; matches Depends(get_db)
    yield None

# ---------- global dependency overrides for tests ----------
app.dependency_overrides[dependencies.get_db] = override_db  # type: ignore

client = TestClient(app)

# ---------- 0. sanity check ----------

def test_root_alive():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json().get("message") == "SRJ API is running"

def test_auth_refresh_is_placeholder_501():
    r = client.post("/auth/refresh")
    assert r.status_code == 501
    assert r.json()["detail"] == "Not implemented"

# ---------- 1. /journals RBAC & behaviour (monkeypatch repositories) ----------

def test_list_journals_student_sees_self(monkeypatch):
    # arrange
    from backend.app.routers import journals as jr

    calls = {"kwargs": None}

    class FakeRepo:
        def __init__(self, _db):
            pass
        def list_journals(self, **kwargs):
            # capture kwargs to assert student_id equals current_user.id
            calls["kwargs"] = kwargs
            return []  # empty list is OK with response_model
        # used by export path to build query; not used here

    # override repository class used in router
    monkeypatch.setattr(jr, "JournalRepository", FakeRepo)

    # override auth: current user is student
    student = DummyUser(role="student")
    app.dependency_overrides[dependencies.get_current_user] = lambda: student  # type: ignore

    # act
    r = client.get("/journals?page=1&pageSize=20")
    assert r.status_code == 200
    assert r.json() == []

    # assert
    assert calls["kwargs"] is not None
    assert calls["kwargs"]["student_id"] == student.id

def test_list_journals_convenor_can_filter(monkeypatch):
    from backend.app.routers import journals as jr
    calls = {"kwargs": None}

    class FakeRepo:
        def __init__(self, _db):
            pass
        def list_journals(self, **kwargs):
            calls["kwargs"] = kwargs
            return []

    monkeypatch.setattr(jr, "JournalRepository", FakeRepo)

    convenor = DummyUser(role="convenor")
    app.dependency_overrides[dependencies.get_current_user] = lambda: convenor  # type: ignore

    # provide a target student id and make sure router passes it through
    import uuid
    target = uuid.uuid4()

    r = client.get(f"/journals?user_id={target}")
    assert r.status_code == 200
    assert calls["kwargs"]["student_id"] == target  # NOT convenor.id

def test_submit_journal_conflict_when_already_submitted(monkeypatch):
    from backend.app.routers import journals as jr

    class Obj:
        pass

    class FakeRepo:
        def __init__(self, _db):
            pass
        def get_by_id(self, _id, *opts):
            j = Obj()
            j.student_id = current.id
            j.status = "submitted"
            return j

    monkeypatch.setattr(jr, "JournalRepository", FakeRepo)

    current = DummyUser(role="student")
    app.dependency_overrides[dependencies.get_current_user] = lambda: current  # type: ignore

    r = client.post(f"/journals/{uuid4()}/submit")
    assert r.status_code == 409
    assert "already" in r.json()["detail"].lower()

# ---------- 2. /journals/export/csv returns CSV & header ----------

def test_export_csv_header_only_ok(monkeypatch):
    from backend.app.routers import journals as jr

    class StubQuery:
        # provide chained API used by router: .offset().limit().all()
        def offset(self, *_):
            return self
        def limit(self, *_):
            return self
        def all(self):
            return []  # no rows, CSV will still have header

    class FakeRepo:
        def __init__(self, _db):
            pass
        def _build_journal_query(self, **kwargs):
            return StubQuery()

    monkeypatch.setattr(jr, "JournalRepository", FakeRepo)

    convenor = DummyUser(role="convenor")
    app.dependency_overrides[dependencies.get_current_user] = lambda: convenor  # type: ignore

    r = client.get("/journals/export/csv?export_scope=page&template=brief&page=1&pageSize=20")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    # content-disposition header set
    assert "attachment; filename=journals.csv" in r.headers.get("content-disposition", "")

# ---------- 3. /analytics/overview shape ----------

def test_analytics_overview_shape(monkeypatch):
    from backend.app.routers import analytics as ar

    class FakeRepo:
        def __init__(self, _db):
            pass
        def get_overview_analytics(self):
            return {
                "submit_count": 120,
                "on_time_rate": 0.86,
                "supervisor_coverage_rate": 0.80,
                "feedback_turnaround_median_hours": 48.5,
            }

    monkeypatch.setattr(ar, "AnalyticsRepository", FakeRepo)

    convenor = DummyUser(role="convenor")
    app.dependency_overrides[dependencies.get_current_user] = lambda: convenor  # type: ignore

    r = client.get("/analytics/overview")
    assert r.status_code == 200
    body = r.json()
    assert set(body.keys()) == {
        "submit_count",
        "on_time_rate",
        "supervisor_coverage_rate",
        "feedback_turnaround_median_hours",
    }
    assert body["submit_count"] >= 0
    assert 0.0 <= body["on_time_rate"] <= 1.0
    assert 0.0 <= body["supervisor_coverage_rate"] <= 1.0