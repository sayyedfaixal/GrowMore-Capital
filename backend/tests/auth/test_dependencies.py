from fastapi.testclient import TestClient

from app.main import app


def test_missing_token_returns_401() -> None:
    client = TestClient(app)
    response = client.get("/auth/me")
    assert response.status_code == 401
    assert response.json()["detail"].startswith("Missing")
