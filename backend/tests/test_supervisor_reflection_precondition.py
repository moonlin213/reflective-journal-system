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

def _journal_no_feedbacks(user_id):
    return _Obj(id="j-2", student_id=user_id, status="submitted", feedbacks=[])

def test_reflection_requires_feedbacks_409(monkeypatch):
    app.dependency_overrides[dependencies.get_db] = _override_db
    app.dependency_overrides[dependencies.get_current_user] = lambda: DummyUser(id="stu-2")

    class DummyRepo:
        def __init__(self, db): pass
        def get_by_id(self, jid, *opts, **kw):
            return _journal_no_feedbacks("stu-2")
        def add_supervisor_reflection(self, journal, reflection_in):
            return _Obj(id="r-1", journal_id=journal.id, locked_at=None)

    monkeypatch.setattr(journals_module, "JournalRepository", DummyRepo)

    body = {"rating_1_to_5": 5, "overall_learn_apply": "Good"}
    r = client.put("/journals/j-2/student-supervisor-feedback", json=body)
    assert r.status_code == 409
    assert "Cannot add reflection" in r.json().get("detail", "")
