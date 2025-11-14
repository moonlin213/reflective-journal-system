from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_root_health_ok():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json().get("message") == "SRJ API is running"

def test_auth_refresh_not_implemented():
    r = client.post("/auth/refresh")
    assert r.status_code == 501
    assert "Not implemented" in r.json().get("detail", "")
