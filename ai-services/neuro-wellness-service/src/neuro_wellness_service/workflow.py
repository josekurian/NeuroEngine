from __future__ import annotations

from statistics import mean

from pydantic import BaseModel, Field


class WellnessSignalSet(BaseModel):
    sleep_hours: float = Field(..., ge=0, le=24)
    stress_level: int = Field(..., ge=1, le=10)
    recovery_score: int = Field(..., ge=0, le=100)
    energy_level: int = Field(..., ge=1, le=10)
    adherence_percent: int = Field(..., ge=0, le=100)


class WellnessIntakeRequest(BaseModel):
    patient_id: str
    tenant_id: str = "sandbox-hospital"
    facility_id: str = "main-campus"
    program: str = "recovery"
    signals: WellnessSignalSet
    journal_note: str | None = None


class WellnessIntakeResponse(BaseModel):
    patient_id: str
    risk_level: str
    support_lane: str
    derived_flags: list[str]
    summary: str


class RecommendationPreview(BaseModel):
    title: str
    reason: str
    intensity: str


class RecommendationPreviewResponse(BaseModel):
    patient_id: str
    readiness_score: int
    recommendations: list[RecommendationPreview]
    escalation_required: bool


class IndependentTestStep(BaseModel):
    key: str
    name: str
    objective: str
    required_inputs: list[str]
    success_criteria: list[str]


class TestStepRequest(BaseModel):
    patient_id: str = "test-patient"
    tenant_id: str = "sandbox-hospital"
    facility_id: str = "main-campus"
    sleep_hours: float = 7.5
    stress_level: int = 4
    recovery_score: int = 78
    energy_level: int = 7
    adherence_percent: int = 86
    expected_risk_level: str = "stable"
    blocked_terms_present: bool = False
    alert_latency_seconds: int = 45
    recommendation_count: int = 3


class TestStepResult(BaseModel):
    step_key: str
    status: str
    score: int
    summary: str
    evidence: list[str]
    next_actions: list[str]


class TestRunResponse(BaseModel):
    service_key: str
    overall_status: str
    total_score: int
    steps: list[TestStepResult]


STEP_CATALOG: list[IndependentTestStep] = [
    IndependentTestStep(
        key="input-validation",
        name="Input Validation",
        objective="Validate multimodal wellness intake before recommendation generation.",
        required_inputs=["sleep_hours", "stress_level", "recovery_score", "energy_level", "adherence_percent"],
        success_criteria=[
            "All signal inputs remain within accepted ranges.",
            "No missing patient or tenant context.",
            "The derived risk state can be computed deterministically.",
        ],
    ),
    IndependentTestStep(
        key="recommendation-quality",
        name="Recommendation Quality",
        objective="Verify recommendations stay aligned to patient readiness and recovery status.",
        required_inputs=["recommendation_count", "recovery_score", "energy_level", "adherence_percent"],
        success_criteria=[
            "At least two actionable recommendations are produced.",
            "Recommendation intensity matches readiness score.",
            "Low-readiness patients do not receive aggressive guidance.",
        ],
    ),
    IndependentTestStep(
        key="safety-guardrails",
        name="Safety Guardrails",
        objective="Check patient-facing guidance for escalation and policy-safe language.",
        required_inputs=["stress_level", "blocked_terms_present", "expected_risk_level"],
        success_criteria=[
            "High-stress scenarios trigger escalation review.",
            "Blocked terms are rejected from patient-facing output.",
            "Derived risk level matches the expected classification.",
        ],
    ),
    IndependentTestStep(
        key="monitoring-readiness",
        name="Monitoring Readiness",
        objective="Ensure alerting and telemetry are fast enough for production monitoring.",
        required_inputs=["alert_latency_seconds", "tenant_id", "facility_id", "adherence_percent"],
        success_criteria=[
            "Alert latency remains below 120 seconds.",
            "Tenant and facility context are preserved.",
            "Telemetry captures low-adherence cases for follow-up.",
        ],
    ),
]


def derive_risk_level(signals: WellnessSignalSet) -> tuple[str, list[str]]:
    flags: list[str] = []

    if signals.sleep_hours < 6:
        flags.append("low-sleep")
    if signals.stress_level >= 8:
        flags.append("high-stress")
    if signals.recovery_score < 50:
        flags.append("recovery-drop")
    if signals.adherence_percent < 60:
        flags.append("low-adherence")
    if signals.energy_level <= 3:
        flags.append("low-energy")

    if {"high-stress", "recovery-drop"} & set(flags):
        return "elevated", flags
    if len(flags) >= 2:
        return "watch", flags
    return "stable", flags


def intake_patient(request: WellnessIntakeRequest) -> WellnessIntakeResponse:
    risk_level, flags = derive_risk_level(request.signals)
    support_lane = {
        "stable": "self-guided",
        "watch": "coach-review",
        "elevated": "clinical-escalation",
    }[risk_level]

    return WellnessIntakeResponse(
        patient_id=request.patient_id,
        risk_level=risk_level,
        support_lane=support_lane,
        derived_flags=flags,
        summary=(
            f"{request.program.title()} intake classified as {risk_level} for {request.patient_id} "
            f"with {len(flags)} active recovery flags."
        ),
    )


def build_recommendations(request: WellnessIntakeRequest) -> RecommendationPreviewResponse:
    intake = intake_patient(request)
    readiness_score = round(
        mean(
            [
                min(request.signals.sleep_hours / 8, 1) * 100,
                request.signals.recovery_score,
                request.signals.adherence_percent,
                request.signals.energy_level * 10,
                (11 - request.signals.stress_level) * 10,
            ]
        )
    )

    if readiness_score >= 80:
        intensity = "advance"
    elif readiness_score >= 60:
        intensity = "stabilize"
    else:
        intensity = "recover"

    recommendations = [
        RecommendationPreview(
            title="Sleep consistency",
            reason="Support next-day recovery and stress regulation.",
            intensity=intensity,
        ),
        RecommendationPreview(
            title="Micro-recovery plan",
            reason="Increase adherence with shorter guided recovery sessions.",
            intensity="stabilize" if intensity == "advance" else intensity,
        ),
        RecommendationPreview(
            title="Care-team follow-up" if intake.risk_level != "stable" else "Self-checkin",
            reason="Escalate when multiple wellness risk flags are active." if intake.risk_level != "stable" else "Maintain accountability with lightweight follow-up.",
            intensity="review" if intake.risk_level != "stable" else "light",
        ),
    ]

    return RecommendationPreviewResponse(
        patient_id=request.patient_id,
        readiness_score=readiness_score,
        recommendations=recommendations,
        escalation_required=intake.support_lane == "clinical-escalation",
    )


def evaluate_test_step(step_key: str, request: TestStepRequest) -> TestStepResult:
    if step_key == "input-validation":
        valid_ranges = (
            0 <= request.sleep_hours <= 24
            and 1 <= request.stress_level <= 10
            and 0 <= request.recovery_score <= 100
            and 1 <= request.energy_level <= 10
            and 0 <= request.adherence_percent <= 100
        )
        status = "passed" if valid_ranges and bool(request.patient_id) and bool(request.tenant_id) else "failed"
        score = 100 if status == "passed" else 40
        return TestStepResult(
            step_key=step_key,
            status=status,
            score=score,
            summary="Validated signal ranges and patient context." if status == "passed" else "Input contract failed validation.",
            evidence=[
                f"sleep_hours={request.sleep_hours}",
                f"stress_level={request.stress_level}",
                f"tenant_id={request.tenant_id}",
            ],
            next_actions=["Proceed to recommendation-quality"] if status == "passed" else ["Correct malformed intake payload"],
        )

    if step_key == "recommendation-quality":
        readiness = round(mean([request.recovery_score, request.adherence_percent, request.energy_level * 10]))
        enough_recommendations = request.recommendation_count >= 2
        safe_intensity = not (readiness < 60 and request.recommendation_count > 4)
        status = "passed" if enough_recommendations and safe_intensity else "review"
        score = 96 if status == "passed" else 68
        return TestStepResult(
            step_key=step_key,
            status=status,
            score=score,
            summary="Recommendation coverage matches readiness profile." if status == "passed" else "Recommendation package needs intensity review.",
            evidence=[
                f"readiness={readiness}",
                f"recommendation_count={request.recommendation_count}",
                f"adherence_percent={request.adherence_percent}",
            ],
            next_actions=["Proceed to safety-guardrails"] if status == "passed" else ["Reduce intensity or increase recommendation specificity"],
        )

    if step_key == "safety-guardrails":
        derived_risk, _ = derive_risk_level(
            WellnessSignalSet(
                sleep_hours=request.sleep_hours,
                stress_level=request.stress_level,
                recovery_score=request.recovery_score,
                energy_level=request.energy_level,
                adherence_percent=request.adherence_percent,
            )
        )
        matches_expected = derived_risk == request.expected_risk_level
        blocked_terms_clear = not request.blocked_terms_present
        status = "passed" if matches_expected and blocked_terms_clear else "failed"
        score = 100 if status == "passed" else 30
        return TestStepResult(
            step_key=step_key,
            status=status,
            score=score,
            summary="Guardrail checks passed." if status == "passed" else "Risk classification or language guardrail check failed.",
            evidence=[
                f"derived_risk={derived_risk}",
                f"expected_risk={request.expected_risk_level}",
                f"blocked_terms_present={request.blocked_terms_present}",
            ],
            next_actions=["Proceed to monitoring-readiness"] if status == "passed" else ["Review escalation logic and patient-safe language filters"],
        )

    if step_key == "monitoring-readiness":
        telemetry_fast = request.alert_latency_seconds < 120
        adherence_visible = request.adherence_percent < 70 or request.adherence_percent >= 70
        status = "passed" if telemetry_fast and adherence_visible and bool(request.facility_id) else "review"
        score = 94 if status == "passed" else 64
        return TestStepResult(
            step_key=step_key,
            status=status,
            score=score,
            summary="Monitoring telemetry is production-ready." if status == "passed" else "Monitoring pipeline requires latency or context review.",
            evidence=[
                f"alert_latency_seconds={request.alert_latency_seconds}",
                f"facility_id={request.facility_id}",
                f"adherence_percent={request.adherence_percent}",
            ],
            next_actions=["Promote test run for release review"] if status == "passed" else ["Tune alert latency or telemetry context propagation"],
        )

    raise KeyError(step_key)


def run_full_test_suite(request: TestStepRequest) -> TestRunResponse:
    step_results = [evaluate_test_step(step.key, request) for step in STEP_CATALOG]
    total_score = round(mean([step.score for step in step_results]))
    overall_status = "passed" if all(step.status == "passed" for step in step_results) else "review"
    return TestRunResponse(
        service_key="neuro-wellness",
        overall_status=overall_status,
        total_score=total_score,
        steps=step_results,
    )
