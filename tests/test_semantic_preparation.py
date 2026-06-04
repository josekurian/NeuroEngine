from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from semantic_preparation.main import app
from semantic_preparation.service import SemanticPreparationStore


tmp_dir = TemporaryDirectory()
app.dependency_overrides = {}
import semantic_preparation.main as semantic_preparation_main

semantic_preparation_main.store = SemanticPreparationStore(
    storage_path=Path(tmp_dir.name) / "semantic-runs.db"
)
client = TestClient(app)


def test_semantic_preparation_lists_seeded_datasets() -> None:
    response = client.get("/datasets")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) >= 2
    assert payload[0]["available_activities"]


def test_semantic_preparation_exposes_public_healthcare_dataset_catalog_metadata() -> None:
    response = client.get("/datasets")
    assert response.status_code == 200
    datasets = {item["id"]: item for item in response.json()}

    assert "synthea-synthetic-ehr" in datasets
    synthea = datasets["synthea-synthetic-ehr"]
    assert synthea["public_access"] is True
    assert "FHIR bundles" in synthea["data_modalities"]
    assert "FHIR ingestion validation" in synthea["insight_goals"]
    assert synthea["sources"][0]["download_url"] == "https://synthea.mitre.org/downloads"

    openfda = datasets["openfda-drug-events"]
    assert "RxNorm and MedDRA terminology binding" in openfda["preparation_focus"]
    assert openfda["sources"][0]["access_mode"] == "api"


def test_semantic_preparation_creates_and_reviews_dataset_intake_jobs() -> None:
    readiness_response = client.get("/datasets/openfda-drug-events/intake-readiness")
    assert readiness_response.status_code == 200
    readiness = readiness_response.json()
    assert readiness["readiness_status"] == "ready_for_intake_review"
    assert "api" in readiness["access_modes"]
    assert any("Adverse-event reports" in warning for warning in readiness["warnings"])

    create_response = client.post(
        "/intake/jobs",
        json={
            "dataset_id": "openfda-drug-events",
            "source_key": "openfda",
            "requested_by": "phase2-user",
            "intended_use": "pharmacovigilance signal preparation",
            "local_landing_zone": "local://neuroengine/openfda",
        },
    )
    assert create_response.status_code == 200
    intake = create_response.json()
    assert intake["dataset_id"] == "openfda-drug-events"
    assert intake["status"] == "ready_for_review"
    assert "retrieval manifest" in intake["expected_artifacts"]

    review_response = client.post(
        f"/intake/jobs/{intake['intake_id']}/review",
        json={"reviewer_id": "steward-a", "decision": "approved", "notes": "Access and source reviewed"},
    )
    assert review_response.status_code == 200
    reviewed = review_response.json()
    assert reviewed["status"] == "approved"
    assert reviewed["reviewer_id"] == "steward-a"


def test_semantic_preparation_generates_dataset_profiling_reports() -> None:
    response = client.post(
        "/profiling/reports",
        json={"dataset_id": "cms-synthetic-rif", "requested_by": "phase3-user", "include_sample_records": True},
    )

    assert response.status_code == 200
    report = response.json()
    assert report["dataset_id"] == "cms-synthetic-rif"
    assert report["sample_record_count"] == 2
    assert report["entity_summary"]["patient_count"] == 1
    assert report["quality_score"] < 1
    assert any(finding["dimension"] == "terminology" for finding in report["findings"])
    assert report["human_review_required"] is True

    list_response = client.get("/profiling/reports")
    assert list_response.status_code == 200
    assert any(item["profile_id"] == report["profile_id"] for item in list_response.json())


def test_semantic_preparation_generates_semantic_classification_reports() -> None:
    response = client.post(
        "/classification/reports",
        json={"dataset_id": "cms-synthetic-rif", "requested_by": "phase4-user", "confidence_threshold": 0.9},
    )

    assert response.status_code == 200
    report = response.json()
    assert report["dataset_id"] == "cms-synthetic-rif"
    assert report["mapping_count"] == 2
    assert report["high_confidence_count"] == 1
    assert report["review_required_count"] == 1
    assert any(mapping["source_code"] == "BP_SYS" and mapping["status"] == "review_required" for mapping in report["mappings"])
    assert any(candidate["alias"] == "BP_SYS" for candidate in report["ontology_optimization_candidates"])

    list_response = client.get("/classification/reports")
    assert list_response.status_code == 200
    assert any(item["classification_id"] == report["classification_id"] for item in list_response.json())


def test_semantic_preparation_generates_entity_resolution_reports() -> None:
    response = client.post(
        "/entity-resolution/reports",
        json={"dataset_id": "cms-synthetic-rif", "requested_by": "phase5-user"},
    )

    assert response.status_code == 200
    report = response.json()
    assert report["dataset_id"] == "cms-synthetic-rif"
    assert report["source_patient_count"] == 2
    assert report["canonical_patient_count"] == 1
    assert report["resolved_observation_count"] == 2
    assert report["bundle_readiness_status"] == "review_required"
    assert any(group["canonical_id"] == "patient:bene-771" for group in report["linkage_groups"])
    assert any(finding["dimension"] == "identifier-stability" for finding in report["harmonization_findings"])
    assert any(finding["dimension"] == "unit-harmonization" for finding in report["harmonization_findings"])

    list_response = client.get("/entity-resolution/reports")
    assert list_response.status_code == 200
    assert any(item["resolution_id"] == report["resolution_id"] for item in list_response.json())


def test_semantic_preparation_generates_labeling_reports() -> None:
    response = client.post(
        "/labeling/reports",
        json={"dataset_id": "cms-synthetic-rif", "requested_by": "phase6-user", "confidence_threshold": 0.9},
    )

    assert response.status_code == 200
    report = response.json()
    assert report["dataset_id"] == "cms-synthetic-rif"
    assert report["label_count"] == 2
    assert report["auto_labeled_count"] == 1
    assert report["adjudication_required_count"] == 1
    assert report["label_set_version"] == "cms-synthetic-rif-weak-labels-v1"
    assert any(label["label_value"] == "hypertension" for label in report["labels"])
    assert any("local-code semantic mapping" in item["reason"] for item in report["adjudication_queue"])

    list_response = client.get("/labeling/reports")
    assert list_response.status_code == 200
    assert any(item["labeling_id"] == report["labeling_id"] for item in list_response.json())


def test_semantic_preparation_creates_pipeline_run_with_skip_controls() -> None:
    response = client.post(
        "/pipeline/runs",
        json={
            "dataset_id": "mimic-iv-demo",
            "skipped_activities": {"deidentification": "credentialed internal experiment"},
            "requested_by": "phase1-user",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["dataset_id"] == "mimic-iv-demo"
    skipped = next(activity for activity in payload["activities"] if activity["key"] == "deidentification")
    assert skipped["skipped"] is True
    assert skipped["status"] == "skipped"
    assert payload["diagnostics"]["bundle_ready"] is False
    assert payload["diagnostics"]["bundle_lock_reason"] == "Locked until Entity extraction and entity resolution output is approved."


def test_semantic_preparation_previews_pipeline_run_without_persisting() -> None:
    before_count = len(client.get("/pipeline/runs").json())
    response = client.post(
        "/pipeline/runs/preview",
        json={
            "dataset_id": "mimic-iv-demo",
            "selected_activities": ["dataset-registration", "connector-ingest"],
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["dataset_id"] == "mimic-iv-demo"
    assert "run_id" not in payload
    assert [activity["key"] for activity in payload["activities"]] == ["dataset-registration", "connector-ingest"]
    assert payload["diagnostics"]["bundle_lock_reason"] == "Locked because required activity entity-resolution is missing."
    assert len(client.get("/pipeline/runs").json()) == before_count


def test_semantic_preparation_rejects_blank_skip_reasons() -> None:
    response = client.post(
        "/pipeline/runs",
        json={
            "dataset_id": "mimic-iv-demo",
            "skipped_activities": {"deidentification": "   "},
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "skip reason required: deidentification"


def test_semantic_preparation_rejects_unknown_activity_keys() -> None:
    selected_response = client.post(
        "/pipeline/runs",
        json={
            "dataset_id": "mimic-iv-demo",
            "selected_activities": ["dataset-registration", "made-up-step"],
        },
    )
    assert selected_response.status_code == 400
    assert selected_response.json()["detail"] == "unknown selected activity: made-up-step"

    skipped_response = client.post(
        "/pipeline/runs",
        json={
            "dataset_id": "mimic-iv-demo",
            "skipped_activities": {"made-up-step": "not needed"},
        },
    )
    assert skipped_response.status_code == 400
    assert skipped_response.json()["detail"] == "unknown skipped activity: made-up-step"


def test_semantic_preparation_rejects_skip_for_unselected_activity() -> None:
    response = client.post(
        "/pipeline/runs",
        json={
            "dataset_id": "mimic-iv-demo",
            "selected_activities": ["dataset-registration"],
            "skipped_activities": {"deidentification": "not needed for this replay"},
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "skipped activity must be selected: deidentification"


def test_semantic_preparation_verifies_activity_input_and_output() -> None:
    run = client.post("/pipeline/runs", json={"dataset_id": "cms-synthetic-rif"}).json()
    run_id = run["run_id"]

    input_response = client.post(
        f"/pipeline/runs/{run_id}/activities/dataset-registration/verify-input",
        json={"reviewer_id": "reviewer-a", "decision": "approved", "notes": "Input contract reviewed"},
    )
    assert input_response.status_code == 200
    input_activity = next(
        activity for activity in input_response.json()["activities"] if activity["key"] == "dataset-registration"
    )
    assert input_activity["status"] == "input_verified"

    output_response = client.post(
        f"/pipeline/runs/{run_id}/activities/dataset-registration/verify-output",
        json={"reviewer_id": "reviewer-b", "decision": "approved", "notes": "Output package approved"},
    )
    assert output_response.status_code == 200
    output_activity = next(
        activity for activity in output_response.json()["activities"] if activity["key"] == "dataset-registration"
    )
    assert output_activity["status"] == "output_verified"


def test_semantic_preparation_exposes_run_audit_trail() -> None:
    run = client.post("/pipeline/runs", json={"dataset_id": "cms-synthetic-rif"}).json()
    run_id = run["run_id"]

    client.post(
        f"/pipeline/runs/{run_id}/activities/dataset-registration/verify-input",
        json={"reviewer_id": "reviewer-a", "decision": "approved", "notes": "Input contract reviewed"},
    )
    client.post(
        f"/pipeline/runs/{run_id}/activities/dataset-registration/verify-output",
        json={"reviewer_id": "reviewer-b", "decision": "approved", "notes": "Output package approved"},
    )

    response = client.get(f"/pipeline/runs/{run_id}/audit")
    assert response.status_code == 200
    events = response.json()
    assert events[0]["event_type"] == "run_created"
    assert any(event["event_type"] == "input_review" and event["decision"] == "approved" for event in events)
    assert any(event["event_type"] == "output_review" and event["actor_id"] == "reviewer-b" for event in events)
    assert events[-1]["event_type"] == "bundle_status"


def test_semantic_preparation_returns_backend_diagnostics_for_blockers() -> None:
    run = client.post("/pipeline/runs", json={"dataset_id": "mimic-iv-demo"}).json()

    connector = next(activity for activity in run["activities"] if activity["key"] == "connector-ingest")
    assert connector["depends_on"] == ["dataset-registration"]
    assert connector["diagnostics"]["can_review_input"] is False
    assert "Dependency output pending review: Dataset registration and access validation" in connector["diagnostics"]["blockers"]
    assert "Approve the output for Dataset registration and access validation before reviewing Secure download or connector ingest." in connector["diagnostics"]["remediation_hints"]

    registration = next(activity for activity in run["activities"] if activity["key"] == "dataset-registration")
    assert registration["diagnostics"]["can_review_input"] is True
    assert registration["diagnostics"]["can_review_output"] is False
    assert "Input review is pending." in registration["diagnostics"]["blockers"]

    assert run["diagnostics"]["bundle_ready"] is False
    assert run["diagnostics"]["remediation_hints"]


def test_semantic_preparation_diagnostics_support_partial_runs() -> None:
    response = client.post(
        "/pipeline/runs",
        json={
            "dataset_id": "mimic-iv-demo",
            "selected_activities": ["dataset-registration", "connector-ingest"],
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["diagnostics"]["bundle_ready"] is False
    assert payload["diagnostics"]["bundle_lock_reason"] == "Locked because required activity entity-resolution is missing."


def test_semantic_preparation_builds_entity_summary_and_canonical_bundle() -> None:
    summary_response = client.get("/datasets/cms-synthetic-rif/entity-summary")
    assert summary_response.status_code == 200
    summary_payload = summary_response.json()
    assert summary_payload["patient_count"] == 1
    assert summary_payload["observation_count"] == 2

    run = client.post("/pipeline/runs", json={"dataset_id": "cms-synthetic-rif"}).json()
    run_id = run["run_id"]

    locked_response = client.get(f"/pipeline/runs/{run_id}/canonical-bundle")
    assert locked_response.status_code == 409

    for activity in [
        "dataset-registration",
        "connector-ingest",
        "schema-profiling",
        "semantic-classification",
        "entity-resolution",
        "harmonization",
    ]:
        input_verify = client.post(
            f"/pipeline/runs/{run_id}/activities/{activity}/verify-input",
            json={"reviewer_id": "reviewer-a", "decision": "approved", "notes": f"{activity} input approved"},
        )
        assert input_verify.status_code == 200
        output_verify = client.post(
            f"/pipeline/runs/{run_id}/activities/{activity}/verify-output",
            json={"reviewer_id": "reviewer-b", "decision": "approved", "notes": f"{activity} output approved"},
        )
        assert output_verify.status_code == 200

    bundle_response = client.get(f"/pipeline/runs/{run_id}/canonical-bundle")
    assert bundle_response.status_code == 200
    bundle = bundle_response.json()
    assert bundle["entity_summary"]["patient_count"] == 1
    normalized = next(
        observation for observation in bundle["observations"] if observation["concept_code"] == "LOINC:8480-6"
    )
    assert normalized["normalized_unit"] == "mmHg"
    assert normalized["normalized_value"] == 120.01


def test_semantic_preparation_persists_runs_to_storage() -> None:
    create_response = client.post("/pipeline/runs", json={"dataset_id": "mimic-iv-demo"})
    assert create_response.status_code == 200

    reloaded_store = SemanticPreparationStore(storage_path=Path(tmp_dir.name) / "semantic-runs.db")
    runs = reloaded_store.list_runs()
    assert any(run.dataset_id == "mimic-iv-demo" for run in runs)


def test_semantic_preparation_supports_changes_requested_and_rejected_reviews() -> None:
    run = client.post("/pipeline/runs", json={"dataset_id": "mimic-iv-demo"}).json()
    run_id = run["run_id"]

    input_response = client.post(
        f"/pipeline/runs/{run_id}/activities/dataset-registration/verify-input",
        json={"reviewer_id": "reviewer-a", "decision": "changes_requested", "notes": "Need corrected metadata"},
    )
    assert input_response.status_code == 200
    input_activity = next(
        activity for activity in input_response.json()["activities"] if activity["key"] == "dataset-registration"
    )
    assert input_activity["status"] == "input_changes_requested"

    blocked_output = client.post(
        f"/pipeline/runs/{run_id}/activities/dataset-registration/verify-output",
        json={"reviewer_id": "reviewer-b", "decision": "approved", "notes": "Should be blocked"},
    )
    assert blocked_output.status_code == 409
