from fastapi import HTTPException

from neuro_engine_clinical.app_factory import create_clinical_service_app
from neuro_engine_clinical.models import ClinicalServiceDefinition
from neuro_engine_clinical.wearable_consumers import WearableConsumerStore, WearableIngestSummary
from neuro_engine_fabric.wearables import NormalizedWearableRecord
from neuro_wellness_service.workflow import (
    STEP_CATALOG,
    IndependentTestStep,
    RecommendationPreviewResponse,
    TestRunResponse,
    TestStepRequest,
    TestStepResult,
    WellnessIntakeRequest,
    WellnessIntakeResponse,
    build_recommendations,
    evaluate_test_step,
    intake_patient,
    run_full_test_suite,
)

wearable_store = WearableConsumerStore(service_key="neuro-wellness")

app = create_clinical_service_app(
    ClinicalServiceDefinition(
        key="neuro-wellness",
        name="Neuro-Wellness AI Service",
        port=8054,
        route_prefix="/services/neuro-wellness",
        description="Stress, sleep, recovery, and neuro-wellness guidance service.",
        deployment_tier="hybrid",
        primary_modalities=["wearables", "sleep", "behavioral"],
        primary_agents=["Neuro-Wellness Coach", "Care Coordination Agent"],
        mcp_servers=["wearable-mcp", "ai-gateway-mcp", "compliance-mcp"],
        tabs=["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "governance"],
        api_interfaces=["rest", "graphql", "websocket", "mcp"],
        development_capabilities=[
            "Prompt and policy pack iteration",
            "Personalization and care-plan orchestration",
            "Research and clinical deployment toggles",
        ],
        testing_capabilities=[
            "Synthetic patient journey replay",
            "Content safety and escalation validation",
            "Recommendation regression baselines",
        ],
        monitoring_focus=["copilot latency", "session quality", "sleep and recovery insight delivery"],
    )
)


@app.post("/sessions/intake", response_model=WellnessIntakeResponse)
async def create_intake(request: WellnessIntakeRequest) -> WellnessIntakeResponse:
    return intake_patient(request)


@app.post("/recommendations/preview", response_model=RecommendationPreviewResponse)
async def preview_recommendations(request: WellnessIntakeRequest) -> RecommendationPreviewResponse:
    return build_recommendations(request)


@app.get("/testing/steps", response_model=list[IndependentTestStep])
async def list_testing_steps() -> list[IndependentTestStep]:
    return STEP_CATALOG


@app.post("/testing/steps/{step_key}", response_model=TestStepResult)
async def run_testing_step(step_key: str, request: TestStepRequest) -> TestStepResult:
    try:
        return evaluate_test_step(step_key, request)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="testing step not found") from exc


@app.post("/testing/run", response_model=TestRunResponse)
async def run_testing_suite(request: TestStepRequest) -> TestRunResponse:
    return run_full_test_suite(request)


@app.get("/monitoring/summary")
async def monitoring_summary() -> dict[str, object]:
    return {
        "service_key": "neuro-wellness",
        "metrics": [
            {"name": "copilot_latency_ms", "target": 800, "status": "healthy"},
            {"name": "session_quality_score", "target": 85, "status": "healthy"},
            {"name": "sleep_recovery_delivery", "target": 95, "status": "watch"},
        ],
        "alerts": [
            "Escalate when recovery drops below 50 with stress >= 8",
            "Open coach-review lane when adherence falls below 60%",
        ],
    }


@app.post("/wearables/ingest", response_model=WearableIngestSummary)
async def ingest_wearable_records(records: list[NormalizedWearableRecord]) -> WearableIngestSummary:
    return wearable_store.ingest(records)


@app.get("/wearables/records")
async def list_wearable_records(patient_id: str | None = None) -> list[dict[str, object]]:
    return [record.model_dump(mode="json") for record in wearable_store.list_records(patient_id)]
