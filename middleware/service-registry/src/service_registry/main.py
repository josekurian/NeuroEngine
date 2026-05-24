from fastapi import FastAPI, HTTPException

from service_registry.models import RegistrySnapshot, ServiceRegistration

app = FastAPI(
    title="NeuroEngine Service Registry",
    version="0.1.0",
    summary="Registry for discoverable NeuroEngine services and MCP endpoints",
)

_registry: dict[str, ServiceRegistration] = {
    "ai-gateway-mcp": ServiceRegistration(
        service_name="ai-gateway-mcp",
        service_type="mcp-server",
        owner="platform-ai",
        endpoint="https://ai-gateway-mcp.internal.neuroengine",
        capabilities=["model-routing", "tool-execution", "structured-output"],
        compliance_tags=["hipaa", "audit-required"],
    ),
    "seizure-intelligence-service": ServiceRegistration(
        service_name="seizure-intelligence-service",
        service_type="ai-service",
        owner="clinical-neuro-ai",
        endpoint="https://seizure-intelligence.internal.neuroengine",
        capabilities=["eeg-anomaly-detection", "risk-scoring", "multimodal-correlation"],
        compliance_tags=["hipaa", "clinical-review"],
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
