from pydantic import BaseModel, Field, HttpUrl


class ServiceRegistration(BaseModel):
    service_name: str = Field(..., description="Unique service identifier")
    service_type: str = Field(..., description="Platform category, such as ai-service or mcp-server")
    owner: str | None = Field(default=None, description="Owning team or domain")
    endpoint: HttpUrl
    capabilities: list[str] = Field(default_factory=list)
    compliance_tags: list[str] = Field(default_factory=list)


class RegistrySnapshot(BaseModel):
    services: list[ServiceRegistration]
