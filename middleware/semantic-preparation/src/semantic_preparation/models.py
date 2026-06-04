from __future__ import annotations

from datetime import datetime, UTC
from typing import Literal

from pydantic import BaseModel, Field


ActivityStatus = Literal[
    "pending",
    "ready_for_input_review",
    "input_verified",
    "input_changes_requested",
    "input_rejected",
    "skipped",
    "completed",
    "output_verified",
    "output_changes_requested",
    "output_rejected",
]
ReviewDecision = Literal["approved", "rejected", "changes_requested"]
IntakeStatus = Literal["ready_for_review", "approved", "changes_requested", "rejected"]


class DatasetSource(BaseModel):
    key: str
    label: str
    category: str
    access_mode: str
    download_url: str
    license_type: str
    format: str | None = None
    notes: str | None = None


class DatasetProfile(BaseModel):
    id: str
    name: str
    domain: str
    description: str
    sources: list[DatasetSource]
    tags: list[str] = Field(default_factory=list)
    public_access: bool = True
    access_notes: str | None = None
    data_modalities: list[str] = Field(default_factory=list)
    insight_goals: list[str] = Field(default_factory=list)
    preparation_focus: list[str] = Field(default_factory=list)
    ai_experiment_areas: list[str] = Field(default_factory=list)
    recommended_pipeline: list[str] = Field(default_factory=list)
    available_activities: list[str]


class SourceRecord(BaseModel):
    source_record_id: str
    patient_source_id: str
    encounter_source_id: str
    code_system: str
    code_value: str
    code_display: str
    measurement_name: str
    measurement_value: float
    measurement_unit: str
    observed_at: str


class PipelineActivityDefinition(BaseModel):
    key: str
    label: str
    required: bool = False
    depends_on: list[str] = Field(default_factory=list)
    input_artifacts: list[str] = Field(default_factory=list)
    output_artifacts: list[str] = Field(default_factory=list)


class DatasetIntakeReadiness(BaseModel):
    dataset_id: str
    source_count: int
    access_modes: list[str]
    expected_formats: list[str]
    readiness_status: str
    required_controls: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    recommended_next_steps: list[str] = Field(default_factory=list)


class DatasetIntakeRequest(BaseModel):
    dataset_id: str
    source_key: str | None = None
    requested_by: str = "platform-operator"
    intended_use: str = "public healthcare AI experimentation"
    local_landing_zone: str | None = None


class DatasetIntakeJob(BaseModel):
    intake_id: str
    dataset_id: str
    source_key: str
    requested_by: str
    intended_use: str
    local_landing_zone: str | None = None
    status: IntakeStatus = "ready_for_review"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    source_url: str
    expected_format: str | None = None
    required_controls: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    expected_artifacts: list[str] = Field(default_factory=list)
    reviewer_id: str | None = None
    reviewer_notes: str | None = None


class DatasetProfileRequest(BaseModel):
    dataset_id: str
    requested_by: str = "platform-operator"
    include_sample_records: bool = True


class DatasetQualityFinding(BaseModel):
    severity: str
    dimension: str
    message: str
    recommended_action: str


class DatasetProfilingReport(BaseModel):
    profile_id: str
    dataset_id: str
    requested_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    modality_summary: list[str] = Field(default_factory=list)
    source_summary: list[str] = Field(default_factory=list)
    sample_record_count: int = 0
    entity_summary: EntitySummary | None = None
    quality_score: float
    findings: list[DatasetQualityFinding] = Field(default_factory=list)
    recommended_pipeline: list[str] = Field(default_factory=list)
    human_review_required: bool = True
    next_actions: list[str] = Field(default_factory=list)


class SemanticClassificationRequest(BaseModel):
    dataset_id: str
    requested_by: str = "platform-operator"
    confidence_threshold: float = 0.9


class SemanticMappingCandidate(BaseModel):
    source_system: str
    source_code: str
    source_display: str
    canonical_code: str
    canonical_display: str
    confidence: float
    status: str
    evidence: list[str] = Field(default_factory=list)
    reviewer_action: str


class OntologyOptimizationCandidate(BaseModel):
    alias: str
    proposed_canonical_code: str
    proposed_canonical_display: str
    priority: str
    rationale: str


class SemanticClassificationReport(BaseModel):
    classification_id: str
    dataset_id: str
    requested_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    mapping_count: int
    high_confidence_count: int
    review_required_count: int
    mappings: list[SemanticMappingCandidate] = Field(default_factory=list)
    ontology_optimization_candidates: list[OntologyOptimizationCandidate] = Field(default_factory=list)
    recommended_next_steps: list[str] = Field(default_factory=list)
    human_review_required: bool = True


class EntityResolutionRequest(BaseModel):
    dataset_id: str
    requested_by: str = "platform-operator"


class EntityLinkageGroup(BaseModel):
    entity_type: str
    canonical_id: str
    source_ids: list[str] = Field(default_factory=list)
    confidence: float
    status: str
    evidence: list[str] = Field(default_factory=list)
    reviewer_action: str


class HarmonizationFinding(BaseModel):
    severity: str
    dimension: str
    message: str
    recommended_action: str


class EntityResolutionReport(BaseModel):
    resolution_id: str
    dataset_id: str
    requested_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    source_patient_count: int
    canonical_patient_count: int
    source_encounter_count: int
    canonical_encounter_count: int
    resolved_observation_count: int
    linkage_groups: list[EntityLinkageGroup] = Field(default_factory=list)
    harmonization_findings: list[HarmonizationFinding] = Field(default_factory=list)
    canonical_preview: list[CanonicalObservation] = Field(default_factory=list)
    bundle_readiness_status: str
    recommended_next_steps: list[str] = Field(default_factory=list)
    human_review_required: bool = True


class LabelingRequest(BaseModel):
    dataset_id: str
    requested_by: str = "platform-operator"
    confidence_threshold: float = 0.9


class WeakLabelCandidate(BaseModel):
    label_id: str
    patient_key: str
    encounter_key: str
    label_name: str
    label_value: str
    confidence: float
    status: str
    evidence: list[str] = Field(default_factory=list)
    reviewer_action: str


class LabelAdjudicationItem(BaseModel):
    label_id: str
    priority: str
    reason: str
    recommended_action: str


class LabelingReport(BaseModel):
    labeling_id: str
    dataset_id: str
    requested_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    label_count: int
    auto_labeled_count: int
    adjudication_required_count: int
    labels: list[WeakLabelCandidate] = Field(default_factory=list)
    adjudication_queue: list[LabelAdjudicationItem] = Field(default_factory=list)
    label_set_version: str
    recommended_next_steps: list[str] = Field(default_factory=list)
    human_review_required: bool = True


class VerificationRecord(BaseModel):
    reviewer_id: str
    decision: ReviewDecision
    notes: str | None = None
    verified_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ActivityDiagnostics(BaseModel):
    blockers: list[str] = Field(default_factory=list)
    remediation_hints: list[str] = Field(default_factory=list)
    can_review_input: bool = True
    can_review_output: bool = False


class ActivityRun(BaseModel):
    key: str
    label: str
    status: ActivityStatus
    skipped: bool = False
    skip_reason: str | None = None
    depends_on: list[str] = Field(default_factory=list)
    diagnostics: ActivityDiagnostics = Field(default_factory=ActivityDiagnostics)
    input_verification: VerificationRecord | None = None
    output_verification: VerificationRecord | None = None
    input_artifacts: list[str] = Field(default_factory=list)
    output_artifacts: list[str] = Field(default_factory=list)


class PipelineRunRequest(BaseModel):
    dataset_id: str
    selected_activities: list[str] | None = None
    skipped_activities: dict[str, str] = Field(default_factory=dict)
    requested_by: str = "platform-operator"


class PipelineRunDiagnostics(BaseModel):
    bundle_ready: bool = False
    bundle_lock_reason: str = "Canonical bundle has not been evaluated."
    policy_violations: list[str] = Field(default_factory=list)
    remediation_hints: list[str] = Field(default_factory=list)


class PipelineRunSummary(BaseModel):
    run_id: str
    dataset_id: str
    requested_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    activities: list[ActivityRun]
    diagnostics: PipelineRunDiagnostics = Field(default_factory=PipelineRunDiagnostics)


class PipelineRunPreview(BaseModel):
    dataset_id: str
    requested_by: str
    activities: list[ActivityRun]
    diagnostics: PipelineRunDiagnostics = Field(default_factory=PipelineRunDiagnostics)


class PipelineRunAuditEvent(BaseModel):
    event_id: str
    run_id: str
    activity_key: str | None = None
    activity_label: str | None = None
    event_type: str
    actor_id: str
    occurred_at: datetime
    decision: ReviewDecision | None = None
    notes: str | None = None
    summary: str


class NormalizationEvidence(BaseModel):
    source_record_id: str
    original_code: str
    canonical_code: str
    original_unit: str
    canonical_unit: str
    transformation_notes: list[str] = Field(default_factory=list)


class CanonicalObservation(BaseModel):
    patient_key: str
    encounter_key: str
    concept_code: str
    concept_display: str
    measurement_name: str
    normalized_value: float
    normalized_unit: str
    observed_at: str
    provenance: NormalizationEvidence


class EntitySummary(BaseModel):
    patient_count: int
    encounter_count: int
    observation_count: int
    code_systems: list[str]
    canonical_concepts: list[str]


class CanonicalBundle(BaseModel):
    run_id: str
    dataset_id: str
    entity_summary: EntitySummary
    observations: list[CanonicalObservation]


class OntologySuggestion(BaseModel):
    alias: str
    canonical_code: str
    canonical_display: str
    confidence: float
    rationale: str


class VerificationRequest(BaseModel):
    reviewer_id: str
    decision: ReviewDecision = "approved"
    notes: str | None = None
