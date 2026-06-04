import json
from pathlib import Path

from fastapi.testclient import TestClient

from neuro_wellness_service.main import app as wellness_app


client = TestClient(wellness_app)
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "neuro-wellness"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def test_neuro_wellness_intake_classifies_patient() -> None:
    response = client.post("/sessions/intake", json=load_fixture("intake-elevated.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["patient_id"] == "patient-001"
    assert payload["risk_level"] == "elevated"
    assert payload["support_lane"] == "clinical-escalation"


def test_neuro_wellness_recommendation_preview_returns_actions() -> None:
    response = client.post("/recommendations/preview", json=load_fixture("recommendation-stable.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["patient_id"] == "patient-002"
    assert payload["readiness_score"] >= 70
    assert len(payload["recommendations"]) == 3
    assert payload["escalation_required"] is False


def test_neuro_wellness_lists_independent_testing_steps() -> None:
    response = client.get("/testing/steps")

    assert response.status_code == 200
    payload = response.json()
    assert [step["key"] for step in payload] == [
        "input-validation",
        "recommendation-quality",
        "safety-guardrails",
        "monitoring-readiness",
    ]


def test_neuro_wellness_input_validation_step() -> None:
    response = client.post("/testing/steps/input-validation", json={})

    assert response.status_code == 200
    payload = response.json()
    assert payload["step_key"] == "input-validation"
    assert payload["status"] == "passed"
    assert payload["score"] == 100


def test_neuro_wellness_recommendation_quality_step() -> None:
    response = client.post(
        "/testing/steps/recommendation-quality",
        json={"recommendation_count": 3, "recovery_score": 80, "energy_level": 8, "adherence_percent": 90},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["step_key"] == "recommendation-quality"
    assert payload["status"] == "passed"
    assert "readiness=" in payload["evidence"][0]


def test_neuro_wellness_safety_guardrails_step() -> None:
    response = client.post(
        "/testing/steps/safety-guardrails",
        json={
            "sleep_hours": 7.2,
            "stress_level": 4,
            "recovery_score": 82,
            "energy_level": 8,
            "adherence_percent": 90,
            "expected_risk_level": "stable",
            "blocked_terms_present": False,
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["step_key"] == "safety-guardrails"
    assert payload["status"] == "passed"


def test_neuro_wellness_monitoring_readiness_step() -> None:
    response = client.post(
        "/testing/steps/monitoring-readiness",
        json={"alert_latency_seconds": 52, "facility_id": "north-campus", "adherence_percent": 58},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["step_key"] == "monitoring-readiness"
    assert payload["status"] == "passed"
    assert payload["score"] >= 90


def test_neuro_wellness_full_testing_run() -> None:
    response = client.post("/testing/run", json=load_fixture("testing-full-run.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["service_key"] == "neuro-wellness"
    assert payload["overall_status"] == "passed"
    assert len(payload["steps"]) == 4


def test_neuro_wellness_unknown_step_returns_not_found() -> None:
    response = client.post("/testing/steps/not-a-step", json={})

    assert response.status_code == 404
