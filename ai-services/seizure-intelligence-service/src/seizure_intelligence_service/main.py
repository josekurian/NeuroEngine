from fastapi import HTTPException

from neuro_engine_clinical.app_factory import create_clinical_service_app
from neuro_engine_clinical.models import ClinicalServiceDefinition
from seizure_intelligence_service.workflow import (
    STEP_CATALOG,
    EventReviewResponse,
    IndependentSeizureTestStep,
    SeizureCaseRequest,
    SeizureTestRunResponse,
    SeizureTestStepRequest,
    SeizureTestStepResult,
    SeizureTriageResponse,
    evaluate_test_step,
    review_event,
    run_full_test_suite,
    triage_case,
)

app = create_clinical_service_app(
    ClinicalServiceDefinition(
        key="seizure-intelligence",
        name="Seizure Intelligence Service",
        port=8055,
        route_prefix="/services/seizure-intelligence",
        description="EEG anomaly detection, multimodal risk scoring, and escalation support.",
        deployment_tier="clinical",
        primary_modalities=["eeg", "wearables", "ehr"],
        primary_agents=["Seizure Analysis Agent", "Tele-neurology Agent"],
        mcp_servers=["eeg-mcp", "ehr-mcp", "ai-gateway-mcp", "compliance-mcp"],
        tabs=["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets", "governance"],
        api_interfaces=["rest", "graphql", "grpc", "websocket", "mcp"],
        development_capabilities=[
            "Waveform feature engineering",
            "Risk score threshold management",
            "Multimodal escalation logic",
        ],
        testing_capabilities=[
            "Retrospective EEG cohort replay",
            "Sensitivity and specificity regression",
            "Clinical-review release gating",
        ],
        monitoring_focus=["anomaly detection drift", "risk scoring latency", "escalation workflow success"],
    )
)


@app.post("/cases/triage", response_model=SeizureTriageResponse)
async def create_case_triage(request: SeizureCaseRequest) -> SeizureTriageResponse:
    return triage_case(request)


@app.post("/cases/review", response_model=EventReviewResponse)
async def review_case(request: SeizureCaseRequest) -> EventReviewResponse:
    return review_event(request)


@app.get("/testing/steps", response_model=list[IndependentSeizureTestStep])
async def list_testing_steps() -> list[IndependentSeizureTestStep]:
    return STEP_CATALOG


@app.post("/testing/steps/{step_key}", response_model=SeizureTestStepResult)
async def run_testing_step(step_key: str, request: SeizureTestStepRequest) -> SeizureTestStepResult:
    try:
        return evaluate_test_step(step_key, request)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="testing step not found") from exc


@app.post("/testing/run", response_model=SeizureTestRunResponse)
async def run_testing_suite(request: SeizureTestStepRequest) -> SeizureTestRunResponse:
    return run_full_test_suite(request)


@app.get("/monitoring/summary")
async def monitoring_summary() -> dict[str, object]:
    return {
        "service_key": "seizure-intelligence",
        "metrics": [
            {"name": "risk_scoring_latency_ms", "target": 500, "status": "healthy"},
            {"name": "waveform_ingest_quality", "target": 98, "status": "healthy"},
            {"name": "critical_escalation_ack", "target": 95, "status": "watch"},
        ],
        "alerts": [
            "Escalate immediately when high-risk classification and spike burden are both present",
            "Route waveform artifact excess above 0.20 to manual EEG review",
        ],
    }
