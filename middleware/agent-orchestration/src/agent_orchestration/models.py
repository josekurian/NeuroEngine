from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


AgentRunMode = Literal["dry_run", "execute"]


class AgentToolDefinition(BaseModel):
    key: str
    label: str
    tool_type: str
    description: str
    target: str
    enabled_by_default: bool = True
    request_schema: dict[str, Any] = Field(default_factory=dict)


class AgentProfile(BaseModel):
    key: str
    label: str
    description: str
    default_model: str
    instructions: str
    supported_tools: list[str] = Field(default_factory=list)
    recommended_workflows: list[str] = Field(default_factory=list)


class AgentRunRequest(BaseModel):
    agent_key: str
    objective: str
    dataset_id: str | None = None
    mode: AgentRunMode = "dry_run"
    model: str | None = None
    selected_tools: list[str] | None = None
    include_web_search: bool = False
    include_file_search: bool = False
    vector_store_ids: list[str] = Field(default_factory=list)
    include_remote_mcp: bool = False
    remote_mcp_servers: list[str] = Field(default_factory=list)
    background: bool = False


class AgentRunResult(BaseModel):
    run_id: str
    agent_key: str
    mode: AgentRunMode
    status: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    responses_payload: dict[str, Any]
    selected_tool_keys: list[str] = Field(default_factory=list)
    execution_notes: list[str] = Field(default_factory=list)
    output_text: str | None = None
    raw_response: dict[str, Any] | None = None


class TuningCapability(BaseModel):
    key: str
    label: str
    category: Literal[
        "model",
        "prompt",
        "retrieval",
        "tooling",
        "evaluation",
        "safety",
        "data",
        "operations",
    ]
    short_description: str
    recommended_neuroengine_use: str
    implementation_status: Literal["planned", "preview_ready", "requires_external_platform"]
    required_inputs: list[str] = Field(default_factory=list)
    safety_gates: list[str] = Field(default_factory=list)
    supported_agents: list[str] = Field(default_factory=list)


class TuningPlanRequest(BaseModel):
    tuning_keys: list[str] = Field(default_factory=list)
    dataset_id: str | None = None
    target_agent_key: str | None = None
    objective: str = "Prepare a governed NeuroEngine tuning plan."
    requested_by: str = "platform-operator"
    mode: AgentRunMode = "dry_run"


class TuningPlanResult(BaseModel):
    plan_id: str
    status: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    dataset_id: str | None = None
    target_agent_key: str | None = None
    selected_tunings: list[TuningCapability]
    ordered_steps: list[dict[str, Any]]
    required_evidence: list[str]
    safety_notes: list[str]
    responses_payload_preview: dict[str, Any]


class AgentCapabilityCatalog(BaseModel):
    agents: list[AgentProfile]
    tools: list[AgentToolDefinition]
    tuning_capabilities: list[TuningCapability] = Field(default_factory=list)
    hosted_tool_options: list[str]
    cloud_expansion_targets: list[str]
