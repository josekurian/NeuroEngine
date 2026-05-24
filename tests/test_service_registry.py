from fastapi.testclient import TestClient

from service_registry.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_services_seeded() -> None:
    response = client.get("/services")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["services"]) >= 2
