from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ToolDefinition(BaseModel):
    key: str
    label: str
    category: str
    description: str
    safety_boundary: str
    openai_tool: dict[str, Any]
    sample_arguments: dict[str, Any] = Field(default_factory=dict)


class ToolCatalog(BaseModel):
    service: str
    port: int
    tools: list[ToolDefinition]
    mcp: dict[str, str]
    mcp_connectors: list["RemoteMcpConnector"] = Field(default_factory=list)
    hosted_openai_tools: list[str]
    execution_policy: list[str]


class DocumentationArtifact(BaseModel):
    artifact_id: str
    dataset_id: str
    title: str
    artifact_type: Literal["license", "data_dictionary", "study_protocol", "schema", "readme"]
    source_uri: str
    summary: str
    text_sample: str
    vector_store_id: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class DocumentationReviewRequest(BaseModel):
    dataset_id: str
    artifact_ids: list[str] = Field(default_factory=list)
    review_focus: list[str] = Field(default_factory=lambda: ["license", "schema", "protocol", "quality"])
    include_file_search_payload: bool = True
    vector_store_ids: list[str] = Field(default_factory=list)
    requested_by: str = "platform-operator"


class DocumentationReviewResult(BaseModel):
    review_id: str
    dataset_id: str
    status: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    reviewed_artifacts: list[DocumentationArtifact]
    findings: list[dict[str, Any]]
    recommended_actions: list[str]
    human_review_required: bool
    responses_payload_preview: dict[str, Any] | None = None


class RemoteMcpConnector(BaseModel):
    key: str
    label: str
    category: str
    server_url: str
    description: str
    enabled: bool = True
    require_approval: Literal["always", "never"] = "always"
    allowed_tools: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    notes: str | None = None


class RemoteMcpConnectorRequest(BaseModel):
    key: str
    label: str
    category: str
    server_url: str
    description: str
    enabled: bool = True
    require_approval: Literal["always", "never"] = "always"
    allowed_tools: list[str] = Field(default_factory=list)
    notes: str | None = None


class ToolExecutionRequest(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    requested_by: str = "platform-operator"
    dry_run: bool = False


class ToolExecutionResult(BaseModel):
    execution_id: str
    tool_name: str
    status: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    result: dict[str, Any]
    safety_notes: list[str] = Field(default_factory=list)
    openai_function_call: dict[str, Any]


ToolResponsesRunMode = Literal["dry_run", "execute"]


class ToolResponsesRunRequest(BaseModel):
    objective: str
    selected_tools: list[str] = Field(default_factory=list)
    mode: ToolResponsesRunMode = "dry_run"
    model: str | None = None
    include_web_search: bool = False
    include_file_search: bool = False
    vector_store_ids: list[str] = Field(default_factory=list)
    include_remote_mcp: bool = False
    remote_mcp_servers: list[str] = Field(default_factory=list)
    remote_mcp_connector_keys: list[str] = Field(default_factory=list)
    background: bool = False
    safety_identifier: str | None = None


class ToolResponsesRunResult(BaseModel):
    run_id: str
    mode: ToolResponsesRunMode
    status: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    responses_payload: dict[str, Any]
    selected_tool_keys: list[str] = Field(default_factory=list)
    execution_notes: list[str] = Field(default_factory=list)
    output_text: str | None = None
    raw_response: dict[str, Any] | None = None


class McpToolCallRequest(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class McpJsonRpcRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: str | int | None = None
    method: str
    params: dict[str, Any] = Field(default_factory=dict)
