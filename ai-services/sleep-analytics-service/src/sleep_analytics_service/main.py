from neuro_engine_clinical.wearable_consumers import WearableConsumerStore, WearableIngestSummary
from neuro_engine_fabric.wearables import NormalizedWearableRecord
from neuro_engine_clinical.app_factory import create_clinical_service_app
from neuro_engine_clinical.models import ClinicalServiceDefinition

wearable_store = WearableConsumerStore(service_key="sleep-analytics")

app = create_clinical_service_app(
    ClinicalServiceDefinition(
        key="sleep-analytics",
        name="Sleep Analytics Service",
        port=8057,
        route_prefix="/services/sleep-analytics",
        description="Sleep staging, circadian forecasting, and autonomic recovery scoring.",
        deployment_tier="hybrid",
        primary_modalities=["sleep", "wearables", "autonomic"],
        primary_agents=["Sleep Intelligence Agent", "Neuro-Wellness Coach"],
        mcp_servers=["sleep-mcp", "wearable-mcp", "ai-gateway-mcp"],
        tabs=["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets"],
        api_interfaces=["rest", "graphql", "websocket", "mcp"],
        development_capabilities=[
            "Sleep-stage classifier iteration",
            "Device-specific feature routing",
            "Circadian and recovery model tuning",
        ],
        testing_capabilities=[
            "Annotated sleep study replay",
            "Cross-device accuracy regression",
            "Protocol-specific release validation",
        ],
        monitoring_focus=["sleep stage classification health", "forecast delivery latency", "wearable ingestion continuity"],
    )
)


@app.post("/wearables/ingest", response_model=WearableIngestSummary)
async def ingest_wearable_records(records: list[NormalizedWearableRecord]) -> WearableIngestSummary:
    return wearable_store.ingest(records)


@app.get("/wearables/records")
async def list_wearable_records(patient_id: str | None = None) -> list[dict[str, object]]:
    return [record.model_dump(mode="json") for record in wearable_store.list_records(patient_id)]
