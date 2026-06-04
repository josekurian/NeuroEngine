import json
from pathlib import Path

from fastapi.testclient import TestClient

from seizure_intelligence_service.main import app as seizure_app


client = TestClient(seizure_app)
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "seizure-intelligence"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def test_seizure_triage_high_risk_case() -> None:
    response = client.post("/cases/triage", json=load_fixture("triage-high-risk.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["case_id"] == "case-1001"
    assert payload["risk_band"] == "high"
    assert payload["escalation_path"] == "tele-neurology-escalation"


def test_seizure_review_watch_case() -> None:
    response = client.post("/cases/review", json=load_fixture("review-watch-case.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["case_id"] == "case-1002"
    assert payload["review_queue"] == "priority-review"
    assert payload["findings"]


def test_seizure_lists_independent_testing_steps() -> None:
    response = client.get("/testing/steps")

    assert response.status_code == 200
    payload = response.json()
    assert [step["key"] for step in payload] == [
        "waveform-validation",
        "risk-scoring",
        "clinical-guardrails",
        "alert-routing",
    ]


def test_seizure_waveform_validation_step() -> None:
    response = client.post("/testing/steps/waveform-validation", json=load_fixture("testing-full-run.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["step_key"] == "waveform-validation"
    assert payload["status"] == "passed"


def test_seizure_risk_scoring_step() -> None:
    response = client.post("/testing/steps/risk-scoring", json=load_fixture("testing-full-run.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["step_key"] == "risk-scoring"
    assert payload["status"] == "passed"
    assert "derived_risk_band=high" in payload["evidence"][0]


def test_seizure_clinical_guardrails_step() -> None:
    response = client.post("/testing/steps/clinical-guardrails", json=load_fixture("testing-full-run.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["step_key"] == "clinical-guardrails"
    assert payload["status"] == "passed"


def test_seizure_alert_routing_step() -> None:
    response = client.post("/testing/steps/alert-routing", json=load_fixture("testing-full-run.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["step_key"] == "alert-routing"
    assert payload["status"] == "passed"
    assert payload["score"] == 100


def test_seizure_full_testing_run() -> None:
    response = client.post("/testing/run", json=load_fixture("testing-full-run.json"))

    assert response.status_code == 200
    payload = response.json()
    assert payload["service_key"] == "seizure-intelligence"
    assert payload["overall_status"] == "passed"
    assert len(payload["steps"]) == 4


def test_seizure_unknown_step_returns_not_found() -> None:
    response = client.post("/testing/steps/not-a-step", json=load_fixture("testing-full-run.json"))

    assert response.status_code == 404
