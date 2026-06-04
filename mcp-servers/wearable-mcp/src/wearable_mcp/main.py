from fastapi import FastAPI

from wearable_mcp.models import WearableConnectionProfile
from wearable_mcp.service import WearableMCPService

app = FastAPI(
    title="NeuroEngine Wearable MCP",
    version="0.1.0",
    summary="Wearable adapter normalization and ingest service for NeuroEngine",
)

service = WearableMCPService()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "wearable-mcp"}


@app.get("/adapters")
async def list_adapters() -> list[dict[str, object]]:
    return service.list_adapters()


@app.post("/normalize/{vendor_key}")
async def normalize_payload(
    vendor_key: str,
    payload: dict[str, object],
    profile: WearableConnectionProfile,
) -> dict[str, object]:
    return service.normalize(vendor_key, payload, profile).model_dump()


@app.post("/ingest/{vendor_key}")
async def ingest_payload(
    vendor_key: str,
    payload: dict[str, object],
    profile: WearableConnectionProfile,
) -> dict[str, object]:
    return service.ingest(vendor_key, payload, profile)
