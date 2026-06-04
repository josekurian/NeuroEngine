from fastapi.testclient import TestClient

from fatigue_ai_service.main import app as fatigue_app
from neuro_gateway.main import app as gateway_app
from neuro_wellness_service.main import app as neuro_wellness_app


def test_gateway_catalog_includes_all_services() -> None:
    client = TestClient(gateway_app)

    response = client.get("/api/catalog")

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 7
    assert payload[0]["development_capabilities"]
    assert payload[0]["testing_capabilities"]
    assert payload[0]["monitoring_capabilities"]


def test_gateway_lane_summary_exposes_service_capabilities() -> None:
    client = TestClient(gateway_app)

    response = client.get("/api/lanes/monitoring")

    assert response.status_code == 200
    payload = response.json()
    assert payload["lane"] == "monitoring"
    assert any(service["service_key"] == "seizure-intelligence" for service in payload["services"])


def test_neuro_wellness_service_has_workspace_and_lane_endpoints() -> None:
    client = TestClient(neuro_wellness_app)

    workspace = client.get("/workspace")
    monitoring = client.post("/capabilities/monitoring", json={})

    assert workspace.status_code == 200
    assert "monitoring" in workspace.json()["tabs"]
    assert monitoring.status_code == 200
    assert monitoring.json()["lane"] == "monitoring"


def test_fatigue_service_exposes_testing_lane() -> None:
    client = TestClient(fatigue_app)

    response = client.post("/capabilities/testing", json={"facility_id": "west"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["service_key"] == "fatigue-ai"
    assert payload["next_actions"]
