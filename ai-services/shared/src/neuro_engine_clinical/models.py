from pydantic import BaseModel, Field


class ClinicalServiceDefinition(BaseModel):
    key: str
    name: str
    port: int
    route_prefix: str
    description: str
    deployment_tier: str
    primary_modalities: list[str]
    primary_agents: list[str]
    mcp_servers: list[str]
    tabs: list[str]
    api_interfaces: list[str]
    development_capabilities: list[str]
    testing_capabilities: list[str]
    monitoring_focus: list[str]


class CapabilityLane(BaseModel):
    lane: str
    capabilities: list[str]
    status: str = "ready"


class CapabilityRequest(BaseModel):
    tenant_id: str = "sandbox-hospital"
    facility_id: str = "main-campus"
    patient_id: str | None = None
    payload: dict[str, str | int | float | bool | None] = Field(default_factory=dict)


class CapabilityResponse(BaseModel):
    service_key: str
    lane: str
    summary: str
    next_actions: list[str]
