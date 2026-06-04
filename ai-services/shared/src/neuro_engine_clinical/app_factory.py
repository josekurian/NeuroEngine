from fastapi import FastAPI

from neuro_engine_clinical.models import (
    CapabilityLane,
    CapabilityRequest,
    CapabilityResponse,
    ClinicalServiceDefinition,
)


def create_clinical_service_app(service: ClinicalServiceDefinition) -> FastAPI:
    app = FastAPI(
        title=service.name,
        version="0.1.0",
        summary=f"{service.name} clinical AI service",
    )

    @app.get("/health")
    async def health() -> dict[str, str | int]:
        return {"status": "ok", "service": service.key, "port": service.port}

    @app.get("/service-info", response_model=ClinicalServiceDefinition)
    async def service_info() -> ClinicalServiceDefinition:
        return service

    @app.get("/capabilities")
    async def capabilities() -> dict[str, CapabilityLane]:
        return {
            "development": CapabilityLane(lane="development", capabilities=service.development_capabilities),
            "testing": CapabilityLane(lane="testing", capabilities=service.testing_capabilities),
            "monitoring": CapabilityLane(lane="monitoring", capabilities=service.monitoring_focus),
        }

    @app.get("/workspace")
    async def workspace() -> dict[str, object]:
        return {
            "service": service.name,
            "tabs": service.tabs,
            "agents": service.primary_agents,
            "mcp_servers": service.mcp_servers,
            "interfaces": service.api_interfaces,
            "deployment_tier": service.deployment_tier,
            "monitoring_focus": service.monitoring_focus,
        }

    @app.post("/capabilities/development", response_model=CapabilityResponse)
    async def development(request: CapabilityRequest) -> CapabilityResponse:
        return CapabilityResponse(
            service_key=service.key,
            lane="development",
            summary=f"{service.name} development workflow queued for tenant {request.tenant_id}.",
            next_actions=service.development_capabilities[:2],
        )

    @app.post("/capabilities/testing", response_model=CapabilityResponse)
    async def testing(request: CapabilityRequest) -> CapabilityResponse:
        return CapabilityResponse(
            service_key=service.key,
            lane="testing",
            summary=f"{service.name} testing workflow queued for facility {request.facility_id}.",
            next_actions=service.testing_capabilities[:2],
        )

    @app.post("/capabilities/monitoring", response_model=CapabilityResponse)
    async def monitoring(request: CapabilityRequest) -> CapabilityResponse:
        return CapabilityResponse(
            service_key=service.key,
            lane="monitoring",
            summary=f"{service.name} monitoring workflow queued for tenant {request.tenant_id}.",
            next_actions=service.monitoring_focus[:2],
        )

    return app
