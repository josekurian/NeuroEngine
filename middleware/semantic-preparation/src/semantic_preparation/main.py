from fastapi import FastAPI

from semantic_preparation.models import (
    CanonicalBundle,
    DatasetIntakeJob,
    DatasetIntakeReadiness,
    DatasetIntakeRequest,
    DatasetProfileRequest,
    DatasetProfilingReport,
    DatasetProfile,
    EntityResolutionReport,
    EntityResolutionRequest,
    EntitySummary,
    LabelingReport,
    LabelingRequest,
    OntologySuggestion,
    PipelineActivityDefinition,
    PipelineRunAuditEvent,
    PipelineRunPreview,
    PipelineRunRequest,
    PipelineRunSummary,
    SemanticClassificationReport,
    SemanticClassificationRequest,
    VerificationRequest,
)
from semantic_preparation.service import SemanticPreparationStore

store = SemanticPreparationStore()

app = FastAPI(
    title="NeuroEngine Semantic Preparation",
    version="0.1.0",
    summary="Dataset registry and configurable preparation pipeline for healthcare data readiness",
)


@app.get("/health")
async def health() -> dict[str, str | int]:
    return {"status": "ok", "service": "semantic-preparation", "port": 8066}


@app.get("/datasets", response_model=list[DatasetProfile])
async def list_datasets() -> list[DatasetProfile]:
    return store.list_datasets()


@app.get("/datasets/{dataset_id}", response_model=DatasetProfile)
async def get_dataset(dataset_id: str) -> DatasetProfile:
    return store.get_dataset(dataset_id)


@app.get("/datasets/{dataset_id}/entity-summary", response_model=EntitySummary)
async def get_entity_summary(dataset_id: str) -> EntitySummary:
    return store.get_entity_summary(dataset_id)


@app.get("/datasets/{dataset_id}/ontology-suggestions", response_model=list[OntologySuggestion])
async def get_ontology_suggestions(dataset_id: str) -> list[OntologySuggestion]:
    return store.get_ontology_suggestions(dataset_id)


@app.get("/datasets/{dataset_id}/intake-readiness", response_model=DatasetIntakeReadiness)
async def get_intake_readiness(dataset_id: str) -> DatasetIntakeReadiness:
    return store.get_intake_readiness(dataset_id)


@app.get("/intake/jobs", response_model=list[DatasetIntakeJob])
async def list_intake_jobs() -> list[DatasetIntakeJob]:
    return store.list_intake_jobs()


@app.post("/intake/jobs", response_model=DatasetIntakeJob)
async def create_intake_job(request: DatasetIntakeRequest) -> DatasetIntakeJob:
    return store.create_intake_job(request)


@app.post("/intake/jobs/{intake_id}/review", response_model=DatasetIntakeJob)
async def review_intake_job(intake_id: str, request: VerificationRequest) -> DatasetIntakeJob:
    return store.review_intake_job(intake_id, request.reviewer_id, request.decision, request.notes)


@app.get("/profiling/reports", response_model=list[DatasetProfilingReport])
async def list_profiling_reports() -> list[DatasetProfilingReport]:
    return store.list_profiling_reports()


@app.post("/profiling/reports", response_model=DatasetProfilingReport)
async def create_profiling_report(request: DatasetProfileRequest) -> DatasetProfilingReport:
    return store.create_profiling_report(request)


@app.get("/classification/reports", response_model=list[SemanticClassificationReport])
async def list_classification_reports() -> list[SemanticClassificationReport]:
    return store.list_classification_reports()


@app.post("/classification/reports", response_model=SemanticClassificationReport)
async def create_classification_report(request: SemanticClassificationRequest) -> SemanticClassificationReport:
    return store.create_classification_report(request)


@app.get("/entity-resolution/reports", response_model=list[EntityResolutionReport])
async def list_entity_resolution_reports() -> list[EntityResolutionReport]:
    return store.list_entity_resolution_reports()


@app.post("/entity-resolution/reports", response_model=EntityResolutionReport)
async def create_entity_resolution_report(request: EntityResolutionRequest) -> EntityResolutionReport:
    return store.create_entity_resolution_report(request)


@app.get("/labeling/reports", response_model=list[LabelingReport])
async def list_labeling_reports() -> list[LabelingReport]:
    return store.list_labeling_reports()


@app.post("/labeling/reports", response_model=LabelingReport)
async def create_labeling_report(request: LabelingRequest) -> LabelingReport:
    return store.create_labeling_report(request)


@app.get("/pipeline/activities", response_model=list[PipelineActivityDefinition])
async def list_pipeline_activities() -> list[PipelineActivityDefinition]:
    return store.list_activity_definitions()


@app.get("/pipeline/runs", response_model=list[PipelineRunSummary])
async def list_runs() -> list[PipelineRunSummary]:
    return store.list_runs()


@app.post("/pipeline/runs/preview", response_model=PipelineRunPreview)
async def preview_run(request: PipelineRunRequest) -> PipelineRunPreview:
    return store.preview_run(request)


@app.post("/pipeline/runs", response_model=PipelineRunSummary)
async def create_run(request: PipelineRunRequest) -> PipelineRunSummary:
    return store.create_run(request)


@app.get("/pipeline/runs/{run_id}", response_model=PipelineRunSummary)
async def get_run(run_id: str) -> PipelineRunSummary:
    return store.get_run(run_id)


@app.get("/pipeline/runs/{run_id}/audit", response_model=list[PipelineRunAuditEvent])
async def get_run_audit(run_id: str) -> list[PipelineRunAuditEvent]:
    return store.get_run_audit(run_id)


@app.get("/pipeline/runs/{run_id}/canonical-bundle", response_model=CanonicalBundle)
async def get_canonical_bundle(run_id: str) -> CanonicalBundle:
    return store.get_canonical_bundle(run_id)


@app.post("/pipeline/runs/{run_id}/activities/{activity_key}/verify-input", response_model=PipelineRunSummary)
async def verify_input(run_id: str, activity_key: str, request: VerificationRequest) -> PipelineRunSummary:
    return store.verify_input(run_id, activity_key, request.reviewer_id, request.decision, request.notes)


@app.post("/pipeline/runs/{run_id}/activities/{activity_key}/verify-output", response_model=PipelineRunSummary)
async def verify_output(run_id: str, activity_key: str, request: VerificationRequest) -> PipelineRunSummary:
    return store.verify_output(run_id, activity_key, request.reviewer_id, request.decision, request.notes)
