from fastapi import FastAPI

from agent_orchestration.models import (
    AgentCapabilityCatalog,
    AgentRunRequest,
    AgentRunResult,
    TuningCapability,
    TuningPlanRequest,
    TuningPlanResult,
)
from agent_orchestration.service import AgentOrchestrationService


store = AgentOrchestrationService()

app = FastAPI(
    title="NeuroEngine Agent Orchestration",
    version="0.1.0",
    summary="Responses API oriented agent orchestration layer for NeuroEngine workflows",
)


@app.get("/health")
async def health() -> dict[str, str | int]:
    return {"status": "ok", "service": "agent-orchestration", "port": 8067}


@app.get("/agents/catalog", response_model=AgentCapabilityCatalog)
async def get_agent_catalog() -> AgentCapabilityCatalog:
    return store.catalog()


@app.get("/agents/runs", response_model=list[AgentRunResult])
async def list_agent_runs() -> list[AgentRunResult]:
    return store.list_runs()


@app.get("/tunings/catalog", response_model=list[TuningCapability])
async def list_tuning_capabilities() -> list[TuningCapability]:
    return store.list_tunings()


@app.get("/tunings/plans", response_model=list[TuningPlanResult])
async def list_tuning_plans() -> list[TuningPlanResult]:
    return store.list_tuning_plans()


@app.post("/tunings/plans/preview", response_model=TuningPlanResult)
async def preview_tuning_plan(request: TuningPlanRequest) -> TuningPlanResult:
    return store.preview_tuning_plan(request)


@app.post("/tunings/plans", response_model=TuningPlanResult)
async def create_tuning_plan(request: TuningPlanRequest) -> TuningPlanResult:
    return store.create_tuning_plan(request)


@app.post("/agents/runs/preview", response_model=AgentRunResult)
async def preview_agent_run(request: AgentRunRequest) -> AgentRunResult:
    return store.preview_run(request)


@app.post("/agents/runs", response_model=AgentRunResult)
async def create_agent_run(request: AgentRunRequest) -> AgentRunResult:
    return await store.run(request)
