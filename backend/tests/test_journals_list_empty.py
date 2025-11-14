from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import dependencies
from backend.app.routers import journals as journals_module

client = TestClient(app)

def _override_db():
    yield None

class DummyUser:
    def __init__(self, id="u-stu", role="student"):
        self.id = id
        self.role = role

def test_list_journals_student_empty_ok(monkeypatch):
    app.dependency_overrides[dependencies.get_db] = _override_db
    app.dependency_overrides[dependencies.get_current_user] = lambda: DummyUser()

    class DummyRepo:
        def __init__(self, db): pass
        def list_journals(self, **kwargs):
            return []

    monkeypatch.setattr(journals_module, "JournalRepository", DummyRepo)

    r = client.get("/journals?page=1&pageSize=20")
    assert r.status_code == 200
    assert r.json() == []
