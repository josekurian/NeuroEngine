from fastapi import FastAPI

from openai_toolbox.models import (
    DocumentationArtifact,
    DocumentationReviewRequest,
    DocumentationReviewResult,
    McpJsonRpcRequest,
    McpToolCallRequest,
    RemoteMcpConnector,
    RemoteMcpConnectorRequest,
    ToolCatalog,
    ToolExecutionRequest,
    ToolExecutionResult,
    ToolResponsesRunRequest,
    ToolResponsesRunResult,
)
from openai_toolbox.service import OpenAIToolBoxService


store = OpenAIToolBoxService()

app = FastAPI(
    title="NeuroEngine OpenAI ToolBox Gateway",
    version="0.1.0",
    summary="OpenAI-compatible function-tool and MCP gateway for NeuroEngine healthcare AI tools",
)


@app.get("/health")
async def health() -> dict[str, str | int]:
    return store.health()


@app.get("/tools/catalog", response_model=ToolCatalog)
async def get_tool_catalog() -> ToolCatalog:
    return store.catalog()


@app.get("/tools/openai")
async def get_openai_tools() -> list[dict[str, object]]:
    return store.openai_tools()


@app.get("/tools/samples")
async def get_tool_samples() -> list[dict[str, object]]:
    return store.samples()


@app.get("/tools/executions", response_model=list[ToolExecutionResult])
async def list_tool_executions() -> list[ToolExecutionResult]:
    return store.list_executions()


@app.post("/tools/execute", response_model=ToolExecutionResult)
async def execute_tool(request: ToolExecutionRequest) -> ToolExecutionResult:
    return store.execute(request)


@app.get("/documentation/artifacts", response_model=list[DocumentationArtifact])
async def list_documentation_artifacts(dataset_id: str | None = None) -> list[DocumentationArtifact]:
    return store.list_documentation_artifacts(dataset_id)


@app.get("/documentation/reviews", response_model=list[DocumentationReviewResult])
async def list_documentation_reviews() -> list[DocumentationReviewResult]:
    return store.list_documentation_reviews()


@app.post("/documentation/reviews/preview", response_model=DocumentationReviewResult)
async def preview_documentation_review(request: DocumentationReviewRequest) -> DocumentationReviewResult:
    return store.preview_documentation_review(request)


@app.post("/documentation/reviews", response_model=DocumentationReviewResult)
async def create_documentation_review(request: DocumentationReviewRequest) -> DocumentationReviewResult:
    return store.create_documentation_review(request)


@app.get("/responses/runs", response_model=list[ToolResponsesRunResult])
async def list_responses_runs() -> list[ToolResponsesRunResult]:
    return store.list_responses_runs()


@app.post("/responses/preview", response_model=ToolResponsesRunResult)
async def preview_responses_run(request: ToolResponsesRunRequest) -> ToolResponsesRunResult:
    return store.preview_responses_run(request)


@app.post("/responses/runs", response_model=ToolResponsesRunResult)
async def create_responses_run(request: ToolResponsesRunRequest) -> ToolResponsesRunResult:
    return await store.create_responses_run(request)


@app.get("/mcp/connectors", response_model=list[RemoteMcpConnector])
async def list_remote_mcp_connectors() -> list[RemoteMcpConnector]:
    return store.list_remote_mcp_connectors()


@app.post("/mcp/connectors", response_model=RemoteMcpConnector)
async def create_remote_mcp_connector(request: RemoteMcpConnectorRequest) -> RemoteMcpConnector:
    return store.upsert_remote_mcp_connector(request)


@app.put("/mcp/connectors/{connector_key}", response_model=RemoteMcpConnector)
async def update_remote_mcp_connector(
    connector_key: str,
    request: RemoteMcpConnectorRequest,
) -> RemoteMcpConnector:
    return store.update_remote_mcp_connector(connector_key, request)


@app.delete("/mcp/connectors/{connector_key}")
async def delete_remote_mcp_connector(connector_key: str) -> dict[str, str]:
    return store.delete_remote_mcp_connector(connector_key)


@app.get("/mcp/manifest")
async def get_mcp_manifest() -> dict[str, object]:
    return store.mcp_manifest()


@app.get("/mcp/tools")
async def get_mcp_tools() -> dict[str, object]:
    return store.mcp_tools()


@app.post("/mcp/call")
async def call_mcp_tool(request: McpToolCallRequest) -> dict[str, object]:
    return store.mcp_call(request.name, request.arguments)


@app.post("/mcp/message")
async def post_mcp_message(request: McpJsonRpcRequest) -> dict[str, object]:
    return store.json_rpc(request.method, request.params, request.id)
