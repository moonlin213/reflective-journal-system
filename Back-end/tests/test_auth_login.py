# backend/tests/test_auth_login.py
from uuid import uuid4
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app import dependencies
from backend.app.routers import auth as auth_module


def _override_db():
    yield None


def test_login_success_returns_tokens_and_role(monkeypatch):

    class DummyUser:
        def __init__(self, email="student@example.com", role="student"):
            self.id = uuid4()
            self.email = email
            self.role = role
            self.password_hash = "hashed"

    class DummyRepo:
        def __init__(self, db):
            pass

        def get_user_by_email(self, email):
            return DummyUser(email=email)

    def fake_verify_password(plain, hashed):
        return True

    def fake_create_access_token(data):
        return "fake.jwt.token"

    app.dependency_overrides[dependencies.get_db] = _override_db
    monkeypatch.setattr(auth_module, "UserRepository", DummyRepo)
    monkeypatch.setattr(auth_module, "verify_password", fake_verify_password)
    monkeypatch.setattr(auth_module, "create_access_token", fake_create_access_token)

    client = TestClient(app)
    res = client.post("/auth/login", data={"username": "student@example.com", "password": "secret"})
    assert res.status_code == 200
    body = res.json()
    assert body["access_token"] == "fake.jwt.token"
    assert body["refresh_token"] == "fake.jwt.token"
    assert body["role"] == "student"
    assert "user_id" in body


def test_login_wrong_password_returns_401(monkeypatch):

    class DummyUser:
        def __init__(self, email="student@example.com", role="student"):
            self.id = uuid4()
            self.email = email
            self.role = role
            self.password_hash = "hashed"

    class DummyRepo:
        def __init__(self, db):
            pass

        def get_user_by_email(self, email):
            return DummyUser(email=email)

    def fake_verify_password(plain, hashed):
        return False

    def fake_create_access_token(data):
        return "should-not-be-used"

    app.dependency_overrides[dependencies.get_db] = _override_db
    monkeypatch.setattr(auth_module, "UserRepository", DummyRepo)
    monkeypatch.setattr(auth_module, "verify_password", fake_verify_password)
    monkeypatch.setattr(auth_module, "create_access_token", fake_create_access_token)

    client = TestClient(app)
    res = client.post("/auth/login", data={"username": "student@example.com", "password": "wrong"})
    assert res.status_code == 401
    assert res.json()["detail"].lower().startswith("incorrect")

