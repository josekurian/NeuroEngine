from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

TuningType = Literal[
    "tool-orchestration",
    "documentation-review",
    "confidence-calibration",
    "weak-label",
    "entity-resolution",
    "prompt-policy",
    "rag-retrieval",
    "eval-driven",
    "safety-guardrail",
    "cost-latency",
]
SourceFlow = Literal[
    "openai-toolbox",
    "semantic-preparation",
    "agent-orchestration",
    "clinical-service",
    "platform",
]
ReviewerStatus = Literal[
    "not_started", "ready_for_review", "approved", "changes_requested", "rejected"
]
PromotionDecision = Literal[
    "not_requested",
    "blocked",
    "approved_for_shadow",
    "promoted",
    "rolled_back",
]


class TuningEvalSet(BaseModel):
    eval_set_id: str
    name: str
    description: str
    sample_count: int
    metrics: dict[str, float] = Field(default_factory=dict)
    required_pass_thresholds: dict[str, float] = Field(default_factory=dict)


class TuningRegistryRecord(BaseModel):
    record_id: str
    name: str
    tuning_type: TuningType
    owner: str
    dataset_id: str
    source_flow: SourceFlow
    target: str
    model_or_tool_config: dict[str, Any] = Field(default_factory=dict)
    thresholds: dict[str, float] = Field(default_factory=dict)
    eval_set: TuningEvalSet
    reviewer_status: ReviewerStatus = "ready_for_review"
    promotion_decision: PromotionDecision = "not_requested"
    safety_gates: list[str] = Field(default_factory=list)
    evidence: list[str] = Field(default_factory=list)
    notes: str | None = None
    reviewer_id: str | None = None
    review_notes: str | None = None
    reviewed_at: datetime | None = None
    promotion_decided_by: str | None = None
    promotion_notes: str | None = None
    promotion_decided_at: datetime | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class TuningRegistryRecordRequest(BaseModel):
    name: str
    tuning_type: TuningType
    owner: str
    dataset_id: str
    source_flow: SourceFlow
    target: str
    model_or_tool_config: dict[str, Any] = Field(default_factory=dict)
    thresholds: dict[str, float] = Field(default_factory=dict)
    eval_set: TuningEvalSet
    reviewer_status: ReviewerStatus = "ready_for_review"
    promotion_decision: PromotionDecision = "not_requested"
    safety_gates: list[str] = Field(default_factory=list)
    evidence: list[str] = Field(default_factory=list)
    notes: str | None = None


class TuningReviewRequest(BaseModel):
    reviewer_id: str
    reviewer_status: ReviewerStatus
    notes: str | None = None


class TuningPromotionRequest(BaseModel):
    decided_by: str
    promotion_decision: PromotionDecision
    notes: str | None = None


class TuningRegistrySummary(BaseModel):
    total_records: int
    by_tuning_type: dict[str, int]
    by_source_flow: dict[str, int]
    by_reviewer_status: dict[str, int]
    by_promotion_decision: dict[str, int]
    review_queue_count: int
    promotion_ready_count: int
    blocked_count: int
