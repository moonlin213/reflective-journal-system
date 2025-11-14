from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import dependencies
from backend.app.routers import journals as journals_module

client = TestClient(app)

def _override_db():
    yield None

class DummyUser:
    def __init__(self, id="u1", role="student"):
        self.id = id
        self.role = role

class _Obj:
    def __init__(self, **kw): self.__dict__.update(kw)

def _submitted_journal_for(user_id):
    return _Obj(id="j-1", student_id=user_id, status="submitted")

def test_update_submitted_returns_409(monkeypatch):
    app.dependency_overrides[dependencies.get_db] = _override_db
    app.dependency_overrides[dependencies.get_current_user] = lambda: DummyUser(id="stu-1")

    class DummyRepo:
        def __init__(self, db): pass
        def get_by_id(self, jid):
            return _submitted_journal_for("stu-1")
        def update(self, journal, journal_in):
            return journal

    monkeypatch.setattr(journals_module, "JournalRepository", DummyRepo)

    r = client.put("/journals/j-1", json={"clinic_id": 2})
    assert r.status_code == 409
    assert "Cannot update a submitted journal" in r.json().get("detail", "")

def test_submit_already_submitted_returns_409(monkeypatch):
    app.dependency_overrides[dependencies.get_db] = _override_db
    app.dependency_overrides[dependencies.get_current_user] = lambda: DummyUser(id="stu-1")

    class DummyRepo:
        def __init__(self, db): pass
        def get_by_id(self, jid):
            return _submitted_journal_for("stu-1")
        def submit(self, journal):
            return journal

    monkeypatch.setattr(journals_module, "JournalRepository", DummyRepo)

    r = client.post("/journals/j-1/submit")
    assert r.status_code == 409
    assert "already submitted" in r.json().get("detail", "").lower()
