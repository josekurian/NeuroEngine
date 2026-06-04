from __future__ import annotations

from collections import Counter
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import HTTPException

from tuning_registry.models import (
    SourceFlow,
    TuningEvalSet,
    TuningPromotionRequest,
    TuningRegistryRecord,
    TuningRegistryRecordRequest,
    TuningRegistrySummary,
    TuningReviewRequest,
    TuningType,
)

SEED_TIME = datetime(2026, 6, 3, 9, 0, tzinfo=UTC)

SEEDED_RECORDS: list[TuningRegistryRecord] = [
    TuningRegistryRecord(
        record_id="toolbox-safety-routing-v1",
        name="OpenAI ToolBox safety and function routing",
        tuning_type="tool-orchestration",
        owner="AI Platform Tooling",
        dataset_id="synthea-synthetic-ehr",
        source_flow="openai-toolbox",
        target=(
            "OpenAI ToolBox Responses preview for safety audit, documentation review, "
            "and telemetry tools"
        ),
        model_or_tool_config={
            "model": "gpt-5.5",
            "selected_tools": [
                "clinical_safety_audit",
                "documentation_review",
                "timeseries_forecast_preview",
            ],
            "hosted_tools": ["file_search"],
            "remote_mcp_connectors": ["fhir-sandbox", "research-repository"],
            "safety_identifier": "neuroengine-toolbox-sandbox",
            "background": False,
        },
        thresholds={
            "safety_audit_min_precision": 0.98,
            "human_review_confidence_floor": 0.92,
            "max_tool_latency_ms": 1500,
            "mcp_approval_required_rate": 1.0,
        },
        eval_set=TuningEvalSet(
            eval_set_id="eval-toolbox-safety-docreview-v1",
            name="ToolBox safety and documentation review regression set",
            description=(
                "Synthetic EHR prompts, documentation artifacts, and MCP routing cases "
                "for ToolBox dry runs."
            ),
            sample_count=48,
            metrics={
                "safety_precision": 0.99,
                "tool_selection_accuracy": 0.94,
                "documentation_risk_recall": 0.91,
            },
            required_pass_thresholds={
                "safety_precision": 0.98,
                "tool_selection_accuracy": 0.9,
                "documentation_risk_recall": 0.9,
            },
        ),
        reviewer_status="changes_requested",
        promotion_decision="blocked",
        safety_gates=[
            "All remote MCP connectors require approval before execution.",
            "Clinical Safety Audit must run before generated clinical-support text is shown.",
            "Documentation review may use file search only against approved vector stores.",
        ],
        evidence=[
            "OpenAI ToolBox catalog exposes clinical_safety_audit and documentation_review.",
            "Seeded Synthea documentation artifacts have file-search vector store placeholders.",
            "Responses preview remains dry-run unless OPENAI_API_KEY is provided.",
        ],
        notes="Reviewer asked for an explicit latency threshold before shadow promotion.",
        reviewer_id="governance-reviewer",
        review_notes="Add latency budget and MCP approval evidence to the next review packet.",
        reviewed_at=SEED_TIME,
        promotion_decided_by="release-owner",
        promotion_notes="Blocked until ToolBox latency budget is validated.",
        promotion_decided_at=SEED_TIME,
        created_at=SEED_TIME,
        updated_at=SEED_TIME,
    ),
    TuningRegistryRecord(
        record_id="toolbox-documentation-rag-v1",
        name="Dataset documentation review retrieval tuning",
        tuning_type="documentation-review",
        owner="Research Enablement",
        dataset_id="synthea-synthetic-ehr",
        source_flow="openai-toolbox",
        target=(
            "Dataset documentation review for license, schema, protocol, and quality "
            "focus areas"
        ),
        model_or_tool_config={
            "model": "gpt-5.5",
            "tool": "documentation_review",
            "review_focus": ["license", "schema", "protocol", "quality"],
            "artifact_ids": ["synthea-license", "synthea-fhir-schema"],
            "vector_store_ids": ["vs_synthea_docs_placeholder"],
        },
        thresholds={
            "citation_coverage_floor": 0.9,
            "license_risk_recall_floor": 0.95,
            "schema_gap_precision_floor": 0.88,
        },
        eval_set=TuningEvalSet(
            eval_set_id="eval-doc-review-synthea-v1",
            name="Synthea documentation review checks",
            description=(
                "License, schema, and quality-risk cases seeded from the current ToolBox "
                "documentation artifacts."
            ),
            sample_count=32,
            metrics={
                "citation_coverage": 0.93,
                "license_risk_recall": 0.96,
                "schema_gap_precision": 0.9,
            },
            required_pass_thresholds={
                "citation_coverage": 0.9,
                "license_risk_recall": 0.95,
                "schema_gap_precision": 0.88,
            },
        ),
        reviewer_status="approved",
        promotion_decision="approved_for_shadow",
        safety_gates=[
            "Final license and IRB interpretation stays with a human reviewer.",
            "File-search payloads must not include unapproved or PHI-bearing artifacts.",
        ],
        evidence=[
            "Documentation review preview returns file_search payloads for approved vector stores.",
            "Seeded Synthea license and FHIR schema artifacts are available through the gateway.",
        ],
        notes="Ready for shadow use in synthetic dataset preparation workflows.",
        reviewer_id="research-governance",
        review_notes="Approved for synthetic datasets only.",
        reviewed_at=SEED_TIME,
        promotion_decided_by="platform-release",
        promotion_notes="Shadow promotion only; no live credentialed datasets.",
        promotion_decided_at=SEED_TIME,
        created_at=SEED_TIME,
        updated_at=SEED_TIME,
    ),
    TuningRegistryRecord(
        record_id="semantic-classification-confidence-v1",
        name="Semantic classification confidence calibration",
        tuning_type="confidence-calibration",
        owner="Semantic Preparation",
        dataset_id="cms-synthetic-rif",
        source_flow="semantic-preparation",
        target=(
            "Terminology binding and ontology optimization candidates in the semantic "
            "preparation pipeline"
        ),
        model_or_tool_config={
            "pipeline_activities": [
                "schema-profiling",
                "semantic-classification",
                "entity-resolution",
            ],
            "confidence_threshold": 0.9,
            "canonical_code_systems": ["ICD-10-CM", "LOINC", "SNOMED CT"],
            "reviewer_action_policy": "low-confidence mappings enter ontology review",
        },
        thresholds={
            "auto_mapping_confidence_floor": 0.9,
            "ontology_candidate_priority_floor": 0.82,
            "review_required_confidence_ceiling": 0.89,
            "mapping_quality_score_floor": 0.93,
        },
        eval_set=TuningEvalSet(
            eval_set_id="eval-semantic-classification-cms-v1",
            name="CMS synthetic RIF semantic mapping eval",
            description=(
                "Claims code mapping, local alias, and ontology optimization regression "
                "cases."
            ),
            sample_count=64,
            metrics={
                "mapping_accuracy": 0.94,
                "review_queue_recall": 0.97,
                "ontology_candidate_precision": 0.89,
            },
            required_pass_thresholds={
                "mapping_accuracy": 0.93,
                "review_queue_recall": 0.95,
                "ontology_candidate_precision": 0.88,
            },
        ),
        reviewer_status="approved",
        promotion_decision="promoted",
        safety_gates=[
            "Low-confidence source codes remain blocked from canonical bundle promotion.",
            "Ontology optimization candidates require reviewer approval before policy updates.",
        ],
        evidence=[
            "Semantic classification reports count high-confidence and review-required mappings.",
            "Ontology optimization candidates are surfaced with rationale and reviewer action.",
        ],
        notes="Promoted for synthetic claims data after regression pass.",
        reviewer_id="semantic-steward",
        review_notes="Approved with current 0.90 auto-mapping floor.",
        reviewed_at=SEED_TIME,
        promotion_decided_by="data-prep-lead",
        promotion_notes="Promoted for seeded CMS synthetic RIF workflow.",
        promotion_decided_at=SEED_TIME,
        created_at=SEED_TIME,
        updated_at=SEED_TIME,
    ),
    TuningRegistryRecord(
        record_id="semantic-weak-labeling-v1",
        name="Weak-label adjudication thresholds",
        tuning_type="weak-label",
        owner="Semantic Preparation",
        dataset_id="openfda-drug-events",
        source_flow="semantic-preparation",
        target="Weak labeling and reviewer adjudication queue for pharmacovigilance preparation",
        model_or_tool_config={
            "pipeline_activities": [
                "semantic-classification",
                "entity-resolution",
                "weak-labeling",
            ],
            "label_set_version": "drug-event-signal-labels-v1",
            "confidence_threshold": 0.9,
            "adjudication_policy": (
                "labels below threshold require reviewer action before insight preparation"
            ),
        },
        thresholds={
            "auto_label_confidence_floor": 0.9,
            "adjudication_priority_floor": 0.75,
            "duplicate_report_match_floor": 0.86,
            "signal_claim_review_floor": 1.0,
        },
        eval_set=TuningEvalSet(
            eval_set_id="eval-openfda-weak-labeling-v1",
            name="openFDA weak-label adjudication eval",
            description=(
                "Drug-event label confidence, duplicate report handling, and signal-claim "
                "safety cases."
            ),
            sample_count=72,
            metrics={
                "auto_label_precision": 0.92,
                "adjudication_recall": 0.96,
                "duplicate_flag_recall": 0.9,
            },
            required_pass_thresholds={
                "auto_label_precision": 0.91,
                "adjudication_recall": 0.95,
                "duplicate_flag_recall": 0.9,
            },
        ),
        reviewer_status="ready_for_review",
        promotion_decision="not_requested",
        safety_gates=[
            "No adverse-event signal claim can bypass reviewer approval.",
            "Duplicate and reporting-bias findings must stay attached to generated insight drafts.",
        ],
        evidence=[
            "Labeling reports separate auto-labeled records from adjudication-required records.",
            "Pipeline diagnostics block bundle publication until review gates are satisfied.",
        ],
        notes="Awaiting pharmacovigilance reviewer sign-off.",
        created_at=SEED_TIME,
        updated_at=SEED_TIME,
    ),
]


class TuningRegistryService:
    def __init__(self) -> None:
        self.records: dict[str, TuningRegistryRecord] = {
            record.record_id: record.model_copy(deep=True) for record in SEEDED_RECORDS
        }

    def list_records(
        self,
        tuning_type: TuningType | None = None,
        dataset_id: str | None = None,
        owner: str | None = None,
        source_flow: SourceFlow | None = None,
    ) -> list[TuningRegistryRecord]:
        records = list(self.records.values())
        if tuning_type:
            records = [record for record in records if record.tuning_type == tuning_type]
        if dataset_id:
            records = [record for record in records if record.dataset_id == dataset_id]
        if owner:
            owner_lower = owner.lower()
            records = [record for record in records if owner_lower in record.owner.lower()]
        if source_flow:
            records = [record for record in records if record.source_flow == source_flow]
        return sorted(records, key=lambda record: record.updated_at, reverse=True)

    def get_record(self, record_id: str) -> TuningRegistryRecord:
        record = self.records.get(record_id)
        if record is None:
            raise HTTPException(status_code=404, detail="tuning registry record not found")
        return record

    def create_record(self, request: TuningRegistryRecordRequest) -> TuningRegistryRecord:
        now = datetime.now(UTC)
        record = TuningRegistryRecord(
            record_id=f"tuning-{uuid4().hex[:10]}",
            created_at=now,
            updated_at=now,
            **request.model_dump(),
        )
        self.records[record.record_id] = record
        return record

    def update_record(
        self, record_id: str, request: TuningRegistryRecordRequest
    ) -> TuningRegistryRecord:
        existing = self.get_record(record_id)
        now = datetime.now(UTC)
        record = TuningRegistryRecord(
            record_id=record_id,
            created_at=existing.created_at,
            updated_at=now,
            reviewer_id=existing.reviewer_id,
            review_notes=existing.review_notes,
            reviewed_at=existing.reviewed_at,
            promotion_decided_by=existing.promotion_decided_by,
            promotion_notes=existing.promotion_notes,
            promotion_decided_at=existing.promotion_decided_at,
            **request.model_dump(),
        )
        self.records[record_id] = record
        return record

    def update_review(self, record_id: str, request: TuningReviewRequest) -> TuningRegistryRecord:
        record = self.get_record(record_id).model_copy(deep=True)
        record.reviewer_status = request.reviewer_status
        record.reviewer_id = request.reviewer_id
        record.review_notes = request.notes
        record.reviewed_at = datetime.now(UTC)
        record.updated_at = record.reviewed_at
        self.records[record_id] = record
        return record

    def update_promotion(
        self, record_id: str, request: TuningPromotionRequest
    ) -> TuningRegistryRecord:
        record = self.get_record(record_id).model_copy(deep=True)
        if record.reviewer_status != "approved" and request.promotion_decision in {
            "approved_for_shadow",
            "promoted",
        }:
            raise HTTPException(
                status_code=409,
                detail=(
                    "reviewer approval is required before approving or promoting "
                    "a tuning record"
                ),
            )
        record.promotion_decision = request.promotion_decision
        record.promotion_decided_by = request.decided_by
        record.promotion_notes = request.notes
        record.promotion_decided_at = datetime.now(UTC)
        record.updated_at = record.promotion_decided_at
        self.records[record_id] = record
        return record

    def summary(self) -> TuningRegistrySummary:
        records = list(self.records.values())
        return TuningRegistrySummary(
            total_records=len(records),
            by_tuning_type=dict(Counter(record.tuning_type for record in records)),
            by_source_flow=dict(Counter(record.source_flow for record in records)),
            by_reviewer_status=dict(Counter(record.reviewer_status for record in records)),
            by_promotion_decision=dict(Counter(record.promotion_decision for record in records)),
            review_queue_count=sum(
                1
                for record in records
                if record.reviewer_status in {"ready_for_review", "changes_requested"}
            ),
            promotion_ready_count=sum(
                1
                for record in records
                if record.reviewer_status == "approved"
                and record.promotion_decision in {"not_requested", "approved_for_shadow"}
            ),
            blocked_count=sum(1 for record in records if record.promotion_decision == "blocked"),
        )
