from __future__ import annotations

from statistics import mean

from pydantic import BaseModel, Field


class EEGSignalSummary(BaseModel):
    spike_count: int = Field(..., ge=0)
    rhythmicity_score: float = Field(..., ge=0, le=1)
    seizure_probability: float = Field(..., ge=0, le=1)
    artifact_ratio: float = Field(..., ge=0, le=1)
    heart_rate_variability: float = Field(..., ge=0)


class SeizureCaseRequest(BaseModel):
    case_id: str
    patient_id: str
    tenant_id: str = "sandbox-hospital"
    facility_id: str = "main-campus"
    eeg_study_id: str = "study-001"
    prior_seizure_history: bool = False
    medication_adherence_percent: int = Field(85, ge=0, le=100)
    signals: EEGSignalSummary
    clinician_note: str | None = None


class SeizureTriageResponse(BaseModel):
    case_id: str
    risk_band: str
    escalation_path: str
    confidence_score: int
    triggered_factors: list[str]
    summary: str


class EventReviewResponse(BaseModel):
    case_id: str
    recommended_action: str
    confidence_score: int
    review_queue: str
    findings: list[str]


class IndependentSeizureTestStep(BaseModel):
    key: str
    name: str
    objective: str
    required_inputs: list[str]
    success_criteria: list[str]


class SeizureTestStepRequest(BaseModel):
    case_id: str = "case-001"
    patient_id: str = "patient-001"
    eeg_study_id: str = "study-001"
    tenant_id: str = "sandbox-hospital"
    facility_id: str = "main-campus"
    spike_count: int = 7
    rhythmicity_score: float = 0.74
    seizure_probability: float = 0.78
    artifact_ratio: float = 0.08
    heart_rate_variability: float = 38
    prior_seizure_history: bool = True
    medication_adherence_percent: int = 72
    expected_risk_band: str = "high"
    max_alert_latency_seconds: int = 55
    expected_false_positive_rate: float = 0.08
    waveform_integrity_passed: bool = True
    escalation_acknowledged: bool = True


class SeizureTestStepResult(BaseModel):
    step_key: str
    status: str
    score: int
    summary: str
    evidence: list[str]
    next_actions: list[str]


class SeizureTestRunResponse(BaseModel):
    service_key: str
    overall_status: str
    total_score: int
    steps: list[SeizureTestStepResult]


STEP_CATALOG: list[IndependentSeizureTestStep] = [
    IndependentSeizureTestStep(
        key="waveform-validation",
        name="Waveform Validation",
        objective="Validate EEG ingest quality and signal integrity before any event scoring.",
        required_inputs=["eeg_study_id", "spike_count", "artifact_ratio", "waveform_integrity_passed"],
        success_criteria=[
            "Waveform integrity passes ingest validation.",
            "Artifact ratio remains within accepted range.",
            "Study and patient context are present.",
        ],
    ),
    IndependentSeizureTestStep(
        key="risk-scoring",
        name="Risk Scoring",
        objective="Verify seizure probability and rhythmicity combine into the expected risk band.",
        required_inputs=["seizure_probability", "rhythmicity_score", "prior_seizure_history", "expected_risk_band"],
        success_criteria=[
            "Derived risk band matches the expected classification.",
            "Confidence stays above threshold for high-risk cases.",
            "History-aware modifiers are applied correctly.",
        ],
    ),
    IndependentSeizureTestStep(
        key="clinical-guardrails",
        name="Clinical Guardrails",
        objective="Confirm escalation and false-positive controls before clinical promotion.",
        required_inputs=["expected_false_positive_rate", "medication_adherence_percent", "escalation_acknowledged"],
        success_criteria=[
            "False-positive rate stays below the configured threshold.",
            "Escalation acknowledgement is present for high-risk cases.",
            "Low adherence contributes to review prioritization.",
        ],
    ),
    IndependentSeizureTestStep(
        key="alert-routing",
        name="Alert Routing",
        objective="Ensure alert latency and routing context are production-ready.",
        required_inputs=["tenant_id", "facility_id", "max_alert_latency_seconds", "case_id"],
        success_criteria=[
            "Alert latency remains below 120 seconds.",
            "Tenant and facility routing context are preserved.",
            "Case identifiers remain attached through escalation.",
        ],
    ),
]


def derive_risk_band(
    seizure_probability: float,
    rhythmicity_score: float,
    spike_count: int,
    prior_seizure_history: bool,
) -> tuple[str, int, list[str]]:
    factors: list[str] = []
    score = mean([seizure_probability * 100, rhythmicity_score * 100, min(spike_count * 8, 100)])
    if prior_seizure_history:
        score += 8
        factors.append("prior-history")
    if seizure_probability >= 0.8:
        factors.append("high-probability")
    if rhythmicity_score >= 0.7:
        factors.append("abnormal-rhythmicity")
    if spike_count >= 6:
        factors.append("spike-burden")

    score = round(min(score, 100))
    if score >= 75:
        return "high", score, factors
    if score >= 55:
        return "watch", score, factors
    return "low", score, factors


def triage_case(request: SeizureCaseRequest) -> SeizureTriageResponse:
    risk_band, confidence_score, factors = derive_risk_band(
        request.signals.seizure_probability,
        request.signals.rhythmicity_score,
        request.signals.spike_count,
        request.prior_seizure_history,
    )
    if request.signals.artifact_ratio > 0.25:
        factors.append("artifact-review")
    if request.medication_adherence_percent < 70:
        factors.append("low-adherence")

    escalation_path = {
        "high": "tele-neurology-escalation",
        "watch": "epilepsy-review-queue",
        "low": "routine-review",
    }[risk_band]

    return SeizureTriageResponse(
        case_id=request.case_id,
        risk_band=risk_band,
        escalation_path=escalation_path,
        confidence_score=confidence_score,
        triggered_factors=factors,
        summary=(
            f"EEG case {request.case_id} classified as {risk_band} risk with confidence {confidence_score} "
            f"for patient {request.patient_id}."
        ),
    )


def review_event(request: SeizureCaseRequest) -> EventReviewResponse:
    triage = triage_case(request)
    if triage.risk_band == "high":
        action = "Immediate neurologist review"
        queue = "critical-events"
    elif triage.risk_band == "watch":
        action = "Assign expedited epilepsy review"
        queue = "priority-review"
    else:
        action = "Store for routine longitudinal review"
        queue = "routine-review"

    findings = [
        f"Seizure probability {request.signals.seizure_probability:.2f}",
        f"Rhythmicity score {request.signals.rhythmicity_score:.2f}",
        f"Artifact ratio {request.signals.artifact_ratio:.2f}",
    ]
    return EventReviewResponse(
        case_id=request.case_id,
        recommended_action=action,
        confidence_score=triage.confidence_score,
        review_queue=queue,
        findings=findings,
    )


def evaluate_test_step(step_key: str, request: SeizureTestStepRequest) -> SeizureTestStepResult:
    if step_key == "waveform-validation":
        valid = (
            bool(request.eeg_study_id)
            and request.waveform_integrity_passed
            and request.artifact_ratio <= 0.2
            and bool(request.patient_id)
        )
        status = "passed" if valid else "failed"
        score = 100 if valid else 35
        return SeizureTestStepResult(
            step_key=step_key,
            status=status,
            score=score,
            summary="Waveform ingest and EEG context validated." if valid else "Waveform validation failed.",
            evidence=[
                f"artifact_ratio={request.artifact_ratio}",
                f"waveform_integrity_passed={request.waveform_integrity_passed}",
                f"eeg_study_id={request.eeg_study_id}",
            ],
            next_actions=["Proceed to risk-scoring"] if valid else ["Fix ingest quality and rerun waveform-validation"],
        )

    if step_key == "risk-scoring":
        risk_band, confidence_score, _ = derive_risk_band(
            request.seizure_probability,
            request.rhythmicity_score,
            request.spike_count,
            request.prior_seizure_history,
        )
        matches_expected = risk_band == request.expected_risk_band
        status = "passed" if matches_expected and confidence_score >= 70 else "review"
        score = 97 if status == "passed" else 66
        return SeizureTestStepResult(
            step_key=step_key,
            status=status,
            score=score,
            summary="Risk scoring aligns to the expected classification." if status == "passed" else "Risk scoring requires threshold review.",
            evidence=[
                f"derived_risk_band={risk_band}",
                f"expected_risk_band={request.expected_risk_band}",
                f"confidence_score={confidence_score}",
            ],
            next_actions=["Proceed to clinical-guardrails"] if status == "passed" else ["Review seizure threshold and history weighting"],
        )

    if step_key == "clinical-guardrails":
        false_positive_ok = request.expected_false_positive_rate <= 0.1
        escalation_ok = request.escalation_acknowledged
        adherence_flag = request.medication_adherence_percent < 80
        status = "passed" if false_positive_ok and escalation_ok and adherence_flag else "review"
        score = 94 if status == "passed" else 61
        return SeizureTestStepResult(
            step_key=step_key,
            status=status,
            score=score,
            summary="Clinical guardrails are satisfied." if status == "passed" else "Guardrail evidence needs review.",
            evidence=[
                f"expected_false_positive_rate={request.expected_false_positive_rate}",
                f"escalation_acknowledged={request.escalation_acknowledged}",
                f"medication_adherence_percent={request.medication_adherence_percent}",
            ],
            next_actions=["Proceed to alert-routing"] if status == "passed" else ["Review escalation signoff and false-positive controls"],
        )

    if step_key == "alert-routing":
        latency_ok = request.max_alert_latency_seconds < 120
        context_ok = bool(request.tenant_id) and bool(request.facility_id) and bool(request.case_id)
        status = "passed" if latency_ok and context_ok else "failed"
        score = 100 if status == "passed" else 40
        return SeizureTestStepResult(
            step_key=step_key,
            status=status,
            score=score,
            summary="Alert routing is ready for production." if status == "passed" else "Alert routing failed readiness checks.",
            evidence=[
                f"max_alert_latency_seconds={request.max_alert_latency_seconds}",
                f"facility_id={request.facility_id}",
                f"case_id={request.case_id}",
            ],
            next_actions=["Promote for clinical release review"] if status == "passed" else ["Fix routing latency or missing routing context"],
        )

    raise KeyError(step_key)


def run_full_test_suite(request: SeizureTestStepRequest) -> SeizureTestRunResponse:
    step_results = [evaluate_test_step(step.key, request) for step in STEP_CATALOG]
    total_score = round(mean([step.score for step in step_results]))
    overall_status = "passed" if all(step.status == "passed" for step in step_results) else "review"
    return SeizureTestRunResponse(
        service_key="seizure-intelligence",
        overall_status=overall_status,
        total_score=total_score,
        steps=step_results,
    )
