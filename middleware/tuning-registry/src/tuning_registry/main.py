from fastapi import FastAPI

from tuning_registry.models import (
    SourceFlow,
    TuningPromotionRequest,
    TuningRegistryRecord,
    TuningRegistryRecordRequest,
    TuningRegistrySummary,
    TuningReviewRequest,
    TuningType,
)
from tuning_registry.service import TuningRegistryService

store = TuningRegistryService()

app = FastAPI(
    title="NeuroEngine AI Tuning Registry",
    version="0.1.0",
    summary="Governed registry for tuning records, review state, and promotion decisions",
)


@app.get("/health")
async def health() -> dict[str, str | int]:
    return {"status": "ok", "service": "tuning-registry", "port": 8069}


@app.get("/records", response_model=list[TuningRegistryRecord])
async def list_records(
    tuning_type: TuningType | None = None,
    dataset_id: str | None = None,
    owner: str | None = None,
    source_flow: SourceFlow | None = None,
) -> list[TuningRegistryRecord]:
    return store.list_records(
        tuning_type=tuning_type, dataset_id=dataset_id, owner=owner, source_flow=source_flow
    )


@app.get("/records/summary", response_model=TuningRegistrySummary)
async def get_summary() -> TuningRegistrySummary:
    return store.summary()


@app.get("/records/{record_id}", response_model=TuningRegistryRecord)
async def get_record(record_id: str) -> TuningRegistryRecord:
    return store.get_record(record_id)


@app.post("/records", response_model=TuningRegistryRecord)
async def create_record(request: TuningRegistryRecordRequest) -> TuningRegistryRecord:
    return store.create_record(request)


@app.put("/records/{record_id}", response_model=TuningRegistryRecord)
async def update_record(
    record_id: str, request: TuningRegistryRecordRequest
) -> TuningRegistryRecord:
    return store.update_record(record_id, request)


@app.post("/records/{record_id}/review", response_model=TuningRegistryRecord)
async def update_review(record_id: str, request: TuningReviewRequest) -> TuningRegistryRecord:
    return store.update_review(record_id, request)


@app.post("/records/{record_id}/promotion", response_model=TuningRegistryRecord)
async def update_promotion(record_id: str, request: TuningPromotionRequest) -> TuningRegistryRecord:
    return store.update_promotion(record_id, request)
