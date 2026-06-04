from __future__ import annotations

from pathlib import Path
import sqlite3
from uuid import uuid4

from fastapi import HTTPException

from semantic_preparation.models import (
    ActivityDiagnostics,
    ActivityRun,
    CanonicalBundle,
    CanonicalObservation,
    DatasetIntakeJob,
    DatasetIntakeReadiness,
    DatasetIntakeRequest,
    DatasetProfileRequest,
    DatasetProfilingReport,
    DatasetProfile,
    DatasetQualityFinding,
    DatasetSource,
    EntitySummary,
    EntityLinkageGroup,
    EntityResolutionReport,
    EntityResolutionRequest,
    HarmonizationFinding,
    LabelAdjudicationItem,
    LabelingReport,
    LabelingRequest,
    NormalizationEvidence,
    OntologyOptimizationCandidate,
    OntologySuggestion,
    PipelineActivityDefinition,
    PipelineRunAuditEvent,
    PipelineRunDiagnostics,
    PipelineRunPreview,
    PipelineRunRequest,
    PipelineRunSummary,
    SemanticClassificationReport,
    SemanticClassificationRequest,
    SemanticMappingCandidate,
    SourceRecord,
    VerificationRecord,
    WeakLabelCandidate,
)


ACTIVITY_DEFINITIONS: list[PipelineActivityDefinition] = [
    PipelineActivityDefinition(
        key="dataset-registration",
        label="Dataset registration and access validation",
        required=True,
        input_artifacts=["dataset metadata", "access policy"],
        output_artifacts=["registered dataset record"],
    ),
    PipelineActivityDefinition(
        key="connector-ingest",
        label="Secure download or connector ingest",
        required=True,
        depends_on=["dataset-registration"],
        input_artifacts=["approved source connection"],
        output_artifacts=["raw landing payload"],
    ),
    PipelineActivityDefinition(
        key="schema-profiling",
        label="Schema profiling and metadata extraction",
        depends_on=["connector-ingest"],
        input_artifacts=["raw landing payload"],
        output_artifacts=["profile report", "schema fingerprint"],
    ),
    PipelineActivityDefinition(
        key="quality-checks",
        label="Data quality checks and quarantine",
        depends_on=["schema-profiling"],
        input_artifacts=["profile report"],
        output_artifacts=["quality scorecard", "quarantine report"],
    ),
    PipelineActivityDefinition(
        key="deidentification",
        label="De-identification or masking",
        depends_on=["quality-checks"],
        input_artifacts=["quality-approved payload"],
        output_artifacts=["de-identified payload"],
    ),
    PipelineActivityDefinition(
        key="semantic-classification",
        label="Terminology binding and semantic classification",
        depends_on=["schema-profiling"],
        input_artifacts=["schema fingerprint", "source dictionaries"],
        output_artifacts=["canonical mapping pack"],
    ),
    PipelineActivityDefinition(
        key="entity-resolution",
        label="Entity extraction and entity resolution",
        depends_on=["semantic-classification"],
        input_artifacts=["canonical mapping pack"],
        output_artifacts=["entity registry slice"],
    ),
    PipelineActivityDefinition(
        key="harmonization",
        label="Record linkage and longitudinal harmonization",
        depends_on=["entity-resolution"],
        input_artifacts=["entity registry slice"],
        output_artifacts=["canonical longitudinal bundle"],
    ),
    PipelineActivityDefinition(
        key="customization",
        label="Customer-specific customization rules",
        depends_on=["harmonization"],
        input_artifacts=["canonical longitudinal bundle"],
        output_artifacts=["customized semantic bundle"],
    ),
    PipelineActivityDefinition(
        key="weak-labeling",
        label="Weak labeling and reviewer adjudication",
        depends_on=["customization"],
        input_artifacts=["customized semantic bundle"],
        output_artifacts=["label pack"],
    ),
    PipelineActivityDefinition(
        key="insight-preparation",
        label="Insight preparation and publish",
        depends_on=["weak-labeling"],
        input_artifacts=["label pack"],
        output_artifacts=["analytics mart", "insight summary"],
    ),
]


SEEDED_DATASETS: list[DatasetProfile] = [
    DatasetProfile(
        id="mimic-iv-demo",
        name="MIMIC-IV Demo",
        domain="critical-care",
        description="Seeded critical care dataset for pipeline and profiling experiments.",
        tags=["ehr", "research", "demo", "icu"],
        public_access=True,
        access_notes="Requires PhysioNet credentialing and completion of required training before download.",
        data_modalities=["EHR tables", "ICU observations", "medications", "diagnoses", "procedures"],
        insight_goals=[
            "Critical-care cohort discovery",
            "Clinical event normalization",
            "Longitudinal patient timeline construction",
        ],
        preparation_focus=[
            "Schema fingerprinting across clinical tables",
            "LOINC, ICD-10, and local code harmonization",
            "Human review of de-identification and cohort logic",
        ],
        ai_experiment_areas=["clinical summarization", "risk stratification", "cohort analytics"],
        recommended_pipeline=[item.key for item in ACTIVITY_DEFINITIONS],
        sources=[
            DatasetSource(
                key="physionet",
                label="PhysioNet MIMIC-IV Demo",
                category="public-research",
                access_mode="credentialed-download",
                download_url="https://physionet.org/content/mimic-iv-demo/1.0/",
                license_type="physionet-credentialed",
                format="CSV",
                notes="Use the demo release for local experiments before moving to credentialed full datasets.",
            )
        ],
        available_activities=[item.key for item in ACTIVITY_DEFINITIONS],
    ),
    DatasetProfile(
        id="cms-synthetic-rif",
        name="CMS Synthetic RIF",
        domain="claims",
        description="Seeded claims-oriented dataset for quality, mapping, and payer workflow experiments.",
        tags=["claims", "synthetic", "payer", "public-use"],
        access_notes="Synthetic CMS sample data suitable for experimentation without real patient records.",
        data_modalities=["claims", "beneficiaries", "diagnoses", "procedures", "utilization"],
        insight_goals=[
            "Claims quality scoring",
            "Patient identity stability checks",
            "Utilization and cost-pattern analysis",
        ],
        preparation_focus=[
            "ICD and procedure code standardization",
            "Entity resolution across refreshed beneficiary identifiers",
            "Unit and representation validation",
        ],
        ai_experiment_areas=["claims analytics", "payer workflow simulation", "quality anomaly detection"],
        recommended_pipeline=[item.key for item in ACTIVITY_DEFINITIONS],
        sources=[
            DatasetSource(
                key="cms",
                label="CMS Synthetic RIF",
                category="public-government",
                access_mode="download",
                download_url="https://data.cms.gov/",
                license_type="public-use",
                format="CSV",
                notes="Start with synthetic RIF samples and public use files before adding restricted claims feeds.",
            )
        ],
        available_activities=[item.key for item in ACTIVITY_DEFINITIONS],
    ),
    DatasetProfile(
        id="synthea-synthetic-ehr",
        name="Synthea Synthetic Patient Records",
        domain="synthetic-ehr",
        description="Synthetic population-scale EHR records for safe FHIR, claims, and care-pathway experiments.",
        tags=["synthetic", "fhir", "ehr", "population"],
        access_notes="Public synthetic data. No real patient records are included.",
        data_modalities=["FHIR bundles", "CSV exports", "clinical encounters", "medications", "claims-like records"],
        insight_goals=[
            "FHIR ingestion validation",
            "Synthetic cohort generation",
            "End-to-end pipeline testing without PHI",
        ],
        preparation_focus=[
            "FHIR resource validation",
            "Patient and encounter entity graph construction",
            "Terminology binding for diagnoses, medications, and labs",
        ],
        ai_experiment_areas=["FHIR-native analytics", "agentic data QA", "synthetic cohort modeling"],
        recommended_pipeline=[item.key for item in ACTIVITY_DEFINITIONS],
        sources=[
            DatasetSource(
                key="synthea",
                label="Synthea Downloads",
                category="public-synthetic",
                access_mode="download",
                download_url="https://synthea.mitre.org/downloads",
                license_type="open-source",
                format="FHIR JSON, CSV",
                notes="Useful as the first public-data sandbox because records are synthetic and broad.",
            )
        ],
        available_activities=[item.key for item in ACTIVITY_DEFINITIONS],
    ),
    DatasetProfile(
        id="cdc-places",
        name="CDC PLACES",
        domain="population-health",
        description="Small-area public health estimates for chronic disease, prevention, and health outcomes.",
        tags=["population-health", "cdc", "chronic-disease", "geography"],
        access_notes="Public aggregate data. Review geographic granularity before joining with other sources.",
        data_modalities=["aggregate indicators", "geography", "prevention measures", "outcome measures"],
        insight_goals=[
            "Community health risk mapping",
            "Social and geographic feature preparation",
            "Public health trend comparison",
        ],
        preparation_focus=[
            "Geographic key normalization",
            "Indicator dictionary harmonization",
            "Aggregate-data privacy review before linkage",
        ],
        ai_experiment_areas=["population insights", "geo-health analytics", "public-health summarization"],
        recommended_pipeline=[
            "dataset-registration",
            "connector-ingest",
            "schema-profiling",
            "quality-checks",
            "semantic-classification",
            "customization",
            "insight-preparation",
        ],
        sources=[
            DatasetSource(
                key="cdc-places",
                label="CDC PLACES Data",
                category="public-government",
                access_mode="download",
                download_url="https://www.cdc.gov/places/",
                license_type="public-use",
                format="CSV, API",
                notes="Best for aggregate population-health experiments rather than patient-level modeling.",
            )
        ],
        available_activities=[item.key for item in ACTIVITY_DEFINITIONS],
    ),
    DatasetProfile(
        id="openfda-drug-events",
        name="openFDA Drug Adverse Events",
        domain="pharmacovigilance",
        description="Public adverse event reports for drug safety exploration and signal preparation.",
        tags=["fda", "adverse-events", "drug-safety", "api"],
        access_notes="Public reports may contain duplicates and reporting bias; outputs require careful evidence review.",
        data_modalities=["adverse event reports", "drug names", "reactions", "outcomes", "reporter metadata"],
        insight_goals=[
            "Adverse event entity extraction",
            "Drug-reaction signal exploration",
            "Safety narrative summarization",
        ],
        preparation_focus=[
            "Deduplication and report-quality scoring",
            "RxNorm and MedDRA terminology binding",
            "Human review of signal confidence and known-reporting limitations",
        ],
        ai_experiment_areas=["pharmacovigilance", "entity extraction", "evidence graph generation"],
        recommended_pipeline=[
            "dataset-registration",
            "connector-ingest",
            "schema-profiling",
            "quality-checks",
            "semantic-classification",
            "entity-resolution",
            "weak-labeling",
            "insight-preparation",
        ],
        sources=[
            DatasetSource(
                key="openfda",
                label="openFDA Drug Event API",
                category="public-government",
                access_mode="api",
                download_url="https://open.fda.gov/apis/drug/event/",
                license_type="public-use",
                format="JSON API",
                notes="Use API paging and provenance capture for repeatable experiments.",
            )
        ],
        available_activities=[item.key for item in ACTIVITY_DEFINITIONS],
    ),
    DatasetProfile(
        id="physionet-sleep-edfx",
        name="PhysioNet Sleep-EDF",
        domain="sleep-physiology",
        description="Public sleep recordings and annotations for signal preparation and sleep analytics experiments.",
        tags=["physionet", "sleep", "signals", "edf"],
        access_notes="Public research dataset; preserve original annotation provenance and signal sampling metadata.",
        data_modalities=["EDF signals", "sleep stage annotations", "physiologic time series"],
        insight_goals=[
            "Sleep-stage label preparation",
            "Signal quality profiling",
            "Wearable-to-clinical sleep comparison experiments",
        ],
        preparation_focus=[
            "Signal metadata extraction",
            "Annotation label harmonization",
            "Windowing rules with human review checkpoints",
        ],
        ai_experiment_areas=["sleep analytics", "time-series labeling", "wearable signal validation"],
        recommended_pipeline=[
            "dataset-registration",
            "connector-ingest",
            "schema-profiling",
            "quality-checks",
            "semantic-classification",
            "weak-labeling",
            "insight-preparation",
        ],
        sources=[
            DatasetSource(
                key="physionet-sleep-edfx",
                label="PhysioNet Sleep-EDF Database Expanded",
                category="public-research",
                access_mode="download",
                download_url="https://physionet.org/content/sleep-edfx/1.0.0/",
                license_type="open-data",
                format="EDF, annotation files",
                notes="Use for non-EHR pipelines that need signal quality checks and label adjudication.",
            )
        ],
        available_activities=[item.key for item in ACTIVITY_DEFINITIONS],
    ),
    DatasetProfile(
        id="ahrq-meps",
        name="AHRQ MEPS Public Use Files",
        domain="health-economics",
        description="Public survey files for healthcare utilization, insurance, expenditure, and access research.",
        tags=["ahrq", "survey", "utilization", "cost"],
        access_notes="Public survey data. Apply weighting and survey-method metadata before producing insights.",
        data_modalities=["survey responses", "utilization", "expenditures", "insurance", "conditions"],
        insight_goals=[
            "Healthcare access and cost analysis",
            "Survey-weighted cohort profiling",
            "Population-level insight preparation",
        ],
        preparation_focus=[
            "Survey file linking",
            "Weight and strata metadata validation",
            "Condition and utilization concept mapping",
        ],
        ai_experiment_areas=["health economics", "survey analytics", "insight narrative generation"],
        recommended_pipeline=[
            "dataset-registration",
            "connector-ingest",
            "schema-profiling",
            "quality-checks",
            "semantic-classification",
            "customization",
            "insight-preparation",
        ],
        sources=[
            DatasetSource(
                key="ahrq-meps",
                label="AHRQ MEPS Public Use Files",
                category="public-government",
                access_mode="download",
                download_url="https://meps.ahrq.gov/mepsweb/",
                license_type="public-use",
                format="SAS, ASCII, CSV-compatible",
                notes="Requires survey-method handling before comparing population segments.",
            )
        ],
        available_activities=[item.key for item in ACTIVITY_DEFINITIONS],
    ),
    DatasetProfile(
        id="nih-chest-xray",
        name="NIH ChestX-ray14",
        domain="medical-imaging",
        description="Public chest X-ray image dataset for imaging metadata, labeling, and model-readiness experiments.",
        tags=["nih", "imaging", "xray", "labels"],
        access_notes="Public research dataset. Validate labels and intended use before any clinical claims.",
        data_modalities=["images", "image labels", "radiology metadata"],
        insight_goals=[
            "Image-label quality review",
            "Imaging metadata normalization",
            "Dataset-card and model-readiness preparation",
        ],
        preparation_focus=[
            "Image manifest validation",
            "Label confidence and ambiguity review",
            "Evidence tracking for downstream computer-vision experiments",
        ],
        ai_experiment_areas=["medical imaging", "label adjudication", "model readiness scoring"],
        recommended_pipeline=[
            "dataset-registration",
            "connector-ingest",
            "schema-profiling",
            "quality-checks",
            "weak-labeling",
            "insight-preparation",
        ],
        sources=[
            DatasetSource(
                key="nih-clinical-center",
                label="NIH Clinical Center Chest X-ray Dataset",
                category="public-research",
                access_mode="download",
                download_url="https://nihcc.app.box.com/v/ChestXray-NIHCC",
                license_type="research-use",
                format="PNG, CSV labels",
                notes="Use as an imaging-data-preparation target, not as a diagnostic application.",
            )
        ],
        available_activities=[item.key for item in ACTIVITY_DEFINITIONS],
    ),
]

SEEDED_SOURCE_RECORDS: dict[str, list[SourceRecord]] = {
    "mimic-iv-demo": [
        SourceRecord(
            source_record_id="mimic-obs-001",
            patient_source_id="pt-1001-A",
            encounter_source_id="enc-9001",
            code_system="LOINC",
            code_value="8867-4",
            code_display="Heart rate",
            measurement_name="heart_rate",
            measurement_value=72,
            measurement_unit="beats/min",
            observed_at="2026-05-28T08:30:00Z",
        ),
        SourceRecord(
            source_record_id="mimic-obs-002",
            patient_source_id="pt-1001-B",
            encounter_source_id="enc-9001",
            code_system="LOCAL",
            code_value="SpO2_local",
            code_display="Pulse oxygen saturation",
            measurement_name="spo2",
            measurement_value=97,
            measurement_unit="percent",
            observed_at="2026-05-28T08:35:00Z",
        ),
    ],
    "cms-synthetic-rif": [
        SourceRecord(
            source_record_id="cms-obs-001",
            patient_source_id="bene-771",
            encounter_source_id="claim-12001",
            code_system="ICD10",
            code_value="I10",
            code_display="Essential hypertension",
            measurement_name="systolic_blood_pressure",
            measurement_value=120,
            measurement_unit="mmHg",
            observed_at="2026-05-28T10:00:00Z",
        ),
        SourceRecord(
            source_record_id="cms-obs-002",
            patient_source_id="bene-771-nightly",
            encounter_source_id="claim-12001",
            code_system="LOCAL",
            code_value="BP_SYS",
            code_display="Systolic blood pressure",
            measurement_name="systolic_blood_pressure",
            measurement_value=16,
            measurement_unit="kPa",
            observed_at="2026-05-28T10:05:00Z",
        ),
    ],
}

CODE_TRANSLATIONS = {
    ("LOCAL", "SpO2_local"): ("LOINC:59408-5", "Oxygen saturation in Arterial blood by Pulse oximetry"),
    ("LOCAL", "BP_SYS"): ("LOINC:8480-6", "Systolic blood pressure"),
    ("LOINC", "8867-4"): ("LOINC:8867-4", "Heart rate"),
    ("ICD10", "I10"): ("ICD10:I10", "Essential hypertension"),
}

UNIT_NORMALIZATIONS = {
    "percent": ("%", lambda value: value),
    "beats/min": ("beats/min", lambda value: value),
    "mmHg": ("mmHg", lambda value: value),
    "kPa": ("mmHg", lambda value: round(value * 7.50062, 2)),
}


class SemanticPreparationStore:
    def __init__(self, storage_path: Path | None = None) -> None:
        self.datasets = {dataset.id: dataset for dataset in SEEDED_DATASETS}
        self.intake_jobs: dict[str, DatasetIntakeJob] = {}
        self.profiling_reports: dict[str, DatasetProfilingReport] = {}
        self.classification_reports: dict[str, SemanticClassificationReport] = {}
        self.entity_resolution_reports: dict[str, EntityResolutionReport] = {}
        self.labeling_reports: dict[str, LabelingReport] = {}
        self.runs: dict[str, PipelineRunSummary] = {}
        self.bundles: dict[str, CanonicalBundle] = {}
        self.storage_path = storage_path or Path(__file__).resolve().parents[4] / "middleware" / "semantic-preparation" / "data" / "runs.db"
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
        self._load()

    def list_datasets(self) -> list[DatasetProfile]:
        return list(self.datasets.values())

    def get_dataset(self, dataset_id: str) -> DatasetProfile:
        dataset = self.datasets.get(dataset_id)
        if dataset is None:
            raise HTTPException(status_code=404, detail="dataset not found")
        return dataset

    def list_activity_definitions(self) -> list[PipelineActivityDefinition]:
        return ACTIVITY_DEFINITIONS

    def get_intake_readiness(self, dataset_id: str) -> DatasetIntakeReadiness:
        dataset = self.get_dataset(dataset_id)
        controls = [
            "Confirm dataset license and intended-use compatibility.",
            "Record source URL, retrieval timestamp, and operator identity.",
            "Verify input package before connector ingest starts.",
        ]
        warnings: list[str] = []
        access_modes = sorted({source.access_mode for source in dataset.sources})
        if any(mode in {"credentialed-download", "restricted"} for mode in access_modes):
            controls.append("Validate credentialed access completion before downloading restricted assets.")
            warnings.append("Credentialed sources must not be fetched until access training and approvals are complete.")
        if dataset.domain in {"medical-imaging", "sleep-physiology"}:
            controls.append("Capture file manifest, sampling metadata, and label provenance before profiling.")
        if dataset.domain == "population-health":
            warnings.append("Aggregate public-health data should not be joined to patient-level data without privacy review.")
        if dataset.domain == "pharmacovigilance":
            warnings.append("Adverse-event reports can contain duplicates and reporting bias; evidence review is required.")

        return DatasetIntakeReadiness(
            dataset_id=dataset.id,
            source_count=len(dataset.sources),
            access_modes=access_modes,
            expected_formats=sorted({source.format or "unspecified" for source in dataset.sources}),
            readiness_status="ready_for_intake_review",
            required_controls=controls,
            warnings=warnings,
            recommended_next_steps=[
                "Create an intake job for the chosen public source.",
                "Approve intake after access, license, format, and landing-zone review.",
                "Start the configurable preparation pipeline only after intake approval.",
            ],
        )

    def list_intake_jobs(self) -> list[DatasetIntakeJob]:
        return list(self.intake_jobs.values())

    def create_intake_job(self, request: DatasetIntakeRequest) -> DatasetIntakeJob:
        dataset = self.get_dataset(request.dataset_id)
        source = self._select_dataset_source(dataset, request.source_key)
        readiness = self.get_intake_readiness(dataset.id)
        job = DatasetIntakeJob(
            intake_id=f"intake-{uuid4().hex[:10]}",
            dataset_id=dataset.id,
            source_key=source.key,
            requested_by=request.requested_by,
            intended_use=request.intended_use,
            local_landing_zone=request.local_landing_zone,
            source_url=source.download_url,
            expected_format=source.format,
            required_controls=readiness.required_controls,
            warnings=readiness.warnings,
            expected_artifacts=[
                "source access approval",
                "retrieval manifest",
                "raw landing checksum",
                "input verification package",
            ],
        )
        self.intake_jobs[job.intake_id] = job
        return job

    def review_intake_job(
        self,
        intake_id: str,
        reviewer_id: str,
        decision: str,
        notes: str | None = None,
    ) -> DatasetIntakeJob:
        job = self.intake_jobs.get(intake_id)
        if job is None:
            raise HTTPException(status_code=404, detail="intake job not found")
        if decision not in {"approved", "rejected", "changes_requested"}:
            raise HTTPException(status_code=400, detail="invalid intake review decision")
        job.status = decision
        job.reviewer_id = reviewer_id
        job.reviewer_notes = notes
        return job

    def list_profiling_reports(self) -> list[DatasetProfilingReport]:
        return list(self.profiling_reports.values())

    def create_profiling_report(self, request: DatasetProfileRequest) -> DatasetProfilingReport:
        dataset = self.get_dataset(request.dataset_id)
        records = SEEDED_SOURCE_RECORDS.get(dataset.id, []) if request.include_sample_records else []
        findings = self._build_quality_findings(dataset, records)
        high_count = sum(1 for finding in findings if finding.severity == "high")
        medium_count = sum(1 for finding in findings if finding.severity == "medium")
        quality_score = max(0.0, round(1.0 - (high_count * 0.18) - (medium_count * 0.08), 2))
        entity_summary = self.get_entity_summary(dataset.id) if records else None
        report = DatasetProfilingReport(
            profile_id=f"profile-{uuid4().hex[:10]}",
            dataset_id=dataset.id,
            requested_by=request.requested_by,
            modality_summary=dataset.data_modalities,
            source_summary=[
                f"{source.label}: {source.access_mode}, {source.format or 'format unspecified'}"
                for source in dataset.sources
            ],
            sample_record_count=len(records),
            entity_summary=entity_summary,
            quality_score=quality_score,
            findings=findings,
            recommended_pipeline=dataset.recommended_pipeline or dataset.available_activities,
            human_review_required=True,
            next_actions=[
                "Review all high and medium findings before semantic classification.",
                "Approve schema-profiling output only after the profile package matches the intended use.",
                "Move to quality checks and quarantine after reviewer acceptance.",
            ],
        )
        self.profiling_reports[report.profile_id] = report
        return report

    def _build_quality_findings(
        self,
        dataset: DatasetProfile,
        records: list[SourceRecord],
    ) -> list[DatasetQualityFinding]:
        findings: list[DatasetQualityFinding] = []
        if not records:
            findings.append(
                DatasetQualityFinding(
                    severity="medium",
                    dimension="sample-availability",
                    message="No local sample records are registered for this public dataset yet.",
                    recommended_action="Create an intake job and attach a governed sample manifest before downstream analysis.",
                )
            )
        if any(source.access_mode == "credentialed-download" for source in dataset.sources):
            findings.append(
                DatasetQualityFinding(
                    severity="high",
                    dimension="access-control",
                    message="Dataset includes credentialed-download sources.",
                    recommended_action="Verify access training, license constraints, and retrieval provenance before ingestion.",
                )
            )
        local_records = [record for record in records if record.code_system == "LOCAL"]
        if local_records:
            findings.append(
                DatasetQualityFinding(
                    severity="medium",
                    dimension="terminology",
                    message=f"{len(local_records)} sample record(s) use local codes that require canonical binding.",
                    recommended_action="Route local codes through semantic classification and ontology review.",
                )
            )
        units = {record.measurement_unit for record in records}
        if len(units) > 1:
            findings.append(
                DatasetQualityFinding(
                    severity="medium",
                    dimension="unit-normalization",
                    message=f"Multiple source units detected: {', '.join(sorted(units))}.",
                    recommended_action="Run quality checks and unit normalization before insight preparation.",
                )
            )
        if dataset.domain in {"population-health", "health-economics"}:
            findings.append(
                DatasetQualityFinding(
                    severity="medium",
                    dimension="analysis-method",
                    message="Aggregate or survey datasets require method metadata before comparison.",
                    recommended_action="Validate geography, survey weights, strata, and denominator definitions.",
                )
            )
        if dataset.domain == "medical-imaging":
            findings.append(
                DatasetQualityFinding(
                    severity="high",
                    dimension="label-quality",
                    message="Imaging datasets require label provenance and ambiguity review.",
                    recommended_action="Build image manifests and route uncertain labels to reviewer adjudication.",
                )
            )
        if dataset.domain == "pharmacovigilance":
            findings.append(
                DatasetQualityFinding(
                    severity="medium",
                    dimension="reporting-bias",
                    message="Adverse-event reports can be duplicate, incomplete, or biased by reporting patterns.",
                    recommended_action="Run deduplication, MedDRA/RxNorm binding, and evidence confidence review.",
                )
            )
        return findings

    def list_classification_reports(self) -> list[SemanticClassificationReport]:
        return list(self.classification_reports.values())

    def create_classification_report(self, request: SemanticClassificationRequest) -> SemanticClassificationReport:
        self.get_dataset(request.dataset_id)
        records = SEEDED_SOURCE_RECORDS.get(request.dataset_id, [])
        if not records:
            raise HTTPException(status_code=409, detail="classification requires registered sample records")

        mappings: list[SemanticMappingCandidate] = []
        optimization_candidates: list[OntologyOptimizationCandidate] = []
        for record in records:
            canonical_code, canonical_display = CODE_TRANSLATIONS.get(
                (record.code_system, record.code_value),
                (f"{record.code_system}:{record.code_value}", record.code_display),
            )
            confidence = 0.97 if record.code_system != "LOCAL" else 0.86
            status = "auto_mapped" if confidence >= request.confidence_threshold else "review_required"
            mappings.append(
                SemanticMappingCandidate(
                    source_system=record.code_system,
                    source_code=record.code_value,
                    source_display=record.code_display,
                    canonical_code=canonical_code,
                    canonical_display=canonical_display,
                    confidence=confidence,
                    status=status,
                    evidence=[
                        f"Source record {record.source_record_id}",
                        f"Measurement {record.measurement_name} in {record.measurement_unit}",
                    ],
                    reviewer_action=(
                        "Approve mapping for downstream harmonization."
                        if status == "auto_mapped"
                        else "Review local alias, confirm canonical target, and update ontology pack."
                    ),
                )
            )
            if status == "review_required" or record.code_system == "LOCAL":
                optimization_candidates.append(
                    OntologyOptimizationCandidate(
                        alias=record.code_value,
                        proposed_canonical_code=canonical_code,
                        proposed_canonical_display=canonical_display,
                        priority="high" if record.code_system == "LOCAL" else "medium",
                        rationale=(
                            f"{record.code_system} code {record.code_value} requires reviewer confirmation "
                            "before it can be trusted for cross-dataset analytics."
                        ),
                    )
                )

        high_confidence_count = sum(1 for mapping in mappings if mapping.status == "auto_mapped")
        report = SemanticClassificationReport(
            classification_id=f"classify-{uuid4().hex[:10]}",
            dataset_id=request.dataset_id,
            requested_by=request.requested_by,
            mapping_count=len(mappings),
            high_confidence_count=high_confidence_count,
            review_required_count=len(mappings) - high_confidence_count,
            mappings=mappings,
            ontology_optimization_candidates=optimization_candidates,
            recommended_next_steps=[
                "Human-review all review_required mappings and ontology optimization candidates.",
                "Approve semantic-classification output only after local aliases have canonical evidence.",
                "Proceed to entity resolution after classification review is approved.",
            ],
            human_review_required=bool(optimization_candidates),
        )
        self.classification_reports[report.classification_id] = report
        return report

    def list_entity_resolution_reports(self) -> list[EntityResolutionReport]:
        return list(self.entity_resolution_reports.values())

    def create_entity_resolution_report(self, request: EntityResolutionRequest) -> EntityResolutionReport:
        self.get_dataset(request.dataset_id)
        records = SEEDED_SOURCE_RECORDS.get(request.dataset_id, [])
        if not records:
            raise HTTPException(status_code=409, detail="entity resolution requires registered sample records")

        observations = self._normalize_records(request.dataset_id)
        source_patient_ids = sorted({record.patient_source_id for record in records})
        canonical_patient_groups: dict[str, set[str]] = {}
        for record in records:
            canonical_key = self._canonical_patient_key(record.patient_source_id)
            canonical_patient_groups.setdefault(canonical_key, set()).add(record.patient_source_id)

        linkage_groups: list[EntityLinkageGroup] = []
        findings: list[HarmonizationFinding] = []
        for canonical_id, source_ids in sorted(canonical_patient_groups.items()):
            source_list = sorted(source_ids)
            has_identifier_drift = len(source_list) > 1
            if has_identifier_drift:
                findings.append(
                    HarmonizationFinding(
                        severity="medium",
                        dimension="identifier-stability",
                        message=f"{canonical_id} links multiple source identifiers: {', '.join(source_list)}.",
                        recommended_action="Human-review the linkage evidence before approving entity-resolution output.",
                    )
                )
            linkage_groups.append(
                EntityLinkageGroup(
                    entity_type="patient",
                    canonical_id=canonical_id,
                    source_ids=source_list,
                    confidence=0.91 if has_identifier_drift else 0.98,
                    status="review_required" if has_identifier_drift else "auto_resolved",
                    evidence=[
                        f"Encounter overlap: {record.encounter_source_id}"
                        for record in records
                        if record.patient_source_id in source_ids
                    ],
                    reviewer_action=(
                        "Review source identifiers and encounter overlap before harmonization."
                        if has_identifier_drift
                        else "Approve patient linkage for harmonization."
                    ),
                )
            )

        unit_changes = [
            observation
            for observation in observations
            if observation.provenance.original_unit != observation.provenance.canonical_unit
        ]
        if unit_changes:
            findings.append(
                HarmonizationFinding(
                    severity="medium",
                    dimension="unit-harmonization",
                    message=f"{len(unit_changes)} observation(s) require unit conversion before longitudinal assembly.",
                    recommended_action="Verify converted values and units before approving harmonization output.",
                )
            )

        local_code_observations = [
            observation
            for observation in observations
            if observation.provenance.original_code.startswith("LOCAL:")
        ]
        if local_code_observations:
            findings.append(
                HarmonizationFinding(
                    severity="medium",
                    dimension="semantic-dependency",
                    message=f"{len(local_code_observations)} observation(s) depend on local-code semantic mappings.",
                    recommended_action="Approve semantic classification mappings before relying on the canonical preview.",
                )
            )

        report = EntityResolutionReport(
            resolution_id=f"resolve-{uuid4().hex[:10]}",
            dataset_id=request.dataset_id,
            requested_by=request.requested_by,
            source_patient_count=len(source_patient_ids),
            canonical_patient_count=len(canonical_patient_groups),
            source_encounter_count=len({record.encounter_source_id for record in records}),
            canonical_encounter_count=len({observation.encounter_key for observation in observations}),
            resolved_observation_count=len(observations),
            linkage_groups=linkage_groups,
            harmonization_findings=findings,
            canonical_preview=observations,
            bundle_readiness_status="review_required" if findings else "ready_for_bundle_review",
            recommended_next_steps=[
                "Review all identifier-stability and unit-harmonization findings.",
                "Approve entity-resolution output only after linkage evidence is accepted.",
                "Approve harmonization output before publishing canonical bundles or insight marts.",
            ],
            human_review_required=bool(findings),
        )
        self.entity_resolution_reports[report.resolution_id] = report
        return report

    def list_labeling_reports(self) -> list[LabelingReport]:
        return list(self.labeling_reports.values())

    def create_labeling_report(self, request: LabelingRequest) -> LabelingReport:
        self.get_dataset(request.dataset_id)
        observations = self._normalize_records(request.dataset_id)
        if not observations:
            raise HTTPException(status_code=409, detail="labeling requires registered sample records")

        labels = []
        adjudication_queue: list[LabelAdjudicationItem] = []
        for index, observation in enumerate(observations, start=1):
            label_name, label_value = self._label_for_observation(observation)
            confidence = self._label_confidence(observation)
            status = "auto_labeled" if confidence >= request.confidence_threshold else "adjudication_required"
            label_id = f"label-{request.dataset_id}-{index:03d}"
            labels.append(
                WeakLabelCandidate(
                    label_id=label_id,
                    patient_key=observation.patient_key,
                    encounter_key=observation.encounter_key,
                    label_name=label_name,
                    label_value=label_value,
                    confidence=confidence,
                    status=status,
                    evidence=[
                        f"Canonical concept {observation.concept_code}: {observation.concept_display}",
                        f"Observed {observation.measurement_name}={observation.normalized_value} {observation.normalized_unit}",
                        f"Source record {observation.provenance.source_record_id}",
                    ],
                    reviewer_action=(
                        "Approve label for gold-set promotion."
                        if status == "auto_labeled"
                        else "Adjudicate label evidence before gold-set promotion."
                    ),
                )
            )
            if status == "adjudication_required":
                adjudication_queue.append(
                    LabelAdjudicationItem(
                        label_id=label_id,
                        priority="high" if observation.provenance.original_code.startswith("LOCAL:") else "medium",
                        reason=self._label_review_reason(observation),
                        recommended_action="Review source evidence, canonical mapping, and threshold before approving label.",
                    )
                )

        auto_labeled_count = sum(1 for label in labels if label.status == "auto_labeled")
        report = LabelingReport(
            labeling_id=f"labels-{uuid4().hex[:10]}",
            dataset_id=request.dataset_id,
            requested_by=request.requested_by,
            label_count=len(labels),
            auto_labeled_count=auto_labeled_count,
            adjudication_required_count=len(labels) - auto_labeled_count,
            labels=labels,
            adjudication_queue=adjudication_queue,
            label_set_version=f"{request.dataset_id}-weak-labels-v1",
            recommended_next_steps=[
                "Human-review all adjudication_required labels before gold-set promotion.",
                "Promote approved labels only after semantic classification and harmonization evidence is accepted.",
                "Use approved label packs for cohort assembly, model evaluation, and insight preparation.",
            ],
            human_review_required=bool(adjudication_queue),
        )
        self.labeling_reports[report.labeling_id] = report
        return report

    @staticmethod
    def _label_for_observation(observation: CanonicalObservation) -> tuple[str, str]:
        if observation.concept_code == "ICD10:I10":
            return "condition_flag", "hypertension"
        if observation.measurement_name == "systolic_blood_pressure":
            return "vital_state", "normal_systolic_bp" if observation.normalized_value < 130 else "elevated_systolic_bp"
        if observation.measurement_name == "spo2":
            return "oxygenation_state", "normal_spo2" if observation.normalized_value >= 95 else "low_spo2"
        if observation.measurement_name == "heart_rate":
            return "vital_state", "normal_heart_rate" if 60 <= observation.normalized_value <= 100 else "heart_rate_outlier"
        return "observation_flag", "review_required"

    @staticmethod
    def _label_confidence(observation: CanonicalObservation) -> float:
        confidence = 0.94
        if observation.provenance.original_code.startswith("LOCAL:"):
            confidence -= 0.12
        if observation.provenance.original_unit != observation.provenance.canonical_unit:
            confidence -= 0.06
        if observation.concept_code.startswith("LOCAL:"):
            confidence -= 0.18
        return round(max(0.5, confidence), 2)

    @staticmethod
    def _label_review_reason(observation: CanonicalObservation) -> str:
        reasons = []
        if observation.provenance.original_code.startswith("LOCAL:"):
            reasons.append("label depends on local-code semantic mapping")
        if observation.provenance.original_unit != observation.provenance.canonical_unit:
            reasons.append("label depends on unit conversion")
        return "; ".join(reasons) or "label confidence below threshold"

    def _select_dataset_source(self, dataset: DatasetProfile, source_key: str | None) -> DatasetSource:
        if source_key is None:
            return dataset.sources[0]
        for source in dataset.sources:
            if source.key == source_key:
                return source
        raise HTTPException(status_code=404, detail="dataset source not found")

    def create_run(self, request: PipelineRunRequest) -> PipelineRunSummary:
        preview = self.preview_run(request)
        run = PipelineRunSummary(
            run_id=f"spr-{uuid4().hex[:10]}",
            dataset_id=preview.dataset_id,
            requested_by=preview.requested_by,
            activities=preview.activities,
            diagnostics=preview.diagnostics,
        )
        self._refresh_diagnostics(run)
        self.runs[run.run_id] = run
        self._save()
        return run

    def preview_run(self, request: PipelineRunRequest) -> PipelineRunPreview:
        dataset = self.get_dataset(request.dataset_id)
        selected = set(request.selected_activities or dataset.available_activities)
        skipped = {
            activity_key: reason.strip()
            for activity_key, reason in request.skipped_activities.items()
        }
        available = set(dataset.available_activities)
        unknown_selected = sorted(selected - available)
        if unknown_selected:
            raise HTTPException(status_code=400, detail=f"unknown selected activity: {unknown_selected[0]}")
        unknown_skipped = sorted(set(skipped) - available)
        if unknown_skipped:
            raise HTTPException(status_code=400, detail=f"unknown skipped activity: {unknown_skipped[0]}")
        skipped_not_selected = sorted(set(skipped) - selected)
        if skipped_not_selected:
            raise HTTPException(status_code=400, detail=f"skipped activity must be selected: {skipped_not_selected[0]}")
        for activity_key, reason in skipped.items():
            if not reason:
                raise HTTPException(status_code=400, detail=f"skip reason required: {activity_key}")
        activities = self._build_activity_plan(dataset, selected, skipped)
        preview = PipelineRunPreview(
            dataset_id=request.dataset_id,
            requested_by=request.requested_by,
            activities=activities,
        )
        self._refresh_diagnostics(preview)
        return preview

    def _build_activity_plan(
        self,
        dataset: DatasetProfile,
        selected: set[str],
        skipped: dict[str, str],
    ) -> list[ActivityRun]:
        activities: list[ActivityRun] = []
        for definition in ACTIVITY_DEFINITIONS:
            if definition.key not in dataset.available_activities:
                continue
            if definition.required and definition.key not in selected:
                raise HTTPException(status_code=400, detail=f"required activity missing: {definition.key}")
            if definition.key in skipped and definition.required:
                raise HTTPException(status_code=400, detail=f"required activity cannot be skipped: {definition.key}")

            if definition.key not in selected:
                continue

            if definition.key in skipped:
                self._ensure_dependencies_selected(definition, selected, skipped)
                activities.append(
                    ActivityRun(
                        key=definition.key,
                        label=definition.label,
                        status="skipped",
                        skipped=True,
                        skip_reason=skipped[definition.key],
                        depends_on=definition.depends_on,
                        input_artifacts=definition.input_artifacts,
                        output_artifacts=[],
                    )
                )
                continue

            self._ensure_dependencies_selected(definition, selected, skipped)
            activities.append(
                ActivityRun(
                    key=definition.key,
                    label=definition.label,
                    status="ready_for_input_review",
                    depends_on=definition.depends_on,
                    input_artifacts=definition.input_artifacts,
                    output_artifacts=definition.output_artifacts,
                )
            )
        return activities

    def list_runs(self) -> list[PipelineRunSummary]:
        return [self._refresh_diagnostics(run) for run in self.runs.values()]

    def get_run(self, run_id: str) -> PipelineRunSummary:
        run = self.runs.get(run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="run not found")
        return self._refresh_diagnostics(run)

    def get_run_audit(self, run_id: str) -> list[PipelineRunAuditEvent]:
        run = self.get_run(run_id)
        events = [
            PipelineRunAuditEvent(
                event_id=f"{run.run_id}:created",
                run_id=run.run_id,
                event_type="run_created",
                actor_id=run.requested_by,
                occurred_at=run.created_at,
                summary=f"Pipeline run created for dataset {run.dataset_id}.",
            )
        ]
        for activity in run.activities:
            if activity.skipped:
                events.append(
                    PipelineRunAuditEvent(
                        event_id=f"{run.run_id}:{activity.key}:skipped",
                        run_id=run.run_id,
                        activity_key=activity.key,
                        activity_label=activity.label,
                        event_type="activity_skipped",
                        actor_id=run.requested_by,
                        occurred_at=run.created_at,
                        notes=activity.skip_reason,
                        summary=f"{activity.label} was skipped.",
                    )
                )
            if activity.input_verification is not None:
                review = activity.input_verification
                events.append(
                    PipelineRunAuditEvent(
                        event_id=f"{run.run_id}:{activity.key}:input:{review.verified_at.isoformat()}",
                        run_id=run.run_id,
                        activity_key=activity.key,
                        activity_label=activity.label,
                        event_type="input_review",
                        actor_id=review.reviewer_id,
                        occurred_at=review.verified_at,
                        decision=review.decision,
                        notes=review.notes,
                        summary=f"{activity.label} input review was {review.decision}.",
                    )
                )
            if activity.output_verification is not None:
                review = activity.output_verification
                events.append(
                    PipelineRunAuditEvent(
                        event_id=f"{run.run_id}:{activity.key}:output:{review.verified_at.isoformat()}",
                        run_id=run.run_id,
                        activity_key=activity.key,
                        activity_label=activity.label,
                        event_type="output_review",
                        actor_id=review.reviewer_id,
                        occurred_at=review.verified_at,
                        decision=review.decision,
                        notes=review.notes,
                        summary=f"{activity.label} output review was {review.decision}.",
                    )
                )

        events.append(
            PipelineRunAuditEvent(
                event_id=f"{run.run_id}:bundle:{'ready' if run.diagnostics.bundle_ready else 'locked'}",
                run_id=run.run_id,
                event_type="bundle_status",
                actor_id="semantic-preparation",
                occurred_at=max(event.occurred_at for event in events),
                summary=run.diagnostics.bundle_lock_reason,
            )
        )
        return sorted(events, key=lambda event: event.occurred_at)

    def verify_input(self, run_id: str, activity_key: str, reviewer_id: str, decision: str, notes: str | None) -> PipelineRunSummary:
        run = self.get_run(run_id)
        activity = self._locate_activity(run, activity_key)
        self._ensure_dependencies_output_verified(run, activity_key)
        activity.input_verification = VerificationRecord(reviewer_id=reviewer_id, notes=notes, decision=decision)
        activity.status = {
            "approved": "input_verified",
            "changes_requested": "input_changes_requested",
            "rejected": "input_rejected",
        }[decision]
        self._refresh_diagnostics(run)
        self._save()
        return run

    def verify_output(self, run_id: str, activity_key: str, reviewer_id: str, decision: str, notes: str | None) -> PipelineRunSummary:
        run = self.get_run(run_id)
        activity = self._locate_activity(run, activity_key)
        if activity.input_verification is None:
            raise HTTPException(status_code=409, detail="input must be verified before output review")
        if activity.input_verification.decision != "approved":
            raise HTTPException(status_code=409, detail="input must be approved before output review")
        activity.output_verification = VerificationRecord(reviewer_id=reviewer_id, notes=notes, decision=decision)
        activity.status = {
            "approved": "output_verified",
            "changes_requested": "output_changes_requested",
            "rejected": "output_rejected",
        }[decision]
        if activity_key in {"entity-resolution", "harmonization"}:
            if decision == "approved" and self._bundle_ready(run):
                self.bundles[run_id] = self._build_canonical_bundle(run)
            elif run_id in self.bundles:
                self.bundles.pop(run_id, None)
        self._refresh_diagnostics(run)
        self._save()
        return run

    def get_entity_summary(self, dataset_id: str) -> EntitySummary:
        observations = self._normalize_records(dataset_id)
        patient_keys = {item.patient_key for item in observations}
        encounter_keys = {item.encounter_key for item in observations}
        concept_codes = {item.concept_code for item in observations}
        code_systems = sorted({item.provenance.canonical_code.split(":")[0] for item in observations})
        return EntitySummary(
            patient_count=len(patient_keys),
            encounter_count=len(encounter_keys),
            observation_count=len(observations),
            code_systems=code_systems,
            canonical_concepts=sorted(concept_codes),
        )

    def get_ontology_suggestions(self, dataset_id: str) -> list[OntologySuggestion]:
        self.get_dataset(dataset_id)
        suggestions: list[OntologySuggestion] = []
        for record in SEEDED_SOURCE_RECORDS[dataset_id]:
            canonical_code, canonical_display = CODE_TRANSLATIONS.get(
                (record.code_system, record.code_value),
                (f"{record.code_system}:{record.code_value}", record.code_display),
            )
            suggestions.append(
                OntologySuggestion(
                    alias=record.code_value,
                    canonical_code=canonical_code,
                    canonical_display=canonical_display,
                    confidence=0.97 if record.code_system != "LOCAL" else 0.86,
                    rationale=f"Mapped from {record.code_system} using seeded translation and normalization rules.",
                )
            )
        return suggestions

    def get_canonical_bundle(self, run_id: str) -> CanonicalBundle:
        run = self.get_run(run_id)
        if not self._bundle_ready(run):
            raise HTTPException(status_code=409, detail="canonical bundle is locked until entity-resolution and harmonization outputs are verified")
        bundle = self.bundles.get(run_id)
        if bundle is None:
            bundle = self._build_canonical_bundle(run)
            self.bundles[run_id] = bundle
            self._save()
        return bundle

    @staticmethod
    def _locate_activity(run: PipelineRunSummary, activity_key: str) -> ActivityRun:
        for activity in run.activities:
            if activity.key == activity_key:
                return activity
        raise HTTPException(status_code=404, detail="activity not found")

    @staticmethod
    def _definition(activity_key: str) -> PipelineActivityDefinition:
        for definition in ACTIVITY_DEFINITIONS:
            if definition.key == activity_key:
                return definition
        raise HTTPException(status_code=404, detail="activity definition not found")

    @staticmethod
    def _ensure_dependencies_selected(
        definition: PipelineActivityDefinition,
        selected: set[str],
        skipped: dict[str, str],
    ) -> None:
        for dependency in definition.depends_on:
            if dependency not in selected:
                raise HTTPException(status_code=400, detail=f"activity {definition.key} requires selected dependency {dependency}")
            if dependency in skipped:
                raise HTTPException(status_code=400, detail=f"activity {definition.key} cannot run when dependency {dependency} is skipped")

    def _ensure_dependencies_output_verified(self, run: PipelineRunSummary, activity_key: str) -> None:
        definition = self._definition(activity_key)
        for dependency in definition.depends_on:
            dependency_run = self._locate_activity(run, dependency)
            if dependency_run.skipped:
                raise HTTPException(status_code=409, detail=f"dependency {dependency} was skipped")
            if dependency_run.output_verification is None:
                raise HTTPException(status_code=409, detail=f"dependency {dependency} output must be verified first")
            if dependency_run.output_verification.decision != "approved":
                raise HTTPException(status_code=409, detail=f"dependency {dependency} output must be approved first")

    def _bundle_ready(self, run: PipelineRunSummary) -> bool:
        required = {"entity-resolution", "harmonization"}
        activity_map = {activity.key: activity for activity in run.activities}
        for activity_key in required:
            activity = activity_map.get(activity_key)
            if activity is None:
                return False
            if activity.output_verification is None or activity.output_verification.decision != "approved":
                return False
        return True

    def _refresh_diagnostics(self, run: PipelineRunSummary | PipelineRunPreview) -> PipelineRunSummary | PipelineRunPreview:
        activity_map = {activity.key: activity for activity in run.activities}
        policy_violations: list[str] = []
        run_hints: list[str] = []

        for activity in run.activities:
            definition = self._definition(activity.key)
            activity.depends_on = definition.depends_on
            blockers: list[str] = []
            hints: list[str] = []

            if activity.skipped:
                activity.diagnostics = ActivityDiagnostics(
                    blockers=[f"Activity skipped: {activity.skip_reason or 'no reason provided'}"],
                    remediation_hints=["Create a new run without skipping this activity if its outputs are needed."],
                    can_review_input=False,
                    can_review_output=False,
                )
                continue

            for dependency_key in definition.depends_on:
                dependency = activity_map.get(dependency_key)
                if dependency is None:
                    blockers.append(f"Missing dependency activity: {dependency_key}")
                    hints.append(f"Add {dependency_key} to the selected activity set before reviewing {activity.key}.")
                    policy_violations.append(f"{activity.key} is missing selected dependency {dependency_key}.")
                    continue
                if dependency.skipped:
                    blockers.append(f"Dependency skipped: {dependency.label}")
                    hints.append(f"Create a new run where {dependency.label} is included.")
                    policy_violations.append(f"{activity.key} depends on skipped activity {dependency.key}.")
                    continue
                if dependency.output_verification is None:
                    blockers.append(f"Dependency output pending review: {dependency.label}")
                    hints.append(f"Approve the output for {dependency.label} before reviewing {activity.label}.")
                    continue
                if dependency.output_verification.decision != "approved":
                    blockers.append(f"Dependency output not approved: {dependency.label}")
                    hints.append(f"Resolve the {dependency.output_verification.decision} decision on {dependency.label}.")

            can_review_input = len(blockers) == 0
            output_blockers = list(blockers)
            output_hints = list(hints)
            if activity.input_verification is None:
                output_blockers.append("Input review is pending.")
                output_hints.append(f"Approve input for {activity.label} before output review.")
            elif activity.input_verification.decision != "approved":
                output_blockers.append(f"Input review is {activity.input_verification.decision}.")
                output_hints.append(f"Resolve input review for {activity.label} before output review.")

            activity.diagnostics = ActivityDiagnostics(
                blockers=output_blockers if output_blockers else blockers,
                remediation_hints=output_hints if output_hints else hints,
                can_review_input=can_review_input,
                can_review_output=len(output_blockers) == 0,
            )

        bundle_ready = self._bundle_ready(run)
        bundle_lock_reason = "Canonical bundle ready for inspection."
        bundle_hints: list[str] = []
        if not bundle_ready:
            for key in ["entity-resolution", "harmonization"]:
                activity = activity_map.get(key)
                if activity is None:
                    bundle_lock_reason = f"Locked because required activity {key} is missing."
                    bundle_hints.append(f"Create a run that includes {key}.")
                    break
                if activity.output_verification is None:
                    bundle_lock_reason = f"Locked until {activity.label} output is approved."
                    bundle_hints.append(f"Complete input and output review for {activity.label}.")
                    break
                if activity.output_verification.decision != "approved":
                    bundle_lock_reason = f"Locked because {activity.label} output is {activity.output_verification.decision}."
                    bundle_hints.append(f"Resolve {activity.label} output review and approve it when corrected.")
                    break

        run.diagnostics = PipelineRunDiagnostics(
            bundle_ready=bundle_ready,
            bundle_lock_reason=bundle_lock_reason,
            policy_violations=sorted(set(policy_violations)),
            remediation_hints=sorted(set(run_hints + bundle_hints)),
        )
        return run

    def _init_db(self) -> None:
        with sqlite3.connect(self.storage_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS pipeline_runs (
                    run_id TEXT PRIMARY KEY,
                    run_json TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS canonical_bundles (
                    run_id TEXT PRIMARY KEY,
                    bundle_json TEXT NOT NULL
                )
                """
            )
            connection.commit()

    def _load(self) -> None:
        self.runs = {}
        self.bundles = {}
        with sqlite3.connect(self.storage_path) as connection:
            for run_id, run_json in connection.execute("SELECT run_id, run_json FROM pipeline_runs"):
                self.runs[run_id] = self._refresh_diagnostics(PipelineRunSummary.model_validate_json(run_json))
            for run_id, bundle_json in connection.execute("SELECT run_id, bundle_json FROM canonical_bundles"):
                self.bundles[run_id] = CanonicalBundle.model_validate_json(bundle_json)

    def _save(self) -> None:
        with sqlite3.connect(self.storage_path) as connection:
            connection.execute("DELETE FROM pipeline_runs")
            connection.execute("DELETE FROM canonical_bundles")
            connection.executemany(
                "INSERT INTO pipeline_runs (run_id, run_json) VALUES (?, ?)",
                [(run_id, run.model_dump_json()) for run_id, run in self.runs.items()],
            )
            connection.executemany(
                "INSERT INTO canonical_bundles (run_id, bundle_json) VALUES (?, ?)",
                [(run_id, bundle.model_dump_json()) for run_id, bundle in self.bundles.items()],
            )
            connection.commit()

    def _build_canonical_bundle(self, run: PipelineRunSummary) -> CanonicalBundle:
        observations = self._normalize_records(run.dataset_id)
        summary = self.get_entity_summary(run.dataset_id)
        return CanonicalBundle(
            run_id=run.run_id,
            dataset_id=run.dataset_id,
            entity_summary=summary,
            observations=observations,
        )

    def _normalize_records(self, dataset_id: str) -> list[CanonicalObservation]:
        dataset = self.get_dataset(dataset_id)
        records = SEEDED_SOURCE_RECORDS.get(dataset.id, [])
        observations: list[CanonicalObservation] = []
        for record in records:
            canonical_code, canonical_display = CODE_TRANSLATIONS.get(
                (record.code_system, record.code_value),
                (f"{record.code_system}:{record.code_value}", record.code_display),
            )
            normalized_unit, converter = UNIT_NORMALIZATIONS.get(
                record.measurement_unit,
                (record.measurement_unit, lambda value: value),
            )
            normalized_value = converter(record.measurement_value)
            patient_key = self._canonical_patient_key(record.patient_source_id)
            encounter_key = f"{dataset.id}:{record.encounter_source_id}"
            observations.append(
                CanonicalObservation(
                    patient_key=patient_key,
                    encounter_key=encounter_key,
                    concept_code=canonical_code,
                    concept_display=canonical_display,
                    measurement_name=record.measurement_name,
                    normalized_value=normalized_value,
                    normalized_unit=normalized_unit,
                    observed_at=record.observed_at,
                    provenance=NormalizationEvidence(
                        source_record_id=record.source_record_id,
                        original_code=f"{record.code_system}:{record.code_value}",
                        canonical_code=canonical_code,
                        original_unit=record.measurement_unit,
                        canonical_unit=normalized_unit,
                        transformation_notes=[
                            f"patient_source_id={record.patient_source_id}",
                            f"encounter_source_id={record.encounter_source_id}",
                        ],
                    ),
                )
            )
        return observations

    @staticmethod
    def _canonical_patient_key(source_patient_id: str) -> str:
        if source_patient_id.endswith("-A") or source_patient_id.endswith("-B"):
            return f"patient:{source_patient_id[:-2]}"
        if source_patient_id.endswith("-nightly"):
            return f"patient:{source_patient_id[:-8]}"
        return f"patient:{source_patient_id}"
