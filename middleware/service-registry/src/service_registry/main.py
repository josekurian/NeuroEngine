from fastapi import FastAPI, HTTPException

from service_registry.models import RegistrySnapshot, ServiceRegistration

app = FastAPI(
    title="NeuroEngine Service Registry",
    version="0.1.0",
    summary="Registry for discoverable NeuroEngine services and MCP endpoints",
)

_registry: dict[str, ServiceRegistration] = {
    "api-gateway": ServiceRegistration(
        service_name="api-gateway",
        service_type="gateway",
        owner="platform-engineering",
        endpoint="https://api-gateway.internal.neuroengine",
        capabilities=["tenant-routing", "api-governance", "interface-discovery"],
        compliance_tags=["hipaa", "audit-required", "tenant-aware"],
    ),
    "ai-gateway-mcp": ServiceRegistration(
        service_name="ai-gateway-mcp",
        service_type="mcp-server",
        owner="platform-ai",
        endpoint="https://ai-gateway-mcp.internal.neuroengine",
        capabilities=["model-routing", "tool-execution", "structured-output"],
        compliance_tags=["hipaa", "audit-required"],
    ),
    "neuro-wellness-service": ServiceRegistration(
        service_name="neuro-wellness-service",
        service_type="ai-service",
        owner="wellness-ai",
        endpoint="https://neuro-wellness.internal.neuroengine",
        capabilities=["recovery-guidance", "personalization", "engagement-monitoring"],
        compliance_tags=["hipaa", "hybrid-tier"],
    ),
    "seizure-intelligence-service": ServiceRegistration(
        service_name="seizure-intelligence-service",
        service_type="ai-service",
        owner="clinical-neuro-ai",
        endpoint="https://seizure-intelligence.internal.neuroengine",
        capabilities=["eeg-anomaly-detection", "risk-scoring", "multimodal-correlation"],
        compliance_tags=["hipaa", "clinical-review"],
    ),
    "pediatric-biomarker-service": ServiceRegistration(
        service_name="pediatric-biomarker-service",
        service_type="ai-service",
        owner="pediatric-neuro-ai",
        endpoint="https://pediatric-biomarkers.internal.neuroengine",
        capabilities=["developmental-anomaly-detection", "longitudinal-tracking", "sleep-correlation"],
        compliance_tags=["hipaa", "pediatric-controls"],
    ),
    "sleep-analytics-service": ServiceRegistration(
        service_name="sleep-analytics-service",
        service_type="ai-service",
        owner="sleep-ai",
        endpoint="https://sleep-analytics.internal.neuroengine",
        capabilities=["sleep-staging", "circadian-forecasting", "recovery-scoring"],
        compliance_tags=["hipaa", "hybrid-tier"],
    ),
    "fatigue-ai-service": ServiceRegistration(
        service_name="fatigue-ai-service",
        service_type="ai-service",
        owner="occupational-ai",
        endpoint="https://fatigue-ai.internal.neuroengine",
        capabilities=["burnout-risk-scoring", "voice-feature-fusion", "trend-monitoring"],
        compliance_tags=["research-tier", "audit-required"],
    ),
    "neuro-phenotyping-service": ServiceRegistration(
        service_name="neuro-phenotyping-service",
        service_type="ai-service",
        owner="research-ai",
        endpoint="https://neuro-phenotyping.internal.neuroengine",
        capabilities=["baseline-modeling", "progression-analysis", "digital-phenotypes"],
        compliance_tags=["hipaa", "hybrid-tier"],
    ),
    "multimodal-ai-service": ServiceRegistration(
        service_name="multimodal-ai-service",
        service_type="ai-service",
        owner="platform-ai",
        endpoint="https://multimodal-intelligence.internal.neuroengine",
        capabilities=["cross-modality-fusion", "shared-embeddings", "downstream-inference"],
        compliance_tags=["hipaa", "hybrid-tier"],
    ),
    "semantic-preparation": ServiceRegistration(
        service_name="semantic-preparation",
        service_type="middleware",
        owner="data-platform",
        endpoint="https://semantic-preparation.internal.neuroengine",
        capabilities=["dataset-registry", "pipeline-orchestration", "human-verification"],
        compliance_tags=["hipaa", "research-tier", "audit-required"],
    ),
}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "service-registry"}


@app.get("/services", response_model=RegistrySnapshot)
async def list_services() -> RegistrySnapshot:
    return RegistrySnapshot(services=list(_registry.values()))


@app.get("/services/{service_name}", response_model=ServiceRegistration)
async def get_service(service_name: str) -> ServiceRegistration:
    service = _registry.get(service_name)
    if service is None:
        raise HTTPException(status_code=404, detail="service not found")
    return service


@app.post("/services", response_model=ServiceRegistration)
async def register_service(service: ServiceRegistration) -> ServiceRegistration:
    _registry[service.service_name] = service
    return service
