from datetime import datetime, date, time
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app import dependencies
from backend.app.routers import journals as journals_module

client = TestClient(app)

def _override_db():
    yield None

class DummyUser:
    def __init__(self, role="convenor"):
        self.role = role
        self.id = "u-staff"

class _Obj:
    def __init__(self, **kw): self.__dict__.update(kw)

def _make_dummy_journal():
    student = _Obj(id="stu-1", display_name="Alice Student")
    pc_unsat = [_Obj(code="PC1", label="History Taking")]
    cl_unsat = [_Obj(code="CL2", label="Lens Handling")]
    return _Obj(
        id="j-1",
        student=student,
        course_code="OPTM8522",
        status="submitted",
        consultation_date=date(2025, 5, 1),
        consultation_time=time(10, 30, 0),
        clinic_id=1,
        visit_type_id=2,
        pc_consult_type_id=3,
        pc_competencies_unsat=pc_unsat,
        cl_competencies_unsat=cl_unsat,
        word_count=456,
        submitted_at=datetime(2025, 5, 2, 9, 0, 0),
        created_at=datetime(2025, 5, 1, 12, 0, 0),
        updated_at=datetime(2025, 5, 2, 8, 0, 0),
        supervisor_reflection=None,
        case_summary="Patient presented with ...",
        self_eval_improve="Need to improve time management ...",
    )

class DummyQuery:
    def __init__(self, items): self._items = items
    def offset(self, _): return self
    def limit(self, _): return self
    def all(self): return self._items

def test_export_csv_brief_headers_and_content(monkeypatch):
    app.dependency_overrides[dependencies.get_db] = _override_db
    app.dependency_overrides[dependencies.get_current_user] = lambda: DummyUser(role="convenor")

    class DummyRepo:
        def __init__(self, db): pass
        def _build_journal_query(self, **kwargs):
            return DummyQuery([_make_dummy_journal()])

    monkeypatch.setattr(journals_module, "JournalRepository", DummyRepo)

    r = client.get("/journals/export/csv", params={"export_scope": "page", "template": "brief"})
    assert r.status_code == 200
    assert r.headers.get("Content-Type", "").startswith("text/csv")
    assert r.headers.get("Content-Disposition") == 'attachment; filename=journals.csv'

    csv_text = r.text.splitlines()
    assert "journal_id,student_id,student_name,course_code,status" in csv_text[0]
    assert "Alice Student" in r.text
    assert "OPTM8522" in r.text
    assert "PC1" in r.text
    assert "Lens Handling" in r.text
