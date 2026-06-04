import json
import os
from pathlib import Path
from urllib.parse import urlencode

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel

from agent_orchestration.main import app as agent_orchestration_app
from neuro_gateway.catalog import SERVICE_CATALOG, GatewayServiceCatalogEntry
from fatigue_ai_service.main import app as fatigue_ai_app
from multimodal_ai_service.main import app as multimodal_ai_app
from neuro_phenotyping_service.main import app as neuro_phenotyping_app
from neuro_wellness_service.main import app as neuro_wellness_app
from openai_toolbox.main import app as openai_toolbox_app
from pediatric_biomarker_service.main import app as pediatric_biomarker_app
from seizure_intelligence_service.main import app as seizure_intelligence_app
from semantic_preparation.main import app as semantic_preparation_app
from sleep_analytics_service.main import app as sleep_analytics_app
from tuning_registry.main import app as tuning_registry_app
from wearable_mcp.main import app as wearable_mcp_app

app = FastAPI(
    title="NeuroEngine API Gateway",
    version="0.1.0",
    summary="Hospital-facing API gateway for NeuroEngine clinical services",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8051",
        "http://127.0.0.1:8051",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AdminSignInRequest(BaseModel):
    username: str
    password: str


ROOT = Path(__file__).resolve().parents[4]
LOCAL_SERVICE_APPS = {
    "fatigue-ai": fatigue_ai_app,
    "multimodal-intelligence": multimodal_ai_app,
    "neuro-phenotyping": neuro_phenotyping_app,
    "neuro-wellness": neuro_wellness_app,
    "pediatric-biomarkers": pediatric_biomarker_app,
    "seizure-intelligence": seizure_intelligence_app,
    "sleep-analytics": sleep_analytics_app,
}
LOCAL_MCP_APPS = {
    "wearable-mcp": wearable_mcp_app,
}
LOCAL_MIDDLEWARE_APPS = {
    "agent-orchestration": agent_orchestration_app,
    "openai-toolbox": openai_toolbox_app,
    "semantic-preparation": semantic_preparation_app,
    "tuning-registry": tuning_registry_app,
}
SERVICE_SAMPLE_DEFINITIONS: dict[str, list[dict[str, str]]] = {
    "neuro-wellness": [
        {
            "name": "intake-elevated",
            "label": "Elevated intake triage",
            "path": "tests/fixtures/neuro-wellness/intake-elevated.json",
            "endpoint": "/sessions/intake",
            "method": "POST",
        },
        {
            "name": "recommendation-stable",
            "label": "Stable recommendation preview",
            "path": "tests/fixtures/neuro-wellness/recommendation-stable.json",
            "endpoint": "/recommendations/preview",
            "method": "POST",
        },
        {
            "name": "testing-full-run",
            "label": "Full independent testing run",
            "path": "tests/fixtures/neuro-wellness/testing-full-run.json",
            "endpoint": "/testing/run",
            "method": "POST",
        },
    ],
    "seizure-intelligence": [
        {
            "name": "triage-high-risk",
            "label": "High-risk seizure triage",
            "path": "tests/fixtures/seizure-intelligence/triage-high-risk.json",
            "endpoint": "/cases/triage",
            "method": "POST",
        },
        {
            "name": "review-watch-case",
            "label": "Watch-lane event review",
            "path": "tests/fixtures/seizure-intelligence/review-watch-case.json",
            "endpoint": "/cases/review",
            "method": "POST",
        },
        {
            "name": "testing-full-run",
            "label": "Full independent testing run",
            "path": "tests/fixtures/seizure-intelligence/testing-full-run.json",
            "endpoint": "/testing/run",
            "method": "POST",
        },
    ],
}
WEARABLE_SAMPLE_DEFINITIONS: list[dict[str, str]] = [
    {
        "vendor_key": "apple-healthkit",
        "label": "Apple HealthKit sleep and heart rate",
        "path": "tests/fixtures/wearables/apple-healthkit-sleep.json",
    },
    {
        "vendor_key": "health-connect",
        "label": "Health Connect sleep and SpO2",
        "path": "tests/fixtures/wearables/health-connect-sleep-spo2.json",
    },
    {
        "vendor_key": "garmin",
        "label": "Garmin recovery and HRV",
        "path": "tests/fixtures/wearables/garmin-recovery.json",
    },
    {
        "vendor_key": "whoop",
        "label": "WHOOP recovery and respiration",
        "path": "tests/fixtures/wearables/whoop-recovery.json",
    },
]


def _get_service(service_key: str) -> GatewayServiceCatalogEntry:
    for service in SERVICE_CATALOG:
        if service.key == service_key:
            return service
    raise HTTPException(status_code=404, detail="service not found")


async def _fetch_service_payload(service_key: str, path: str) -> object | None:
    local_app = LOCAL_SERVICE_APPS.get(service_key)
    if local_app is not None:
        transport = httpx.ASGITransport(app=local_app)
        async with httpx.AsyncClient(transport=transport, base_url="http://local-service") as client:
            response = await client.get(path)
    else:
        service = _get_service(service_key)
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{service.service_url}{path}")

    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json()


async def _post_service_payload(service_key: str, path: str, payload: dict[str, object]) -> object:
    local_app = LOCAL_SERVICE_APPS.get(service_key)
    if local_app is not None:
        transport = httpx.ASGITransport(app=local_app)
        async with httpx.AsyncClient(transport=transport, base_url="http://local-service") as client:
            response = await client.post(path, json=payload)
    else:
        service = _get_service(service_key)
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(f"{service.service_url}{path}", json=payload)

    response.raise_for_status()
    return response.json()


async def _fetch_mcp_payload(server_key: str, path: str) -> object:
    local_app = LOCAL_MCP_APPS[server_key]
    transport = httpx.ASGITransport(app=local_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://local-mcp") as client:
        response = await client.get(path)
    response.raise_for_status()
    return response.json()


async def _post_mcp_payload(server_key: str, path: str, payload: dict[str, object]) -> object:
    local_app = LOCAL_MCP_APPS[server_key]
    transport = httpx.ASGITransport(app=local_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://local-mcp") as client:
        response = await client.post(path, json=payload)
    response.raise_for_status()
    return response.json()


async def _fetch_middleware_payload(service_key: str, path: str) -> object:
    local_app = LOCAL_MIDDLEWARE_APPS[service_key]
    transport = httpx.ASGITransport(app=local_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://local-middleware") as client:
        response = await client.get(path)
    response.raise_for_status()
    return response.json()


async def _post_middleware_payload(service_key: str, path: str, payload: dict[str, object]) -> object:
    local_app = LOCAL_MIDDLEWARE_APPS[service_key]
    transport = httpx.ASGITransport(app=local_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://local-middleware") as client:
        response = await client.post(path, json=payload)
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise HTTPException(status_code=response.status_code, detail=detail)
    return response.json()


async def _put_middleware_payload(service_key: str, path: str, payload: dict[str, object]) -> object:
    local_app = LOCAL_MIDDLEWARE_APPS[service_key]
    transport = httpx.ASGITransport(app=local_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://local-middleware") as client:
        response = await client.put(path, json=payload)
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise HTTPException(status_code=response.status_code, detail=detail)
    return response.json()


def _query_path(path: str, params: dict[str, str | None]) -> str:
    query = urlencode({key: value for key, value in params.items() if value})
    return f"{path}?{query}" if query else path


@app.get("/health")
async def health() -> dict[str, str | int]:
    return {"status": "ok", "service": "api-gateway", "port": 8052}


def _admin_sign_in_response(request: AdminSignInRequest) -> dict[str, object]:
    admin_username = os.getenv("NEUROENGINE_ADMIN_USERNAME", "admin")
    admin_password = os.getenv("NEUROENGINE_ADMIN_PASSWORD", "Welcome12345")
    if request.username != admin_username or request.password != admin_password:
        raise HTTPException(status_code=401, detail="invalid admin credentials")
    return {
        "access_token": "local-admin-token",
        "token_type": "bearer",
        "user": {
            "username": admin_username,
            "role": "administrator",
            "tenant_id": "local-development",
        },
    }


@app.post("/api/auth/admin/sign-in")
async def admin_sign_in(request: AdminSignInRequest) -> dict[str, object]:
    return _admin_sign_in_response(request)


@app.post("/api/admin/sign-in")
async def admin_sign_in_alias(request: AdminSignInRequest) -> dict[str, object]:
    return _admin_sign_in_response(request)


@app.post("/api/auth/login")
async def admin_login_alias(request: AdminSignInRequest) -> dict[str, object]:
    return _admin_sign_in_response(request)


@app.get("/api/catalog", response_model=list[GatewayServiceCatalogEntry])
async def get_catalog() -> list[GatewayServiceCatalogEntry]:
    return SERVICE_CATALOG


@app.get("/api/catalog/{service_key}", response_model=GatewayServiceCatalogEntry)
async def get_catalog_entry(service_key: str) -> GatewayServiceCatalogEntry:
    return _get_service(service_key)


@app.get("/api/interfaces")
async def get_interfaces() -> dict[str, object]:
    return {
        "gateway_port": 8052,
        "interfaces": {
            "rest": "/api/services/*",
            "graphql": "/api/graphql",
            "websocket": "/api/ws/*",
            "mcp": "/api/mcp/*",
        },
        "control_plane": ["tenant-context", "facility-context", "auth", "audit", "rate-controls"],
    }


@app.get("/api/lanes/{lane}")
async def get_lane_summary(lane: str) -> dict[str, object]:
    lane_fields = {
        "development": "development_capabilities",
        "testing": "testing_capabilities",
        "monitoring": "monitoring_capabilities",
    }
    if lane not in lane_fields:
        raise HTTPException(status_code=404, detail="lane not found")

    field_name = lane_fields[lane]
    return {
        "lane": lane,
        "services": [
            {
                "service_key": service.key,
                "service_name": service.label,
                "capabilities": getattr(service, field_name),
            }
            for service in SERVICE_CATALOG
        ],
    }


@app.get("/api/gateway/routes")
async def get_gateway_routes() -> list[dict[str, str]]:
    routes: list[dict[str, str]] = []
    for service in SERVICE_CATALOG:
        routes.extend(
            [
                {
                    "path": f"/api/v1/services/{service.key}/development",
                    "method": "POST",
                    "upstream": f"{service.service_url}/capabilities/development",
                    "purpose": "Development capability orchestration",
                },
                {
                    "path": f"/api/v1/services/{service.key}/testing",
                    "method": "POST",
                    "upstream": f"{service.service_url}/capabilities/testing",
                    "purpose": "Testing capability orchestration",
                },
                {
                    "path": f"/api/v1/services/{service.key}/monitoring",
                    "method": "POST",
                    "upstream": f"{service.service_url}/capabilities/monitoring",
                    "purpose": "Monitoring capability orchestration",
                },
            ]
        )
    return routes


@app.get("/api/services/{service_key}")
async def get_service(service_key: str) -> dict[str, object]:
    service = _get_service(service_key)
    return {
        "service": service,
        "workspace_url": f"/services/{service_key}",
        "health_url": f"{service.service_url}/health",
        "info_url": f"{service.service_url}/service-info",
        "development_url": f"{service.service_url}/capabilities/development",
        "testing_url": f"{service.service_url}/capabilities/testing",
        "monitoring_url": f"{service.service_url}/capabilities/monitoring",
    }


@app.get("/api/runtime/{service_key}")
async def get_runtime(service_key: str) -> dict[str, object]:
    service = _get_service(service_key)
    health = await _fetch_service_payload(service_key, "/health")
    info = await _fetch_service_payload(service_key, "/service-info")
    workspace = await _fetch_service_payload(service_key, "/workspace")
    testing_steps = await _fetch_service_payload(service_key, "/testing/steps")
    monitoring_summary = await _fetch_service_payload(service_key, "/monitoring/summary")
    capabilities = await _fetch_service_payload(service_key, "/capabilities")
    return {
        "catalog": service.model_dump(),
        "health": health,
        "service_info": info,
        "workspace": workspace,
        "capabilities": capabilities,
        "testing_steps": testing_steps or [],
        "monitoring_summary": monitoring_summary,
    }


@app.get("/api/runtime/{service_key}/samples")
async def get_runtime_samples(service_key: str) -> list[dict[str, object]]:
    _get_service(service_key)
    samples = []
    for definition in SERVICE_SAMPLE_DEFINITIONS.get(service_key, []):
        payload = json.loads((ROOT / definition["path"]).read_text())
        samples.append(
            {
                "name": definition["name"],
                "label": definition["label"],
                "endpoint": definition["endpoint"],
                "method": definition["method"],
                "payload": payload,
            }
        )
    return samples


@app.post("/api/runtime/{service_key}/samples/{sample_name}/run")
async def run_runtime_sample(service_key: str, sample_name: str) -> dict[str, object]:
    _get_service(service_key)
    definition = next(
        (item for item in SERVICE_SAMPLE_DEFINITIONS.get(service_key, []) if item["name"] == sample_name),
        None,
    )
    if definition is None:
        raise HTTPException(status_code=404, detail="sample not found")

    payload = json.loads((ROOT / definition["path"]).read_text())
    result = await _post_service_payload(service_key, definition["endpoint"], payload)
    return {
        "service_key": service_key,
        "sample_name": sample_name,
        "label": definition["label"],
        "endpoint": definition["endpoint"],
        "result": result,
    }


@app.get("/api/wearables/adapters")
async def get_wearable_adapters() -> dict[str, object]:
    adapters = await _fetch_mcp_payload("wearable-mcp", "/adapters")
    return {"server": "wearable-mcp", "adapters": adapters}


@app.get("/api/wearables/samples")
async def get_wearable_samples() -> list[dict[str, object]]:
    return [
        {
            "vendor_key": definition["vendor_key"],
            "label": definition["label"],
            "payload": json.loads((ROOT / definition["path"]).read_text()),
        }
        for definition in WEARABLE_SAMPLE_DEFINITIONS
    ]


@app.post("/api/wearables/samples/{vendor_key}/ingest/{service_key}")
async def run_wearable_ingest_sample(vendor_key: str, service_key: str) -> dict[str, object]:
    _get_service(service_key)
    definition = next((item for item in WEARABLE_SAMPLE_DEFINITIONS if item["vendor_key"] == vendor_key), None)
    if definition is None:
        raise HTTPException(status_code=404, detail="wearable sample not found")

    vendor_profile_map = {
        "apple-healthkit": "apple-healthkit",
        "health-connect": "health-connect",
        "garmin": "garmin",
        "whoop": "whoop",
    }
    payload = json.loads((ROOT / definition["path"]).read_text())
    normalized = await _post_mcp_payload(
        "wearable-mcp",
        f"/normalize/{vendor_key}",
        {
            "payload": payload,
            "profile": {
                "vendor": vendor_profile_map[vendor_key],
                "account_id": f"{vendor_key}-account",
                "patient_id": "patient-wearable-001",
                "tenant_id": "sandbox-hospital",
                "facility_id": "main-campus",
                "scopes": ["sleep", "heart_rate", "recovery"],
                "connected_at": "2026-05-28T00:00:00Z",
            },
        },
    )
    ingest_result = await _post_service_payload(
        service_key,
        "/wearables/ingest",
        normalized["records"],
    )
    return {
        "service_key": service_key,
        "vendor_key": vendor_key,
        "label": definition["label"],
        "normalized_record_count": len(normalized["records"]),
        "ingest_result": ingest_result,
    }


@app.get("/api/data-preparation/datasets")
async def get_semantic_preparation_datasets() -> object:
    return await _fetch_middleware_payload("semantic-preparation", "/datasets")


@app.get("/api/data-preparation/activities")
async def get_semantic_preparation_activities() -> object:
    return await _fetch_middleware_payload("semantic-preparation", "/pipeline/activities")


@app.get("/api/data-preparation/runs")
async def get_semantic_preparation_runs() -> object:
    return await _fetch_middleware_payload("semantic-preparation", "/pipeline/runs")


@app.post("/api/data-preparation/runs")
async def create_semantic_preparation_run(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("semantic-preparation", "/pipeline/runs", payload)


@app.post("/api/data-preparation/runs/preview")
async def preview_semantic_preparation_run(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("semantic-preparation", "/pipeline/runs/preview", payload)


@app.get("/api/data-preparation/datasets/{dataset_id}/entity-summary")
async def get_semantic_preparation_entity_summary(dataset_id: str) -> object:
    return await _fetch_middleware_payload("semantic-preparation", f"/datasets/{dataset_id}/entity-summary")


@app.get("/api/data-preparation/datasets/{dataset_id}/ontology-suggestions")
async def get_semantic_preparation_ontology_suggestions(dataset_id: str) -> object:
    return await _fetch_middleware_payload("semantic-preparation", f"/datasets/{dataset_id}/ontology-suggestions")


@app.get("/api/data-preparation/datasets/{dataset_id}/intake-readiness")
async def get_semantic_preparation_intake_readiness(dataset_id: str) -> object:
    return await _fetch_middleware_payload("semantic-preparation", f"/datasets/{dataset_id}/intake-readiness")


@app.get("/api/data-preparation/intake/jobs")
async def get_semantic_preparation_intake_jobs() -> object:
    return await _fetch_middleware_payload("semantic-preparation", "/intake/jobs")


@app.post("/api/data-preparation/intake/jobs")
async def create_semantic_preparation_intake_job(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("semantic-preparation", "/intake/jobs", payload)


@app.post("/api/data-preparation/intake/jobs/{intake_id}/review")
async def review_semantic_preparation_intake_job(intake_id: str, payload: dict[str, object]) -> object:
    return await _post_middleware_payload("semantic-preparation", f"/intake/jobs/{intake_id}/review", payload)


@app.get("/api/data-preparation/profiling/reports")
async def get_semantic_preparation_profiling_reports() -> object:
    return await _fetch_middleware_payload("semantic-preparation", "/profiling/reports")


@app.post("/api/data-preparation/profiling/reports")
async def create_semantic_preparation_profiling_report(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("semantic-preparation", "/profiling/reports", payload)


@app.get("/api/data-preparation/classification/reports")
async def get_semantic_preparation_classification_reports() -> object:
    return await _fetch_middleware_payload("semantic-preparation", "/classification/reports")


@app.post("/api/data-preparation/classification/reports")
async def create_semantic_preparation_classification_report(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("semantic-preparation", "/classification/reports", payload)


@app.get("/api/data-preparation/entity-resolution/reports")
async def get_semantic_preparation_entity_resolution_reports() -> object:
    return await _fetch_middleware_payload("semantic-preparation", "/entity-resolution/reports")


@app.post("/api/data-preparation/entity-resolution/reports")
async def create_semantic_preparation_entity_resolution_report(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("semantic-preparation", "/entity-resolution/reports", payload)


@app.get("/api/data-preparation/labeling/reports")
async def get_semantic_preparation_labeling_reports() -> object:
    return await _fetch_middleware_payload("semantic-preparation", "/labeling/reports")


@app.post("/api/data-preparation/labeling/reports")
async def create_semantic_preparation_labeling_report(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("semantic-preparation", "/labeling/reports", payload)


@app.get("/api/data-preparation/runs/{run_id}/canonical-bundle")
async def get_semantic_preparation_canonical_bundle(run_id: str) -> object:
    return await _fetch_middleware_payload("semantic-preparation", f"/pipeline/runs/{run_id}/canonical-bundle")


@app.get("/api/data-preparation/runs/{run_id}/audit")
async def get_semantic_preparation_run_audit(run_id: str) -> object:
    return await _fetch_middleware_payload("semantic-preparation", f"/pipeline/runs/{run_id}/audit")


@app.post("/api/data-preparation/runs/{run_id}/activities/{activity_key}/verify-input")
async def verify_semantic_preparation_input(run_id: str, activity_key: str, payload: dict[str, object]) -> object:
    return await _post_middleware_payload(
        "semantic-preparation",
        f"/pipeline/runs/{run_id}/activities/{activity_key}/verify-input",
        payload,
    )


@app.post("/api/data-preparation/runs/{run_id}/activities/{activity_key}/verify-output")
async def verify_semantic_preparation_output(run_id: str, activity_key: str, payload: dict[str, object]) -> object:
    return await _post_middleware_payload(
        "semantic-preparation",
        f"/pipeline/runs/{run_id}/activities/{activity_key}/verify-output",
        payload,
    )


@app.get("/api/ai-agents/catalog")
async def get_ai_agent_catalog() -> object:
    return await _fetch_middleware_payload("agent-orchestration", "/agents/catalog")


@app.get("/api/ai-agents/runs")
async def get_ai_agent_runs() -> object:
    return await _fetch_middleware_payload("agent-orchestration", "/agents/runs")


@app.post("/api/ai-agents/runs/preview")
async def preview_ai_agent_run(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("agent-orchestration", "/agents/runs/preview", payload)


@app.post("/api/ai-agents/runs")
async def create_ai_agent_run(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("agent-orchestration", "/agents/runs", payload)


@app.get("/api/ai-tunings/catalog")
async def get_ai_tuning_catalog() -> object:
    return await _fetch_middleware_payload("agent-orchestration", "/tunings/catalog")


@app.get("/api/ai-tunings/plans")
async def get_ai_tuning_plans() -> object:
    return await _fetch_middleware_payload("agent-orchestration", "/tunings/plans")


@app.post("/api/ai-tunings/plans/preview")
async def preview_ai_tuning_plan(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("agent-orchestration", "/tunings/plans/preview", payload)


@app.post("/api/ai-tunings/plans")
async def create_ai_tuning_plan(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("agent-orchestration", "/tunings/plans", payload)


@app.get("/api/ai-tunings/registry")
async def get_ai_tuning_registry(
    tuning_type: str | None = None,
    dataset_id: str | None = None,
    owner: str | None = None,
    source_flow: str | None = None,
) -> object:
    return await _fetch_middleware_payload(
        "tuning-registry",
        _query_path(
            "/records",
            {
                "tuning_type": tuning_type,
                "dataset_id": dataset_id,
                "owner": owner,
                "source_flow": source_flow,
            },
        ),
    )


@app.get("/api/ai-tunings/registry/summary")
async def get_ai_tuning_registry_summary() -> object:
    return await _fetch_middleware_payload("tuning-registry", "/records/summary")


@app.get("/api/ai-tunings/registry/{record_id}")
async def get_ai_tuning_registry_record(record_id: str) -> object:
    return await _fetch_middleware_payload("tuning-registry", f"/records/{record_id}")


@app.post("/api/ai-tunings/registry")
async def create_ai_tuning_registry_record(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("tuning-registry", "/records", payload)


@app.put("/api/ai-tunings/registry/{record_id}")
async def update_ai_tuning_registry_record(record_id: str, payload: dict[str, object]) -> object:
    return await _put_middleware_payload("tuning-registry", f"/records/{record_id}", payload)


@app.post("/api/ai-tunings/registry/{record_id}/review")
async def review_ai_tuning_registry_record(record_id: str, payload: dict[str, object]) -> object:
    return await _post_middleware_payload("tuning-registry", f"/records/{record_id}/review", payload)


@app.post("/api/ai-tunings/registry/{record_id}/promotion")
async def promote_ai_tuning_registry_record(record_id: str, payload: dict[str, object]) -> object:
    return await _post_middleware_payload("tuning-registry", f"/records/{record_id}/promotion", payload)


@app.get("/api/openai-toolbox/catalog")
async def get_openai_toolbox_catalog() -> object:
    return await _fetch_middleware_payload("openai-toolbox", "/tools/catalog")


@app.get("/api/openai-toolbox/openai-tools")
async def get_openai_toolbox_openai_tools() -> object:
    return await _fetch_middleware_payload("openai-toolbox", "/tools/openai")


@app.get("/api/openai-toolbox/samples")
async def get_openai_toolbox_samples() -> object:
    return await _fetch_middleware_payload("openai-toolbox", "/tools/samples")


@app.get("/api/openai-toolbox/executions")
async def get_openai_toolbox_executions() -> object:
    return await _fetch_middleware_payload("openai-toolbox", "/tools/executions")


@app.post("/api/openai-toolbox/execute")
async def execute_openai_toolbox_tool(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("openai-toolbox", "/tools/execute", payload)


@app.get("/api/openai-toolbox/documentation/artifacts")
async def get_openai_toolbox_documentation_artifacts(dataset_id: str | None = None) -> object:
    path = "/documentation/artifacts"
    if dataset_id:
        path = f"{path}?dataset_id={dataset_id}"
    return await _fetch_middleware_payload("openai-toolbox", path)


@app.get("/api/openai-toolbox/documentation/reviews")
async def get_openai_toolbox_documentation_reviews() -> object:
    return await _fetch_middleware_payload("openai-toolbox", "/documentation/reviews")


@app.post("/api/openai-toolbox/documentation/reviews/preview")
async def preview_openai_toolbox_documentation_review(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("openai-toolbox", "/documentation/reviews/preview", payload)


@app.post("/api/openai-toolbox/documentation/reviews")
async def create_openai_toolbox_documentation_review(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("openai-toolbox", "/documentation/reviews", payload)


@app.get("/api/openai-toolbox/responses/runs")
async def get_openai_toolbox_responses_runs() -> object:
    return await _fetch_middleware_payload("openai-toolbox", "/responses/runs")


@app.post("/api/openai-toolbox/responses/preview")
async def preview_openai_toolbox_responses_run(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("openai-toolbox", "/responses/preview", payload)


@app.post("/api/openai-toolbox/responses/runs")
async def create_openai_toolbox_responses_run(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("openai-toolbox", "/responses/runs", payload)


@app.get("/api/openai-toolbox/mcp/connectors")
async def get_openai_toolbox_mcp_connectors() -> object:
    return await _fetch_middleware_payload("openai-toolbox", "/mcp/connectors")


@app.post("/api/openai-toolbox/mcp/connectors")
async def create_openai_toolbox_mcp_connector(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("openai-toolbox", "/mcp/connectors", payload)


@app.put("/api/openai-toolbox/mcp/connectors/{connector_key}")
async def update_openai_toolbox_mcp_connector(connector_key: str, payload: dict[str, object]) -> object:
    local_app = LOCAL_MIDDLEWARE_APPS["openai-toolbox"]
    transport = httpx.ASGITransport(app=local_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://local-middleware") as client:
        response = await client.put(f"/mcp/connectors/{connector_key}", json=payload)
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise HTTPException(status_code=response.status_code, detail=detail)
    return response.json()


@app.delete("/api/openai-toolbox/mcp/connectors/{connector_key}")
async def delete_openai_toolbox_mcp_connector(connector_key: str) -> object:
    local_app = LOCAL_MIDDLEWARE_APPS["openai-toolbox"]
    transport = httpx.ASGITransport(app=local_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://local-middleware") as client:
        response = await client.delete(f"/mcp/connectors/{connector_key}")
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise HTTPException(status_code=response.status_code, detail=detail)
    return response.json()


@app.get("/api/openai-toolbox/mcp/manifest")
async def get_openai_toolbox_mcp_manifest() -> object:
    return await _fetch_middleware_payload("openai-toolbox", "/mcp/manifest")


@app.get("/api/openai-toolbox/mcp/tools")
async def get_openai_toolbox_mcp_tools() -> object:
    return await _fetch_middleware_payload("openai-toolbox", "/mcp/tools")


@app.post("/api/openai-toolbox/mcp/call")
async def call_openai_toolbox_mcp_tool(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("openai-toolbox", "/mcp/call", payload)


@app.post("/api/openai-toolbox/mcp/message")
async def post_openai_toolbox_mcp_message(payload: dict[str, object]) -> object:
    return await _post_middleware_payload("openai-toolbox", "/mcp/message", payload)


OPENAPI_TAGS: list[dict[str, str]] = [
    {"name": "Health", "description": "Gateway health and local runtime availability checks."},
    {"name": "Authentication", "description": "Local administrator sign-in aliases used by the setup UI."},
    {"name": "Catalog", "description": "Clinical AI service catalog, capability lanes, and gateway route discovery."},
    {"name": "Runtime Samples", "description": "Service runtime inspection and executable seeded sample requests."},
    {"name": "Wearables", "description": "Wearable adapter discovery and normalized sample ingestion."},
    {"name": "Data Preparation", "description": "Public healthcare dataset registry and semantic preparation pipeline APIs."},
    {"name": "Data Intake", "description": "Governed public dataset intake readiness, job creation, and human review APIs."},
    {"name": "Data Profiling", "description": "Dataset profiling, quality scoring, and deterministic validation report APIs."},
    {"name": "Semantic Classification", "description": "Source-code to canonical-code mapping and ontology optimization APIs."},
    {"name": "Entity Resolution", "description": "Canonical entity linkage, harmonization, and bundle-readiness APIs."},
    {"name": "Human Review", "description": "Human-in-the-loop input and output review endpoints for pipeline activities."},
    {
        "name": "AI Agent Orchestration",
        "description": "Responses API oriented agent catalog, dry-run previews, run history, and future live execution controls.",
    },
    {
        "name": "AI Tuning",
        "description": "Governed AI tuning capability catalog, tuning registry records, and dry-run tuning plan previews.",
    },
    {
        "name": "OpenAI ToolBox",
        "description": "OpenAI-compatible function tools, local execution previews, and MCP bridge endpoints.",
    },
]


OPENAPI_DETAILS: dict[tuple[str, str], dict[str, object]] = {
    ("/health", "get"): {
        "tags": ["Health"],
        "summary": "Check API gateway health",
        "description": "Returns the local API gateway health status and listening port.",
        "responses": {
            "healthy": {"value": {"status": "ok", "service": "api-gateway", "port": 8052}},
        },
    },
    ("/api/auth/admin/sign-in", "post"): {
        "tags": ["Authentication"],
        "summary": "Sign in local administrator",
        "description": "Authenticates the seeded local administrator account for the first setup pass.",
        "requests": {
            "default_admin": {"value": {"username": "admin", "password": "********"}},
            "env_configured_admin": {"value": {"username": "admin", "password": "********"}},
        },
        "responses": {
            "signed_in": {
                "value": {
                    "access_token": "local-admin-token",
                    "token_type": "bearer",
                    "user": {"username": "admin", "role": "administrator", "tenant_id": "local-development"},
                }
            },
            "invalid": {"value": {"detail": "invalid admin credentials"}},
        },
    },
    ("/api/admin/sign-in", "post"): {
        "tags": ["Authentication"],
        "summary": "Sign in local administrator alias",
        "description": "Compatibility alias for local administrator sign-in.",
        "requests": {
            "default_admin": {"value": {"username": "admin", "password": "********"}},
            "wrong_password": {"value": {"username": "admin", "password": "********"}},
        },
        "responses": {
            "signed_in": {"value": {"access_token": "local-admin-token", "token_type": "bearer"}},
            "invalid": {"value": {"detail": "invalid admin credentials"}},
        },
    },
    ("/api/auth/login", "post"): {
        "tags": ["Authentication"],
        "summary": "Sign in local administrator login alias",
        "description": "Login alias used by clients that expect `/api/auth/login`.",
        "requests": {
            "default_admin": {"value": {"username": "admin", "password": "********"}},
            "custom_admin": {"value": {"username": "admin", "password": "********"}},
        },
        "responses": {
            "signed_in": {"value": {"access_token": "local-admin-token", "token_type": "bearer"}},
        },
    },
    ("/api/catalog", "get"): {
        "tags": ["Catalog"],
        "summary": "List AI clinical service catalog",
        "description": "Returns all registered AI clinical services with ports, routes, API interfaces, MCP servers, and capability lanes.",
        "responses": {
            "catalog": {
                "value": [
                    {
                        "key": "neuro-wellness",
                        "label": "Neuro Wellness",
                        "port": 8071,
                        "route": "/api/runtime/neuro-wellness",
                        "deployment_tier": "clinical-ai-service",
                    }
                ]
            }
        },
    },
    ("/api/catalog/{service_key}", "get"): {
        "tags": ["Catalog"],
        "summary": "Get one service catalog entry",
        "description": "Returns catalog metadata for one service. Common service keys include `neuro-wellness`, `seizure-intelligence`, and `sleep-analytics`.",
        "responses": {
            "neuro_wellness": {"value": {"key": "neuro-wellness", "label": "Neuro Wellness", "route": "/api/runtime/neuro-wellness"}},
            "missing": {"value": {"detail": "service not found"}},
        },
    },
    ("/api/interfaces", "get"): {
        "tags": ["Catalog"],
        "summary": "List gateway interface families",
        "description": "Returns available interface surfaces such as REST, GraphQL, websocket, and MCP.",
        "responses": {
            "interfaces": {
                "value": {
                    "gateway_port": 8052,
                    "interfaces": {"rest": "/api/services/*", "graphql": "/api/graphql", "mcp": "/api/mcp/*"},
                    "control_plane": ["tenant-context", "facility-context", "auth", "audit", "rate-controls"],
                }
            }
        },
    },
    ("/api/lanes/{lane}", "get"): {
        "tags": ["Catalog"],
        "summary": "List services by capability lane",
        "description": "Returns development, testing, or monitoring capabilities for every registered clinical AI service.",
        "responses": {
            "development": {"value": {"lane": "development", "services": [{"service_key": "neuro-wellness", "capabilities": ["workspace", "fixtures"]}]}},
            "invalid_lane": {"value": {"detail": "lane not found"}},
        },
    },
    ("/api/gateway/routes", "get"): {
        "tags": ["Catalog"],
        "summary": "List generated gateway route contracts",
        "description": "Returns planned service orchestration routes for development, testing, and monitoring capability execution.",
        "responses": {
            "routes": {"value": [{"path": "/api/v1/services/neuro-wellness/testing", "method": "POST", "purpose": "Testing capability orchestration"}]},
        },
    },
    ("/api/services/{service_key}", "get"): {
        "tags": ["Catalog"],
        "summary": "Get service workspace URLs",
        "description": "Returns URLs and upstream endpoints for one service workspace, health check, info, and capability surfaces.",
        "responses": {
            "service": {"value": {"workspace_url": "/services/neuro-wellness", "health_url": "http://localhost:8071/health"}},
        },
    },
    ("/api/runtime/{service_key}", "get"): {
        "tags": ["Runtime Samples"],
        "summary": "Inspect one service runtime",
        "description": "Returns health, service info, workspace metadata, testing steps, monitoring summary, and capabilities for one AI service.",
        "responses": {
            "runtime": {
                "value": {
                    "catalog": {"key": "neuro-wellness", "label": "Neuro Wellness"},
                    "health": {"status": "ok", "service": "neuro-wellness"},
                    "testing_steps": [{"key": "sample-run", "name": "Run seeded sample"}],
                }
            }
        },
    },
    ("/api/runtime/{service_key}/samples", "get"): {
        "tags": ["Runtime Samples"],
        "summary": "List executable service samples",
        "description": "Returns seeded request payloads for supported runtime services.",
        "responses": {
            "neuro_wellness_samples": {"value": [{"name": "intake-elevated", "label": "Elevated intake triage", "method": "POST"}]},
            "seizure_samples": {"value": [{"name": "triage-high-risk", "label": "High-risk seizure triage", "method": "POST"}]},
        },
    },
    ("/api/runtime/{service_key}/samples/{sample_name}/run", "post"): {
        "tags": ["Runtime Samples"],
        "summary": "Run one executable service sample",
        "description": "Loads a fixture payload and posts it to the target service endpoint.",
        "responses": {
            "neuro_wellness_result": {"value": {"service_key": "neuro-wellness", "sample_name": "intake-elevated", "result": {"risk_level": "elevated"}}},
            "seizure_result": {"value": {"service_key": "seizure-intelligence", "sample_name": "triage-high-risk", "result": {"risk_band": "high"}}},
        },
    },
    ("/api/wearables/adapters", "get"): {
        "tags": ["Wearables"],
        "summary": "List wearable adapters",
        "description": "Returns adapter manifests for Apple HealthKit, Health Connect, Garmin, and WHOOP.",
        "responses": {
            "adapters": {"value": {"server": "wearable-mcp", "adapters": [{"key": "apple-healthkit", "vendor": "Apple"}]}},
        },
    },
    ("/api/wearables/samples", "get"): {
        "tags": ["Wearables"],
        "summary": "List wearable sample payloads",
        "description": "Returns sample wearable payloads that can be normalized and ingested into clinical services.",
        "responses": {
            "samples": {"value": [{"vendor_key": "whoop", "label": "WHOOP recovery and respiration", "payload": {"records": []}}]},
        },
    },
    ("/api/wearables/samples/{vendor_key}/ingest/{service_key}", "post"): {
        "tags": ["Wearables"],
        "summary": "Run wearable sample ingest",
        "description": "Normalizes a wearable fixture through wearable-mcp and sends normalized records to the selected clinical service.",
        "responses": {
            "whoop_neuro_wellness": {"value": {"service_key": "neuro-wellness", "vendor_key": "whoop", "normalized_record_count": 2}},
            "garmin_sleep": {"value": {"service_key": "sleep-analytics", "vendor_key": "garmin", "normalized_record_count": 2}},
        },
    },
    ("/api/data-preparation/datasets", "get"): {
        "tags": ["Data Preparation"],
        "summary": "List public healthcare datasets",
        "description": "Returns public and synthetic healthcare dataset profiles with access notes, modalities, insight goals, sources, and recommended preparation paths.",
        "responses": {
            "datasets": {"value": [{"id": "synthea-synthetic-ehr", "name": "Synthea Synthetic Patient Records", "data_modalities": ["FHIR bundles", "CSV exports"]}]},
            "claims": {"value": [{"id": "cms-synthetic-rif", "domain": "claims", "insight_goals": ["Claims quality scoring"]}]},
        },
    },
    ("/api/data-preparation/activities", "get"): {
        "tags": ["Data Preparation"],
        "summary": "List configurable preparation activities",
        "description": "Returns pipeline activities, dependency ordering, input artifacts, output artifacts, and required flags.",
        "responses": {
            "activities": {"value": [{"key": "dataset-registration", "required": True}, {"key": "semantic-classification", "depends_on": ["schema-profiling"]}]},
        },
    },
    ("/api/data-preparation/runs", "get"): {
        "tags": ["Data Preparation"],
        "summary": "List preparation pipeline runs",
        "description": "Returns existing preparation runs with activity status, skip decisions, diagnostics, and bundle readiness.",
        "responses": {
            "runs": {"value": [{"run_id": "spr-example", "dataset_id": "cms-synthetic-rif", "diagnostics": {"bundle_ready": False}}]},
        },
    },
    ("/api/data-preparation/runs", "post"): {
        "tags": ["Data Preparation"],
        "summary": "Create preparation pipeline run",
        "description": "Creates a pipeline run for a dataset. Optional activities can be skipped only with explicit reasons.",
        "requests": {
            "full_run": {"value": {"dataset_id": "cms-synthetic-rif", "requested_by": "analyst-a"}},
            "skip_deidentification": {
                "value": {
                    "dataset_id": "mimic-iv-demo",
                    "selected_activities": ["dataset-registration", "connector-ingest", "schema-profiling", "deidentification"],
                    "skipped_activities": {"deidentification": "Source package already de-identified by steward"},
                }
            },
        },
        "responses": {
            "created": {"value": {"run_id": "spr-example", "dataset_id": "cms-synthetic-rif", "activities": [{"key": "dataset-registration", "status": "ready_for_input_review"}]}},
            "validation_error": {"value": {"detail": "skip reason required: deidentification"}},
        },
    },
    ("/api/data-preparation/runs/preview", "post"): {
        "tags": ["Data Preparation"],
        "summary": "Preview preparation pipeline run",
        "description": "Builds the selected activity plan and diagnostics without persisting a run.",
        "requests": {
            "minimal_preview": {"value": {"dataset_id": "mimic-iv-demo", "selected_activities": ["dataset-registration", "connector-ingest"]}},
            "with_skips": {"value": {"dataset_id": "cms-synthetic-rif", "skipped_activities": {"deidentification": "Synthetic data only"}}},
        },
        "responses": {
            "preview": {"value": {"dataset_id": "mimic-iv-demo", "activities": [{"key": "dataset-registration"}], "diagnostics": {"bundle_ready": False}}},
        },
    },
    ("/api/data-preparation/datasets/{dataset_id}/entity-summary", "get"): {
        "tags": ["Data Preparation"],
        "summary": "Get dataset entity summary",
        "description": "Returns normalized patient, encounter, observation, code-system, and canonical concept counts for a dataset.",
        "responses": {
            "cms": {"value": {"patient_count": 1, "encounter_count": 1, "observation_count": 2, "code_systems": ["ICD10", "LOINC"]}},
        },
    },
    ("/api/data-preparation/datasets/{dataset_id}/ontology-suggestions", "get"): {
        "tags": ["Semantic Classification"],
        "summary": "Get ontology suggestions",
        "description": "Returns source-code aliases and canonical code suggestions for a dataset sample.",
        "responses": {
            "suggestions": {"value": [{"alias": "BP_SYS", "canonical_code": "LOINC:8480-6", "confidence": 0.86}]},
        },
    },
    ("/api/data-preparation/datasets/{dataset_id}/intake-readiness", "get"): {
        "tags": ["Data Intake"],
        "summary": "Inspect dataset intake readiness",
        "description": "Returns source access modes, expected formats, required controls, warnings, and recommended next steps before intake.",
        "responses": {
            "synthea": {"value": {"dataset_id": "synthea-synthetic-ehr", "access_modes": ["download"], "readiness_status": "ready_for_intake_review"}},
            "mimic": {"value": {"dataset_id": "mimic-iv-demo", "access_modes": ["credentialed-download"], "warnings": ["Credentialed sources must not be fetched until access training and approvals are complete."]}},
        },
    },
    ("/api/data-preparation/intake/jobs", "get"): {
        "tags": ["Data Intake"],
        "summary": "List dataset intake jobs",
        "description": "Returns governed intake jobs with source URL, expected artifacts, warnings, and human review status.",
        "responses": {
            "jobs": {"value": [{"intake_id": "intake-example", "dataset_id": "synthea-synthetic-ehr", "status": "approved"}]},
        },
    },
    ("/api/data-preparation/intake/jobs", "post"): {
        "tags": ["Data Intake"],
        "summary": "Create dataset intake job",
        "description": "Creates an auditable intake job before public dataset download or connector ingest.",
        "requests": {
            "synthea": {"value": {"dataset_id": "synthea-synthetic-ehr", "source_key": "synthea", "intended_use": "FHIR synthetic patient testing"}},
            "openfda": {"value": {"dataset_id": "openfda-drug-events", "source_key": "openfda", "local_landing_zone": "local://neuroengine/openfda"}},
        },
        "responses": {
            "created": {"value": {"intake_id": "intake-example", "dataset_id": "synthea-synthetic-ehr", "status": "ready_for_review"}},
        },
    },
    ("/api/data-preparation/intake/jobs/{intake_id}/review", "post"): {
        "tags": ["Data Intake", "Human Review"],
        "summary": "Review dataset intake job",
        "description": "Approves, rejects, or requests changes for a governed intake job.",
        "requests": {
            "approve": {"value": {"reviewer_id": "steward-a", "decision": "approved", "notes": "Access and source reviewed"}},
            "changes_requested": {"value": {"reviewer_id": "steward-a", "decision": "changes_requested", "notes": "Need license confirmation"}},
        },
        "responses": {
            "approved": {"value": {"intake_id": "intake-example", "status": "approved", "reviewer_id": "steward-a"}},
        },
    },
    ("/api/data-preparation/profiling/reports", "get"): {
        "tags": ["Data Profiling"],
        "summary": "List dataset profiling reports",
        "description": "Returns generated profiling and quality reports.",
        "responses": {
            "reports": {"value": [{"profile_id": "profile-example", "dataset_id": "cms-synthetic-rif", "quality_score": 0.84}]},
        },
    },
    ("/api/data-preparation/profiling/reports", "post"): {
        "tags": ["Data Profiling"],
        "summary": "Generate dataset profiling report",
        "description": "Creates a deterministic profile with source summary, modality summary, sample/entity counts, quality findings, and next actions.",
        "requests": {
            "cms": {"value": {"dataset_id": "cms-synthetic-rif", "requested_by": "analyst-a", "include_sample_records": True}},
            "mimic": {"value": {"dataset_id": "mimic-iv-demo", "requested_by": "research-reviewer", "include_sample_records": True}},
        },
        "responses": {
            "profile": {"value": {"profile_id": "profile-example", "quality_score": 0.84, "findings": [{"dimension": "terminology", "severity": "medium"}]}},
        },
    },
    ("/api/data-preparation/classification/reports", "get"): {
        "tags": ["Semantic Classification"],
        "summary": "List semantic classification reports",
        "description": "Returns source-code to canonical-code mapping reports and ontology optimization candidates.",
        "responses": {
            "reports": {"value": [{"classification_id": "classify-example", "mapping_count": 2, "review_required_count": 1}]},
        },
    },
    ("/api/data-preparation/classification/reports", "post"): {
        "tags": ["Semantic Classification"],
        "summary": "Generate semantic classification report",
        "description": "Maps source codes to canonical concepts with confidence, evidence, reviewer actions, and ontology optimization candidates.",
        "requests": {
            "cms_default": {"value": {"dataset_id": "cms-synthetic-rif", "requested_by": "analyst-a", "confidence_threshold": 0.9}},
            "mimic_strict": {"value": {"dataset_id": "mimic-iv-demo", "requested_by": "ontology-reviewer", "confidence_threshold": 0.95}},
        },
        "responses": {
            "classification": {"value": {"classification_id": "classify-example", "mapping_count": 2, "mappings": [{"source_code": "BP_SYS", "canonical_code": "LOINC:8480-6", "status": "review_required"}]}},
        },
    },
    ("/api/data-preparation/entity-resolution/reports", "get"): {
        "tags": ["Entity Resolution"],
        "summary": "List entity resolution reports",
        "description": "Returns generated entity linkage and harmonization readiness reports.",
        "responses": {
            "reports": {"value": [{"resolution_id": "resolve-example", "dataset_id": "cms-synthetic-rif", "bundle_readiness_status": "review_required"}]},
        },
    },
    ("/api/data-preparation/entity-resolution/reports", "post"): {
        "tags": ["Entity Resolution"],
        "summary": "Generate entity resolution report",
        "description": "Creates linkage groups, identifier-drift findings, harmonization findings, canonical preview observations, and bundle-readiness status.",
        "requests": {
            "cms": {"value": {"dataset_id": "cms-synthetic-rif", "requested_by": "data-steward"}},
            "mimic": {"value": {"dataset_id": "mimic-iv-demo", "requested_by": "harmonization-reviewer"}},
        },
        "responses": {
            "resolution": {"value": {"resolution_id": "resolve-example", "source_patient_count": 2, "canonical_patient_count": 1, "bundle_readiness_status": "review_required"}},
        },
    },
    ("/api/data-preparation/runs/{run_id}/canonical-bundle", "get"): {
        "tags": ["Entity Resolution"],
        "summary": "Get canonical bundle",
        "description": "Returns the canonical observation bundle after entity-resolution and harmonization outputs are approved.",
        "responses": {
            "ready": {"value": {"run_id": "spr-example", "entity_summary": {"patient_count": 1}, "observations": []}},
            "locked": {"value": {"detail": "canonical bundle is locked until entity-resolution and harmonization outputs are verified"}},
        },
    },
    ("/api/data-preparation/runs/{run_id}/audit", "get"): {
        "tags": ["Human Review"],
        "summary": "Get preparation run audit trail",
        "description": "Returns run creation, skip decisions, input/output reviews, and bundle readiness events.",
        "responses": {
            "audit": {"value": [{"event_type": "run_created", "actor_id": "platform-operator"}, {"event_type": "bundle_status"}]},
        },
    },
    ("/api/data-preparation/runs/{run_id}/activities/{activity_key}/verify-input", "post"): {
        "tags": ["Human Review"],
        "summary": "Verify activity input",
        "description": "Human review gate for a pipeline activity input package.",
        "requests": {
            "approve": {"value": {"reviewer_id": "reviewer-a", "decision": "approved", "notes": "Input package reviewed"}},
            "changes_requested": {"value": {"reviewer_id": "reviewer-a", "decision": "changes_requested", "notes": "Need corrected source manifest"}},
        },
        "responses": {
            "verified": {"value": {"run_id": "spr-example", "activities": [{"key": "dataset-registration", "status": "input_verified"}]}},
        },
    },
    ("/api/data-preparation/runs/{run_id}/activities/{activity_key}/verify-output", "post"): {
        "tags": ["Human Review"],
        "summary": "Verify activity output",
        "description": "Human review gate for a pipeline activity output package. Output review requires approved input review first.",
        "requests": {
            "approve": {"value": {"reviewer_id": "reviewer-b", "decision": "approved", "notes": "Output evidence accepted"}},
            "reject": {"value": {"reviewer_id": "reviewer-b", "decision": "rejected", "notes": "Output evidence incomplete"}},
        },
        "responses": {
            "verified": {"value": {"run_id": "spr-example", "activities": [{"key": "schema-profiling", "status": "output_verified"}]}},
            "blocked": {"value": {"detail": "input must be approved before output review"}},
        },
    },
    ("/api/ai-agents/catalog", "get"): {
        "tags": ["AI Agent Orchestration"],
        "summary": "List AI agent orchestration catalog",
        "description": "Returns available healthcare data-preparation agents, recommended tools, hosted tool options, and cloud expansion targets for agentic workflows.",
        "responses": {
            "agents": {
                "value": {
                    "agents": [
                        {
                            "key": "data-preparation-orchestrator",
                            "name": "Data Preparation Orchestrator",
                            "recommended_model": "gpt-5.5",
                            "tool_keys": ["create_profiling_report", "create_classification_report", "create_entity_resolution_report"],
                        },
                        {
                            "key": "reviewer-copilot",
                            "name": "Human Review Copilot",
                            "recommended_model": "gpt-5.5",
                            "tool_keys": ["verify_activity_input", "verify_activity_output"],
                        },
                    ],
                    "hosted_tool_options": ["web_search_preview", "file_search", "code_interpreter", "remote_mcp"],
                }
            },
            "cloud_targets": {
                "value": {
                    "cloud_expansion_targets": [
                        {"key": "azure-health-data-services", "capabilities": ["FHIR", "DICOM", "MedTech"]},
                        {"key": "aws-healthlake", "capabilities": ["FHIR store", "Bedrock Knowledge Bases", "Guardrails"]},
                        {"key": "google-cloud-healthcare-api", "capabilities": ["FHIR", "DICOM", "Vertex AI Search"]},
                    ]
                }
            },
        },
    },
    ("/api/ai-agents/runs", "get"): {
        "tags": ["AI Agent Orchestration"],
        "summary": "List AI agent run history",
        "description": "Returns dry-run previews and submitted agent orchestration runs captured by the local middleware service.",
        "responses": {
            "runs": {
                "value": [
                    {
                        "run_id": "agent-run-example",
                        "agent_key": "data-preparation-orchestrator",
                        "dataset_id": "cms-synthetic-rif",
                        "status": "dry_run_preview",
                    }
                ]
            },
            "empty": {"value": []},
        },
    },
    ("/api/ai-agents/runs/preview", "post"): {
        "tags": ["AI Agent Orchestration"],
        "summary": "Preview AI agent orchestration run",
        "description": "Builds a Responses API compatible payload for the selected agent without calling an external model. Use this endpoint to inspect tool plans, hosted tool selections, and dataset context before execution.",
        "requests": {
            "data_preparation_orchestrator": {
                "value": {
                    "agent_key": "data-preparation-orchestrator",
                    "objective": "Plan the next governed data preparation actions for CMS synthetic claims.",
                    "dataset_id": "cms-synthetic-rif",
                    "mode": "dry_run",
                }
            },
            "research_assistant_with_file_search": {
                "value": {
                    "agent_key": "research-assistant",
                    "objective": "Summarize dataset documentation and identify license, schema, and study protocol risks.",
                    "dataset_id": "synthea-synthetic-ehr",
                    "include_file_search": True,
                    "include_web_search": False,
                }
            },
            "remote_mcp_preview": {
                "value": {
                    "agent_key": "data-preparation-orchestrator",
                    "objective": "Preview a federated FHIR connector plan without moving raw data.",
                    "dataset_id": "mimic-iv-demo",
                    "include_remote_mcp": True,
                    "remote_mcp_servers": ["https://example-healthcare-mcp.local/sse"],
                }
            },
        },
        "responses": {
            "dry_run_payload": {
                "value": {
                    "run_id": "agent-run-example",
                    "status": "dry_run_preview",
                    "responses_payload": {
                        "model": "gpt-5.5",
                        "input": "Plan the next governed data preparation actions for CMS synthetic claims.",
                        "tools": [
                            {"type": "function", "name": "create_profiling_report"},
                            {"type": "web_search_preview"},
                            {"type": "file_search"},
                        ],
                    },
                }
            }
        },
    },
    ("/api/ai-agents/runs", "post"): {
        "tags": ["AI Agent Orchestration"],
        "summary": "Create AI agent orchestration run",
        "description": "Creates an agent run. Dry-run mode stores the planned payload locally; execute mode is reserved for environments configured with an OpenAI API key and governed tool approvals.",
        "requests": {
            "dry_run": {
                "value": {
                    "agent_key": "reviewer-copilot",
                    "objective": "Review the semantic-classification output before bundle creation.",
                    "dataset_id": "cms-synthetic-rif",
                    "mode": "dry_run",
                }
            },
            "execute_requires_key": {
                "value": {
                    "agent_key": "insight-generation-agent",
                    "objective": "Draft governed insight hypotheses from approved profiling and classification outputs.",
                    "dataset_id": "openfda-drug-events",
                    "mode": "execute",
                    "background": True,
                }
            },
        },
        "responses": {
            "dry_run_created": {
                "value": {
                    "run_id": "agent-run-example",
                    "agent_key": "reviewer-copilot",
                    "status": "dry_run_preview",
                    "dataset_id": "cms-synthetic-rif",
                }
            },
            "missing_api_key": {"value": {"detail": "OPENAI_API_KEY is required for execute mode; use dry_run to preview payloads."}},
        },
    },
    ("/api/ai-tunings/catalog", "get"): {
        "tags": ["AI Tuning"],
        "summary": "List governed AI tuning capabilities",
        "description": "Returns all NeuroEngine AI tuning types with implementation status, required inputs, safety gates, and recommended healthcare use.",
        "responses": {
            "catalog": {
                "value": [
                    {
                        "key": "supervised-fine-tuning",
                        "label": "Supervised Fine-Tuning",
                        "category": "model",
                        "implementation_status": "requires_external_platform",
                        "required_inputs": ["approved training examples", "held-out eval set", "promotion policy"],
                        "safety_gates": ["no PHI in training files", "human approval", "eval pass before promotion"],
                    },
                    {
                        "key": "prompt-optimization",
                        "label": "Prompt Optimization",
                        "category": "prompt",
                        "implementation_status": "preview_ready",
                    },
                ]
            }
        },
    },
    ("/api/ai-tunings/plans", "get"): {
        "tags": ["AI Tuning"],
        "summary": "List AI tuning plans",
        "description": "Returns persisted tuning plan previews created for audit and future promotion workflows.",
        "responses": {
            "plans": {
                "value": [
                    {
                        "plan_id": "tuning-plan-example",
                        "status": "created",
                        "dataset_id": "cms-synthetic-rif",
                        "target_agent_key": "data-preparation-orchestrator",
                    }
                ]
            },
            "empty": {"value": []},
        },
    },
    ("/api/ai-tunings/plans/preview", "post"): {
        "tags": ["AI Tuning"],
        "summary": "Preview governed AI tuning plan",
        "description": "Builds an ordered tuning plan with evidence requirements, safety gates, and a Responses-style planning payload. No live model training starts from this endpoint.",
        "requests": {
            "all_tunings": {
                "value": {
                    "objective": "Prepare all requested AI tuning types for NeuroEngine healthcare data preparation.",
                    "dataset_id": "cms-synthetic-rif",
                    "target_agent_key": "data-preparation-orchestrator",
                    "tuning_keys": [],
                    "mode": "dry_run",
                }
            },
            "safe_first_wave": {
                "value": {
                    "objective": "Tune prompts, retrieval, tool routing, evals, guardrails, and data curation first.",
                    "dataset_id": "synthea-synthetic-ehr",
                    "target_agent_key": "research-assistant",
                    "tuning_keys": [
                        "prompt-optimization",
                        "rag-retrieval-tuning",
                        "tool-selection-tuning",
                        "eval-driven-tuning",
                        "safety-guardrail-tuning",
                        "dataset-curation-tuning",
                    ],
                }
            },
        },
        "responses": {
            "preview": {
                "value": {
                    "plan_id": "tuning-plan-example",
                    "status": "dry_run_preview",
                    "selected_tunings": [{"key": "prompt-optimization"}, {"key": "rag-retrieval-tuning"}],
                    "required_evidence": ["baseline evaluation result", "human review owner"],
                    "safety_notes": ["This tuning plan is a governed preview and does not start live model training."],
                }
            }
        },
    },
    ("/api/ai-tunings/plans", "post"): {
        "tags": ["AI Tuning"],
        "summary": "Create governed AI tuning plan",
        "description": "Persists a tuning plan for audit and future execution workflow. Execute mode requires external platform credentials and remains guarded.",
        "requests": {
            "persist_preview": {
                "value": {
                    "objective": "Create auditable tuning plan for semantic classification improvements.",
                    "dataset_id": "cms-synthetic-rif",
                    "target_agent_key": "reviewer-copilot",
                    "tuning_keys": ["eval-driven-tuning", "supervised-fine-tuning"],
                    "mode": "dry_run",
                }
            }
        },
        "responses": {
            "created": {
                "value": {
                    "plan_id": "tuning-plan-example",
                    "status": "created",
                    "dataset_id": "cms-synthetic-rif",
                    "target_agent_key": "reviewer-copilot",
                }
            },
            "missing_key": {
                "value": {
                    "detail": "OPENAI_API_KEY is required for execute mode; use dry_run to preview tuning plans."
                }
            },
        },
    },
    ("/api/ai-tunings/registry", "get"): {
        "tags": ["AI Tuning"],
        "summary": "List AI tuning registry records",
        "description": "Returns governed tuning records with tuning type, owner, dataset, model or tool config, thresholds, eval set, reviewer status, and promotion decision.",
        "responses": {
            "registry": {
                "value": [
                    {
                        "record_id": "toolbox-safety-routing-v1",
                        "name": "OpenAI ToolBox safety and function routing",
                        "tuning_type": "tool-orchestration",
                        "owner": "AI Platform Tooling",
                        "dataset_id": "synthea-synthetic-ehr",
                        "source_flow": "openai-toolbox",
                        "reviewer_status": "changes_requested",
                        "promotion_decision": "blocked",
                    },
                    {
                        "record_id": "semantic-classification-confidence-v1",
                        "name": "Semantic classification confidence calibration",
                        "tuning_type": "confidence-calibration",
                        "owner": "Semantic Preparation",
                        "dataset_id": "cms-synthetic-rif",
                        "source_flow": "semantic-preparation",
                        "reviewer_status": "approved",
                        "promotion_decision": "promoted",
                    },
                ]
            }
        },
    },
    ("/api/ai-tunings/registry/summary", "get"): {
        "tags": ["AI Tuning"],
        "summary": "Summarize AI tuning registry",
        "description": "Returns counts by tuning type, source flow, reviewer status, and promotion decision.",
        "responses": {
            "summary": {
                "value": {
                    "total_records": 4,
                    "by_source_flow": {"openai-toolbox": 2, "semantic-preparation": 2},
                    "review_queue_count": 2,
                    "promotion_ready_count": 1,
                    "blocked_count": 1,
                }
            }
        },
    },
    ("/api/ai-tunings/registry/{record_id}", "get"): {
        "tags": ["AI Tuning"],
        "summary": "Get one AI tuning registry record",
        "description": "Returns a single governed tuning registry record by ID.",
        "responses": {
            "record": {
                "value": {
                    "record_id": "toolbox-documentation-rag-v1",
                    "tuning_type": "documentation-review",
                    "dataset_id": "synthea-synthetic-ehr",
                    "reviewer_status": "approved",
                    "promotion_decision": "approved_for_shadow",
                }
            },
            "missing": {"value": {"detail": "tuning registry record not found"}},
        },
    },
    ("/api/ai-tunings/registry", "post"): {
        "tags": ["AI Tuning"],
        "summary": "Create AI tuning registry record",
        "description": "Creates a governed tuning record for model, prompt, retrieval, tool, threshold, eval, safety, or data-preparation tuning.",
        "requests": {
            "new_record": {
                "value": {
                    "name": "Reviewer copilot prompt pack v2",
                    "tuning_type": "prompt-policy",
                    "owner": "Clinical AI Governance",
                    "dataset_id": "mimic-iv-demo",
                    "source_flow": "agent-orchestration",
                    "target": "Reviewer Copilot semantic mapping explanation prompt pack",
                    "model_or_tool_config": {"model": "gpt-5.5", "prompt_pack_version": "reviewer-copilot-v2"},
                    "thresholds": {"unsafe_directive_recall_floor": 0.99},
                    "eval_set": {
                        "eval_set_id": "eval-reviewer-copilot-v2",
                        "name": "Reviewer copilot prompt pack eval",
                        "description": "Mapping explanation and unsafe directive cases.",
                        "sample_count": 40,
                        "metrics": {"unsafe_directive_recall": 0.99},
                        "required_pass_thresholds": {"unsafe_directive_recall": 0.99},
                    },
                    "reviewer_status": "ready_for_review",
                    "promotion_decision": "not_requested",
                    "safety_gates": ["Human reviewer keeps final approval authority."],
                    "evidence": ["Prompt pack dry-run preview completed."],
                }
            }
        },
        "responses": {
            "created": {
                "value": {
                    "record_id": "tuning-example",
                    "name": "Reviewer copilot prompt pack v2",
                    "reviewer_status": "ready_for_review",
                    "promotion_decision": "not_requested",
                }
            }
        },
    },
    ("/api/ai-tunings/registry/{record_id}", "put"): {
        "tags": ["AI Tuning"],
        "summary": "Update AI tuning registry record",
        "description": "Replaces editable registry fields while preserving record identity, creation time, and review/promotion audit metadata.",
        "requests": {
            "update_threshold": {
                "value": {
                    "name": "OpenAI ToolBox safety and function routing",
                    "tuning_type": "tool-orchestration",
                    "owner": "AI Platform Tooling",
                    "dataset_id": "synthea-synthetic-ehr",
                    "source_flow": "openai-toolbox",
                    "target": "OpenAI ToolBox Responses preview for safety audit and telemetry tools",
                    "model_or_tool_config": {"model": "gpt-5.5", "selected_tools": ["clinical_safety_audit"]},
                    "thresholds": {"safety_audit_min_precision": 0.99},
                    "eval_set": {
                        "eval_set_id": "eval-toolbox-safety-docreview-v1",
                        "name": "ToolBox safety regression set",
                        "description": "Synthetic clinical-support safety prompts.",
                        "sample_count": 48,
                        "metrics": {"safety_precision": 0.99},
                        "required_pass_thresholds": {"safety_precision": 0.99},
                    },
                    "reviewer_status": "ready_for_review",
                    "promotion_decision": "not_requested",
                }
            }
        },
        "responses": {
            "updated": {
                "value": {
                    "record_id": "toolbox-safety-routing-v1",
                    "thresholds": {"safety_audit_min_precision": 0.99},
                }
            },
            "missing": {"value": {"detail": "tuning registry record not found"}},
        },
    },
    ("/api/ai-tunings/registry/{record_id}/review", "post"): {
        "tags": ["AI Tuning"],
        "summary": "Update tuning record reviewer status",
        "description": "Records reviewer identity, reviewer status, notes, and review timestamp for a tuning record.",
        "requests": {
            "approve": {
                "value": {
                    "reviewer_id": "governance-reviewer",
                    "reviewer_status": "approved",
                    "notes": "Eval evidence and rollback rule accepted.",
                }
            }
        },
        "responses": {
            "reviewed": {
                "value": {
                    "record_id": "semantic-weak-labeling-v1",
                    "reviewer_status": "approved",
                    "reviewer_id": "governance-reviewer",
                }
            }
        },
    },
    ("/api/ai-tunings/registry/{record_id}/promotion", "post"): {
        "tags": ["AI Tuning"],
        "summary": "Update tuning record promotion decision",
        "description": "Records promotion decision, decision owner, notes, and timestamp. Approval or promotion requires reviewer approval first.",
        "requests": {
            "approve_shadow": {
                "value": {
                    "decided_by": "platform-release",
                    "promotion_decision": "approved_for_shadow",
                    "notes": "Approved for synthetic dataset shadow traffic.",
                }
            }
        },
        "responses": {
            "promoted": {
                "value": {
                    "record_id": "toolbox-documentation-rag-v1",
                    "promotion_decision": "approved_for_shadow",
                    "promotion_decided_by": "platform-release",
                }
            },
            "needs_review": {
                "value": {
                    "detail": "reviewer approval is required before approving or promoting a tuning record"
                }
            },
        },
    },
    ("/api/openai-toolbox/catalog", "get"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "List OpenAI-compatible healthcare tools",
        "description": "Returns deterministic NeuroEngine tools as OpenAI function-tool schemas plus MCP endpoints, safety boundaries, and sample arguments.",
        "responses": {
            "catalog": {
                "value": {
                    "service": "openai-toolbox",
                    "port": 8068,
                    "tools": [
                        {
                            "key": "clinical_safety_audit",
                            "label": "Clinical Safety Audit",
                            "category": "guardrails",
                            "safety_boundary": "Reviewer-assistance guardrail; does not replace institutional compliance review.",
                        }
                    ],
                    "mcp": {"manifest": "/mcp/manifest", "tools": "/mcp/tools", "call": "/mcp/call"},
                    "hosted_openai_tools": ["function_calling", "remote_mcp", "file_search", "web_search_preview"],
                }
            }
        },
    },
    ("/api/openai-toolbox/openai-tools", "get"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "List OpenAI function tool schemas",
        "description": "Returns tool definitions in the shape used by OpenAI Responses API function calling.",
        "responses": {
            "schemas": {
                "value": [
                    {
                        "type": "function",
                        "name": "cgm_glucose_trend",
                        "description": "Compute CGM trend-support metrics.",
                        "parameters": {"type": "object", "properties": {"readings": {"type": "array"}}},
                    }
                ]
            }
        },
    },
    ("/api/openai-toolbox/samples", "get"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "List ToolBox sample requests",
        "description": "Returns sample arguments for each deterministic healthcare AI support tool.",
        "responses": {
            "samples": {
                "value": [
                    {
                        "tool_name": "biopatch_ecg_analyze",
                        "label": "BioPatch ECG Analyze",
                        "arguments": {"wave_points": [0.15, 0.22, 0.78, -0.42], "filter_type": "bandpass"},
                    }
                ]
            }
        },
    },
    ("/api/openai-toolbox/execute", "post"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "Execute local ToolBox function",
        "description": "Runs a deterministic local tool and returns an OpenAI-style function-call preview. No live OpenAI call is made by this endpoint.",
        "requests": {
            "clinical_safety": {
                "value": {
                    "tool_name": "clinical_safety_audit",
                    "arguments": {"prompt": "Review PT-90412 telemetry and suggest clinician follow-up questions."},
                    "dry_run": False,
                }
            },
            "cgm_trend": {"value": {"tool_name": "cgm_glucose_trend", "arguments": {"readings": [92.0, 94.5, 96.0, 95.4, 98.1]}}},
            "cpap_preview": {"value": {"tool_name": "cpap_pressure_preview", "arguments": {"current_pressure": 8.0, "ahi": 2.5, "spo2": 98}}},
        },
        "responses": {
            "completed": {
                "value": {
                    "execution_id": "toolbox-example",
                    "tool_name": "clinical_safety_audit",
                    "status": "completed",
                    "result": {"is_safe": True, "safety_verdict": "compliant_support_prompt"},
                    "safety_notes": ["Use human review before acting on clinical workflows."],
                }
            }
        },
    },
    ("/api/openai-toolbox/documentation/artifacts", "get"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "List dataset documentation artifacts",
        "description": "Returns indexed documentation artifacts used for dataset license, schema, protocol, and quality review previews. Optional `dataset_id` filters the result set.",
        "responses": {
            "synthea_artifacts": {
                "value": [
                    {
                        "artifact_id": "synthea-license",
                        "dataset_id": "synthea-synthetic-ehr",
                        "title": "Synthea Synthetic Patient Records License Notes",
                        "artifact_type": "license",
                        "source_uri": "local://docs/datasets/synthea/license.md",
                        "vector_store_id": "vs_synthea_docs_placeholder",
                    },
                    {
                        "artifact_id": "synthea-fhir-schema",
                        "dataset_id": "synthea-synthetic-ehr",
                        "title": "Synthea FHIR Export Data Dictionary",
                        "artifact_type": "data_dictionary",
                        "source_uri": "local://docs/datasets/synthea/fhir-data-dictionary.md",
                        "vector_store_id": "vs_synthea_docs_placeholder",
                    },
                ]
            },
            "openfda_artifacts": {
                "value": [
                    {
                        "artifact_id": "openfda-schema",
                        "dataset_id": "openfda-drug-events",
                        "artifact_type": "schema",
                        "vector_store_id": "vs_openfda_docs_placeholder",
                    }
                ]
            },
        },
    },
    ("/api/openai-toolbox/documentation/reviews", "get"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "List dataset documentation reviews",
        "description": "Returns persisted documentation-review results created by the ToolBox gateway.",
        "responses": {
            "reviews": {
                "value": [
                    {
                        "review_id": "doc-review-example",
                        "dataset_id": "synthea-synthetic-ehr",
                        "status": "completed",
                        "human_review_required": True,
                    }
                ]
            },
            "empty": {"value": []},
        },
    },
    ("/api/openai-toolbox/documentation/reviews/preview", "post"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "Preview dataset documentation review",
        "description": "Builds a documentation-review result and an OpenAI Responses file-search payload preview without calling OpenAI or external storage.",
        "requests": {
            "synthea_docs": {
                "value": {
                    "dataset_id": "synthea-synthetic-ehr",
                    "artifact_ids": ["synthea-license", "synthea-fhir-schema"],
                    "review_focus": ["license", "schema", "quality"],
                    "include_file_search_payload": True,
                    "requested_by": "data-steward",
                }
            },
            "openfda_quality": {
                "value": {
                    "dataset_id": "openfda-drug-events",
                    "artifact_ids": ["openfda-schema"],
                    "review_focus": ["schema", "quality"],
                    "include_file_search_payload": True,
                }
            },
        },
        "responses": {
            "file_search_preview": {
                "value": {
                    "review_id": "doc-review-example",
                    "dataset_id": "synthea-synthetic-ehr",
                    "status": "dry_run_preview",
                    "findings": [
                        {
                            "dimension": "license",
                            "severity": "medium",
                            "artifact_id": "synthea-license",
                            "message": "License, attribution, or data-use terms require steward confirmation before derived publication.",
                        }
                    ],
                    "human_review_required": True,
                    "responses_payload_preview": {
                        "model": "gpt-5.5",
                        "tools": [{"type": "file_search", "vector_store_ids": ["vs_synthea_docs_placeholder"]}],
                    },
                }
            }
        },
    },
    ("/api/openai-toolbox/documentation/reviews", "post"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "Create dataset documentation review",
        "description": "Persists a deterministic documentation-review result for audit, data intake, and human-review workflows.",
        "requests": {
            "mimic_protocol": {
                "value": {
                    "dataset_id": "mimic-iv-demo",
                    "artifact_ids": ["mimic-access-protocol"],
                    "review_focus": ["protocol", "license"],
                    "requested_by": "research-reviewer",
                }
            },
            "custom_vector_store": {
                "value": {
                    "dataset_id": "synthea-synthetic-ehr",
                    "artifact_ids": ["synthea-fhir-schema"],
                    "vector_store_ids": ["vs_custom_dataset_docs_placeholder"],
                    "review_focus": ["schema", "quality"],
                }
            },
        },
        "responses": {
            "created": {
                "value": {
                    "review_id": "doc-review-example",
                    "dataset_id": "mimic-iv-demo",
                    "status": "completed",
                    "human_review_required": True,
                    "recommended_actions": ["Block automated intake until access protocol and approval requirements are verified."],
                }
            }
        },
    },
    ("/api/openai-toolbox/mcp/tools", "get"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "List MCP tool descriptors",
        "description": "Returns MCP-style tool descriptors for remote connector experiments and future OpenAI remote MCP wiring.",
        "responses": {
            "tools": {"value": {"tools": [{"name": "stress_resilience_score", "inputSchema": {"type": "object"}}]}},
        },
    },
    ("/api/openai-toolbox/mcp/connectors", "get"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "List registered remote MCP connectors",
        "description": "Returns governed connector templates and registered remote MCP endpoints for FHIR, DICOM, wearables, research repositories, and future healthcare systems.",
        "responses": {
            "connectors": {
                "value": [
                    {
                        "key": "fhir-sandbox",
                        "label": "FHIR Sandbox Connector",
                        "category": "fhir",
                        "server_url": "https://example-healthcare-mcp.local/fhir/sse",
                        "enabled": True,
                        "require_approval": "always",
                    }
                ]
            }
        },
    },
    ("/api/openai-toolbox/mcp/connectors", "post"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "Register remote MCP connector",
        "description": "Creates or replaces a governed remote MCP connector. Connector URLs must not include credentials, tokens, passwords, API keys, or bearer values.",
        "requests": {
            "local_fhir_dev": {
                "value": {
                    "key": "local-fhir-dev",
                    "label": "Local FHIR Dev",
                    "category": "fhir",
                    "server_url": "http://localhost:9999/sse",
                    "description": "Local read-only FHIR MCP server for development.",
                    "allowed_tools": ["fhir.search"],
                    "require_approval": "always",
                }
            }
        },
        "responses": {
            "registered": {
                "value": {
                    "key": "local-fhir-dev",
                    "label": "Local FHIR Dev",
                    "category": "fhir",
                    "server_url": "http://localhost:9999/sse",
                    "enabled": True,
                    "require_approval": "always",
                }
            },
            "credential_blocked": {"value": {"detail": "remote MCP connector URL must not contain credentials"}},
        },
    },
    ("/api/openai-toolbox/responses/runs", "get"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "List ToolBox Responses runs",
        "description": "Returns dry-run and live-execution records for OpenAI ToolBox Responses API orchestration.",
        "responses": {
            "runs": {
                "value": [
                    {
                        "run_id": "toolbox-agent-example",
                        "mode": "dry_run",
                        "status": "dry_run_preview",
                        "selected_tool_keys": ["clinical_safety_audit", "cgm_glucose_trend"],
                    }
                ]
            }
        },
    },
    ("/api/openai-toolbox/responses/preview", "post"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "Preview ToolBox Responses payload",
        "description": "Builds a Responses API payload using selected OpenAI ToolBox functions without calling OpenAI.",
        "requests": {
            "safety_and_forecast": {
                "value": {
                    "objective": "Review wearable telemetry, audit safety language, and preview next trend-analysis actions.",
                    "selected_tools": ["clinical_safety_audit", "timeseries_forecast_preview"],
                    "mode": "dry_run",
                    "include_web_search": False,
                    "include_file_search": False,
                }
            },
            "remote_mcp_preview": {
                "value": {
                    "objective": "Preview ToolBox routing through a governed FHIR MCP connector.",
                    "selected_tools": ["clinical_safety_audit"],
                    "mode": "dry_run",
                    "include_remote_mcp": True,
                    "remote_mcp_connector_keys": ["fhir-sandbox"],
                }
            },
        },
        "responses": {
            "payload": {
                "value": {
                    "run_id": "toolbox-agent-example",
                    "status": "dry_run_preview",
                    "responses_payload": {
                        "model": "gpt-5.5",
                        "input": [{"role": "user", "content": "Review telemetry."}],
                        "tools": [{"type": "function", "name": "clinical_safety_audit"}],
                    },
                }
            }
        },
    },
    ("/api/openai-toolbox/responses/runs", "post"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "Create ToolBox Responses run",
        "description": "Creates a dry-run preview or executes a live Responses API call only when explicit execute mode and OPENAI_API_KEY are configured.",
        "requests": {
            "dry_run": {
                "value": {
                    "objective": "Build a governed ToolBox plan for CGM and ECG support analysis.",
                    "selected_tools": ["cgm_glucose_trend", "biopatch_ecg_analyze"],
                    "mode": "dry_run",
                }
            },
            "execute_requires_key": {
                "value": {
                    "objective": "Run ToolBox orchestrator with approved safety and telemetry tools.",
                    "selected_tools": ["clinical_safety_audit"],
                    "mode": "execute",
                    "background": True,
                }
            },
        },
        "responses": {
            "dry_run": {"value": {"run_id": "toolbox-agent-example", "status": "dry_run_preview"}},
            "missing_api_key": {
                "value": {
                    "detail": "OPENAI_API_KEY is required for execute mode; use dry_run to preview ToolBox Responses payloads."
                }
            },
        },
    },
    ("/api/openai-toolbox/mcp/call", "post"): {
        "tags": ["OpenAI ToolBox"],
        "summary": "Call MCP-style ToolBox tool",
        "description": "Executes a ToolBox function through the MCP-style call envelope.",
        "requests": {
            "forecast": {
                "value": {
                    "name": "timeseries_forecast_preview",
                    "arguments": {"history": [25.3, 26.8, 24.1, 20.7], "horizon": 5, "metric_type": "seizure_spikes"},
                }
            }
        },
        "responses": {
            "mcp_result": {
                "value": {
                    "content": [{"type": "text", "text": "{\"status\":\"completed\"}"}],
                    "structuredContent": {"tool_name": "timeseries_forecast_preview", "status": "completed"},
                    "isError": False,
                }
            }
        },
    },
}


def _api_category(path: str, method: str) -> tuple[list[str], str]:
    if path == "/health":
        return ["Health"], "Gateway health and operational status endpoint."
    if "/auth/" in path or path == "/api/admin/sign-in":
        return ["Authentication"], "Local administrator authentication endpoint."
    if path.startswith("/api/wearables"):
        return ["Wearables"], "Wearable adapter, sample, or ingest endpoint."
    if path.startswith("/api/ai-agents"):
        return ["AI Agent Orchestration"], "Agent orchestration catalog, dry-run preview, or run history endpoint."
    if path.startswith("/api/ai-tunings"):
        return ["AI Tuning"], "Governed AI tuning capability or tuning plan endpoint."
    if path.startswith("/api/openai-toolbox"):
        return ["OpenAI ToolBox"], "OpenAI-compatible function tool, execution preview, or MCP bridge endpoint."
    if path.startswith("/api/runtime"):
        return ["Runtime Samples"], "Runtime inspection or seeded sample execution endpoint."
    if path.startswith("/api/data-preparation/intake"):
        return ["Data Intake"], "Governed public healthcare dataset intake endpoint."
    if path.startswith("/api/data-preparation/profiling"):
        return ["Data Profiling"], "Data profiling and quality validation endpoint."
    if path.startswith("/api/data-preparation/classification") or "ontology-suggestions" in path:
        return ["Semantic Classification"], "Semantic classification and ontology binding endpoint."
    if path.startswith("/api/data-preparation/entity-resolution") or "canonical-bundle" in path:
        return ["Entity Resolution"], "Entity resolution and harmonization endpoint."
    if "/verify-" in path or path.endswith("/audit"):
        return ["Human Review"], "Human review and audit endpoint."
    if path.startswith("/api/data-preparation"):
        return ["Data Preparation"], "Healthcare data preparation endpoint."
    return ["Catalog"], "Gateway catalog and service discovery endpoint."


def _sample_response_for(path: str, method: str) -> dict[str, object]:
    tags, description = _api_category(path, method)
    return {
        "example": {
            "summary": f"{tags[0]} response",
            "description": description,
            "value": {"message": "See endpoint-specific examples or execute the request against the local gateway."},
        }
    }


def _apply_examples(operation: dict[str, object], details: dict[str, object], path: str, method: str) -> None:
    request_examples = details.get("requests")
    if request_examples:
        operation.setdefault("requestBody", {}).setdefault("content", {}).setdefault("application/json", {})[
            "examples"
        ] = request_examples

    response_examples = details.get("responses") or _sample_response_for(path, method)
    responses = operation.setdefault("responses", {})
    success_response = responses.setdefault("200", {"description": "Successful response"})
    success_response.setdefault("content", {}).setdefault("application/json", {})["examples"] = response_examples


def custom_openapi() -> dict[str, object]:
    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title="NeuroEngine API Gateway",
        version="0.1.0",
        summary="Gateway API for NeuroEngine clinical AI, wearable, and healthcare data-preparation services.",
        description=(
            "Interactive API documentation for NeuroEngine. Use this page to test local administrator sign-in, "
            "clinical AI service runtime samples, wearable adapter ingestion, and the public healthcare data "
            "preparation pipeline from intake through profiling, semantic classification, entity resolution, "
            "human review, audit, and canonical bundle inspection."
        ),
        routes=app.routes,
        tags=OPENAPI_TAGS,
    )
    schema["servers"] = [
        {"url": "http://localhost:8052", "description": "Local gateway"},
        {"url": "http://127.0.0.1:8052", "description": "Local gateway loopback"},
    ]
    schema["x-neuroengine-docs"] = {
        "frontend": "http://localhost:8051",
        "gateway": "http://localhost:8052",
        "recommended_flow": [
            "List datasets",
            "Inspect intake readiness",
            "Create and review intake job",
            "Generate profiling report",
            "Generate semantic classification report",
            "Generate entity resolution report",
            "Create pipeline run",
            "Review activity inputs and outputs",
            "Inspect audit trail and canonical bundle",
        ],
    }

    for path, methods in schema.get("paths", {}).items():
        for method, operation in methods.items():
            if method not in {"get", "post", "put", "patch", "delete"}:
                continue
            details = OPENAPI_DETAILS.get((path, method), {})
            tags, default_description = _api_category(path, method)
            operation["tags"] = details.get("tags", tags)
            operation["summary"] = details.get("summary", operation.get("summary", path))
            operation["description"] = details.get("description", default_description)
            _apply_examples(operation, details, path, method)

    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi
