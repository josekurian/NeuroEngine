import json
from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from neuro_wellness_service.main import app as neuro_wellness_app
from sleep_analytics_service.main import app as sleep_analytics_app
from wearable_mcp.main import app as wearable_mcp_app


WEARABLE_FIXTURES = Path(__file__).resolve().parent / "fixtures" / "wearables"
wearable_client = TestClient(wearable_mcp_app)
wellness_client = TestClient(neuro_wellness_app)
sleep_client = TestClient(sleep_analytics_app)


def load_fixture(name: str) -> dict:
    return json.loads((WEARABLE_FIXTURES / name).read_text())


def profile_payload(vendor: str) -> dict[str, object]:
    return {
        "vendor": vendor,
        "account_id": f"{vendor}-account",
        "patient_id": "patient-wearable-001",
        "tenant_id": "sandbox-hospital",
        "facility_id": "main-campus",
        "scopes": ["sleep", "heart_rate", "recovery"],
        "connected_at": datetime.now(UTC).isoformat(),
    }


def test_wearable_mcp_health_and_adapters() -> None:
    health = wearable_client.get("/health")
    adapters = wearable_client.get("/adapters")

    assert health.status_code == 200
    assert health.json()["service"] == "wearable-mcp"
    assert adapters.status_code == 200
    assert len(adapters.json()) == 4


def test_wearable_mcp_ingests_apple_payload() -> None:
    response = wearable_client.post(
        "/ingest/apple-healthkit",
        json={
            "payload": load_fixture("apple-healthkit-sleep.json"),
            "profile": profile_payload("apple-healthkit"),
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["receipt"]["total_records"] == 2
    assert payload["normalized"]["vendor"] == "apple-healthkit"


def test_normalized_records_flow_into_neuro_wellness() -> None:
    normalized = wearable_client.post(
        "/normalize/whoop",
        json={
            "payload": load_fixture("whoop-recovery.json"),
            "profile": profile_payload("whoop"),
        },
    ).json()

    response = wellness_client.post("/wearables/ingest", json=normalized["records"])

    assert response.status_code == 200
    payload = response.json()
    assert payload["service_key"] == "neuro-wellness"
    assert payload["total_records"] == 2
    assert payload["insights"]


def test_normalized_records_flow_into_sleep_analytics() -> None:
    normalized = wearable_client.post(
        "/normalize/health-connect",
        json={
            "payload": load_fixture("health-connect-sleep-spo2.json"),
            "profile": profile_payload("health-connect"),
        },
    ).json()

    response = sleep_client.post("/wearables/ingest", json=normalized["records"])

    assert response.status_code == 200
    payload = response.json()
    assert payload["service_key"] == "sleep-analytics"
    assert payload["signal_counts"]["sleep.session.v1"] == 1
    assert sleep_client.get("/wearables/records?patient_id=patient-wearable-001").status_code == 200
