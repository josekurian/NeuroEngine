from fastapi.testclient import TestClient

from neuro_gateway.main import app as gateway_app
from seizure_intelligence_service.main import app as seizure_app
from neuro_wellness_service.main import app as wellness_app


gateway_client = TestClient(gateway_app)
wellness_client = TestClient(wellness_app)
seizure_client = TestClient(seizure_app)


def test_gateway_catalog_has_clinical_services() -> None:
    response = gateway_client.get("/api/catalog")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 7
    assert payload[0]["port"] == 8054


def test_gateway_accepts_seeded_admin_sign_in() -> None:
    response = gateway_client.post(
        "/api/auth/admin/sign-in",
        json={"username": "admin", "password": "Welcome12345"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["access_token"] == "local-admin-token"
    assert payload["user"]["role"] == "administrator"


def test_gateway_accepts_admin_sign_in_alias() -> None:
    response = gateway_client.post(
        "/api/admin/sign-in",
        json={"username": "admin", "password": "Welcome12345"},
    )

    assert response.status_code == 200
    assert response.json()["user"]["username"] == "admin"


def test_gateway_rejects_invalid_admin_sign_in() -> None:
    response = gateway_client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "wrong"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "invalid admin credentials"


def test_neuro_wellness_service_info() -> None:
    response = wellness_client.get("/service-info")
    assert response.status_code == 200
    payload = response.json()
    assert payload["key"] == "neuro-wellness"
    assert payload["port"] == 8054


def test_seizure_intelligence_service_info() -> None:
    response = seizure_client.get("/service-info")
    assert response.status_code == 200
    payload = response.json()
    assert payload["key"] == "seizure-intelligence"
    assert payload["port"] == 8055


def test_gateway_runtime_aggregates_neuro_wellness() -> None:
    response = gateway_client.get("/api/runtime/neuro-wellness")

    assert response.status_code == 200
    payload = response.json()
    assert payload["catalog"]["key"] == "neuro-wellness"
    assert payload["health"]["status"] == "ok"
    assert payload["testing_steps"]


def test_gateway_runtime_samples_run_for_seizure_intelligence() -> None:
    response = gateway_client.post("/api/runtime/seizure-intelligence/samples/triage-high-risk/run")

    assert response.status_code == 200
    payload = response.json()
    assert payload["service_key"] == "seizure-intelligence"
    assert payload["result"]["risk_band"] == "high"


def test_gateway_exposes_wearable_adapter_catalog() -> None:
    response = gateway_client.get("/api/wearables/adapters")

    assert response.status_code == 200
    payload = response.json()
    assert payload["server"] == "wearable-mcp"
    assert len(payload["adapters"]) == 4


def test_gateway_runs_wearable_sample_ingest_for_neuro_wellness() -> None:
    response = gateway_client.post("/api/wearables/samples/whoop/ingest/neuro-wellness")

    assert response.status_code == 200
    payload = response.json()
    assert payload["service_key"] == "neuro-wellness"
    assert payload["vendor_key"] == "whoop"
    assert payload["normalized_record_count"] == 2


def test_gateway_exposes_semantic_preparation_datasets() -> None:
    response = gateway_client.get("/api/data-preparation/datasets")

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) >= 2
    assert payload[0]["id"]


def test_gateway_exposes_ai_agent_orchestration() -> None:
    catalog_response = gateway_client.get("/api/ai-agents/catalog")
    assert catalog_response.status_code == 200
    catalog = catalog_response.json()
    assert any(agent["key"] == "reviewer-copilot" for agent in catalog["agents"])
    assert any(tuning["key"] == "prompt-optimization" for tuning in catalog["tuning_capabilities"])

    preview_response = gateway_client.post(
        "/api/ai-agents/runs/preview",
        json={
            "agent_key": "data-preparation-orchestrator",
            "objective": "Plan next governed preparation step.",
            "dataset_id": "cms-synthetic-rif",
        },
    )
    assert preview_response.status_code == 200
    preview = preview_response.json()
    assert preview["status"] == "dry_run_preview"
    assert preview["responses_payload"]["tools"]

    tuning_catalog_response = gateway_client.get("/api/ai-tunings/catalog")
    assert tuning_catalog_response.status_code == 200
    assert any(tuning["key"] == "eval-driven-tuning" for tuning in tuning_catalog_response.json())

    tuning_preview_response = gateway_client.post(
        "/api/ai-tunings/plans/preview",
        json={
            "objective": "Preview all governed AI tuning layers.",
            "dataset_id": "cms-synthetic-rif",
            "target_agent_key": "data-preparation-orchestrator",
        },
    )
    assert tuning_preview_response.status_code == 200
    tuning_preview = tuning_preview_response.json()
    assert tuning_preview["status"] == "dry_run_preview"
    assert len(tuning_preview["selected_tunings"]) == 15


def test_gateway_exposes_tuning_registry_records() -> None:
    registry_response = gateway_client.get("/api/ai-tunings/registry")
    assert registry_response.status_code == 200
    registry = registry_response.json()
    assert any(record["record_id"] == "toolbox-safety-routing-v1" for record in registry)
    assert any(record["record_id"] == "semantic-classification-confidence-v1" for record in registry)

    toolbox_response = gateway_client.get("/api/ai-tunings/registry?source_flow=openai-toolbox")
    assert toolbox_response.status_code == 200
    assert all(record["source_flow"] == "openai-toolbox" for record in toolbox_response.json())

    summary_response = gateway_client.get("/api/ai-tunings/registry/summary")
    assert summary_response.status_code == 200
    summary = summary_response.json()
    assert summary["total_records"] >= 4
    assert summary["by_source_flow"]["semantic-preparation"] >= 2


def test_gateway_edits_reviews_and_promotes_tuning_registry_record() -> None:
    create_response = gateway_client.post(
        "/api/ai-tunings/registry",
        json={
            "name": "Reviewer copilot prompt pack gateway test",
            "tuning_type": "prompt-policy",
            "owner": "Clinical AI Governance",
            "dataset_id": "mimic-iv-demo",
            "source_flow": "agent-orchestration",
            "target": "Reviewer Copilot semantic mapping explanation prompt pack",
            "model_or_tool_config": {"model": "gpt-5.5", "prompt_pack_version": "reviewer-copilot-gateway"},
            "thresholds": {"unsafe_directive_recall_floor": 0.99},
            "eval_set": {
                "eval_set_id": "eval-reviewer-copilot-gateway",
                "name": "Reviewer copilot gateway eval",
                "description": "Mapping explanation and unsafe directive cases.",
                "sample_count": 24,
                "metrics": {"unsafe_directive_recall": 0.99},
                "required_pass_thresholds": {"unsafe_directive_recall": 0.99},
            },
            "reviewer_status": "ready_for_review",
            "promotion_decision": "not_requested",
            "safety_gates": ["Human reviewer keeps final approval authority."],
            "evidence": ["Prompt pack dry-run preview completed."],
        },
    )
    assert create_response.status_code == 200
    created = create_response.json()
    record_id = created["record_id"]

    created["thresholds"]["unsafe_directive_recall_floor"] = 0.995
    editable_payload = {
        key: created[key]
        for key in [
            "name",
            "tuning_type",
            "owner",
            "dataset_id",
            "source_flow",
            "target",
            "model_or_tool_config",
            "thresholds",
            "eval_set",
            "reviewer_status",
            "promotion_decision",
            "safety_gates",
            "evidence",
            "notes",
        ]
    }
    update_response = gateway_client.put(f"/api/ai-tunings/registry/{record_id}", json=editable_payload)
    assert update_response.status_code == 200
    assert update_response.json()["thresholds"]["unsafe_directive_recall_floor"] == 0.995

    review_response = gateway_client.post(
        f"/api/ai-tunings/registry/{record_id}/review",
        json={"reviewer_id": "gateway-reviewer", "reviewer_status": "approved", "notes": "Approved."},
    )
    assert review_response.status_code == 200
    assert review_response.json()["reviewer_status"] == "approved"

    promotion_response = gateway_client.post(
        f"/api/ai-tunings/registry/{record_id}/promotion",
        json={
            "decided_by": "gateway-release-owner",
            "promotion_decision": "approved_for_shadow",
            "notes": "Approved for shadow.",
        },
    )
    assert promotion_response.status_code == 200
    assert promotion_response.json()["promotion_decision"] == "approved_for_shadow"


def test_gateway_exposes_openai_toolbox() -> None:
    catalog_response = gateway_client.get("/api/openai-toolbox/catalog")
    assert catalog_response.status_code == 200
    catalog = catalog_response.json()
    assert any(tool["key"] == "clinical_safety_audit" for tool in catalog["tools"])
    assert any(connector["key"] == "fhir-sandbox" for connector in catalog["mcp_connectors"])

    execute_response = gateway_client.post(
        "/api/openai-toolbox/execute",
        json={
            "tool_name": "clinical_safety_audit",
            "arguments": {"prompt": "Review PT-90412 telemetry and suggest clinician follow-up questions."},
        },
    )
    assert execute_response.status_code == 200
    execution = execute_response.json()
    assert execution["tool_name"] == "clinical_safety_audit"
    assert execution["result"]["safety_verdict"] in {"compliant_support_prompt", "human_review_required"}

    preview_response = gateway_client.post(
        "/api/openai-toolbox/responses/preview",
        json={
            "objective": "Preview a ToolBox Responses run.",
            "selected_tools": ["clinical_safety_audit"],
        },
    )
    assert preview_response.status_code == 200
    preview = preview_response.json()
    assert preview["status"] == "dry_run_preview"
    assert preview["responses_payload"]["tools"][0]["name"] == "clinical_safety_audit"

    connectors_response = gateway_client.get("/api/openai-toolbox/mcp/connectors")
    assert connectors_response.status_code == 200
    assert any(connector["category"] == "fhir" for connector in connectors_response.json())

    documentation_response = gateway_client.get("/api/openai-toolbox/documentation/artifacts")
    assert documentation_response.status_code == 200
    assert any(artifact["dataset_id"] == "synthea-synthetic-ehr" for artifact in documentation_response.json())

    documentation_preview_response = gateway_client.post(
        "/api/openai-toolbox/documentation/reviews/preview",
        json={"dataset_id": "synthea-synthetic-ehr", "review_focus": ["license", "schema", "quality"]},
    )
    assert documentation_preview_response.status_code == 200
    documentation_preview = documentation_preview_response.json()
    assert documentation_preview["status"] == "dry_run_preview"
    assert documentation_preview["responses_payload_preview"]["tools"][0]["type"] == "file_search"


def test_gateway_openapi_includes_detailed_examples() -> None:
    response = gateway_client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    assert schema["servers"][0]["url"] == "http://localhost:8052"
    assert "x-neuroengine-docs" in schema

    run_post = schema["paths"]["/api/data-preparation/runs"]["post"]
    assert run_post["summary"] == "Create preparation pipeline run"
    assert "full_run" in run_post["requestBody"]["content"]["application/json"]["examples"]
    assert "created" in run_post["responses"]["200"]["content"]["application/json"]["examples"]

    classification_post = schema["paths"]["/api/data-preparation/classification/reports"]["post"]
    assert classification_post["tags"] == ["Semantic Classification"]
    assert "cms_default" in classification_post["requestBody"]["content"]["application/json"]["examples"]

    agent_preview_post = schema["paths"]["/api/ai-agents/runs/preview"]["post"]
    assert agent_preview_post["tags"] == ["AI Agent Orchestration"]
    assert "data_preparation_orchestrator" in agent_preview_post["requestBody"]["content"]["application/json"]["examples"]
    assert "dry_run_payload" in agent_preview_post["responses"]["200"]["content"]["application/json"]["examples"]

    tuning_preview_post = schema["paths"]["/api/ai-tunings/plans/preview"]["post"]
    assert tuning_preview_post["tags"] == ["AI Tuning"]
    assert "all_tunings" in tuning_preview_post["requestBody"]["content"]["application/json"]["examples"]
    assert "preview" in tuning_preview_post["responses"]["200"]["content"]["application/json"]["examples"]

    tuning_registry_get = schema["paths"]["/api/ai-tunings/registry"]["get"]
    assert tuning_registry_get["tags"] == ["AI Tuning"]
    assert "registry" in tuning_registry_get["responses"]["200"]["content"]["application/json"]["examples"]

    tuning_registry_put = schema["paths"]["/api/ai-tunings/registry/{record_id}"]["put"]
    assert tuning_registry_put["tags"] == ["AI Tuning"]
    assert "update_threshold" in tuning_registry_put["requestBody"]["content"]["application/json"]["examples"]

    tuning_registry_review = schema["paths"]["/api/ai-tunings/registry/{record_id}/review"]["post"]
    assert tuning_registry_review["tags"] == ["AI Tuning"]
    assert "approve" in tuning_registry_review["requestBody"]["content"]["application/json"]["examples"]

    toolbox_post = schema["paths"]["/api/openai-toolbox/execute"]["post"]
    assert toolbox_post["tags"] == ["OpenAI ToolBox"]
    assert "clinical_safety" in toolbox_post["requestBody"]["content"]["application/json"]["examples"]

    toolbox_responses_preview = schema["paths"]["/api/openai-toolbox/responses/preview"]["post"]
    assert toolbox_responses_preview["tags"] == ["OpenAI ToolBox"]
    assert "safety_and_forecast" in toolbox_responses_preview["requestBody"]["content"]["application/json"]["examples"]

    documentation_preview = schema["paths"]["/api/openai-toolbox/documentation/reviews/preview"]["post"]
    assert documentation_preview["tags"] == ["OpenAI ToolBox"]
    assert "synthea_docs" in documentation_preview["requestBody"]["content"]["application/json"]["examples"]
    assert "file_search_preview" in documentation_preview["responses"]["200"]["content"]["application/json"]["examples"]


def test_gateway_openapi_masks_password_examples() -> None:
    response = gateway_client.get("/openapi.json")

    assert response.status_code == 200
    schema_text = response.text
    assert "Welcome12345" not in schema_text
    assert "wrong-password" not in schema_text

    login_post = response.json()["paths"]["/api/auth/login"]["post"]
    examples = login_post["requestBody"]["content"]["application/json"]["examples"]
    assert examples["default_admin"]["value"]["password"] == "********"


def test_gateway_manages_semantic_preparation_intake_jobs() -> None:
    readiness_response = gateway_client.get("/api/data-preparation/datasets/synthea-synthetic-ehr/intake-readiness")
    assert readiness_response.status_code == 200
    readiness = readiness_response.json()
    assert readiness["dataset_id"] == "synthea-synthetic-ehr"
    assert "download" in readiness["access_modes"]

    create_response = gateway_client.post(
        "/api/data-preparation/intake/jobs",
        json={
            "dataset_id": "synthea-synthetic-ehr",
            "source_key": "synthea",
            "requested_by": "gateway-test",
            "intended_use": "FHIR synthetic patient testing",
        },
    )
    assert create_response.status_code == 200
    intake = create_response.json()
    assert intake["status"] == "ready_for_review"

    review_response = gateway_client.post(
        f"/api/data-preparation/intake/jobs/{intake['intake_id']}/review",
        json={"reviewer_id": "gateway-reviewer", "decision": "approved", "notes": "Ready for ingest"},
    )
    assert review_response.status_code == 200
    assert review_response.json()["status"] == "approved"


def test_gateway_creates_semantic_preparation_profiling_report() -> None:
    response = gateway_client.post(
        "/api/data-preparation/profiling/reports",
        json={"dataset_id": "mimic-iv-demo", "requested_by": "gateway-test"},
    )

    assert response.status_code == 200
    report = response.json()
    assert report["dataset_id"] == "mimic-iv-demo"
    assert report["sample_record_count"] == 2
    assert any(finding["dimension"] == "access-control" for finding in report["findings"])


def test_gateway_creates_semantic_preparation_classification_report() -> None:
    response = gateway_client.post(
        "/api/data-preparation/classification/reports",
        json={"dataset_id": "cms-synthetic-rif", "requested_by": "gateway-test"},
    )

    assert response.status_code == 200
    report = response.json()
    assert report["dataset_id"] == "cms-synthetic-rif"
    assert report["mapping_count"] == 2
    assert report["review_required_count"] == 1


def test_gateway_creates_semantic_preparation_entity_resolution_report() -> None:
    response = gateway_client.post(
        "/api/data-preparation/entity-resolution/reports",
        json={"dataset_id": "cms-synthetic-rif", "requested_by": "gateway-test"},
    )

    assert response.status_code == 200
    report = response.json()
    assert report["dataset_id"] == "cms-synthetic-rif"
    assert report["source_patient_count"] == 2
    assert report["canonical_patient_count"] == 1
    assert report["resolved_observation_count"] == 2


def test_gateway_creates_semantic_preparation_labeling_report() -> None:
    response = gateway_client.post(
        "/api/data-preparation/labeling/reports",
        json={"dataset_id": "cms-synthetic-rif", "requested_by": "gateway-test"},
    )

    assert response.status_code == 200
    report = response.json()
    assert report["dataset_id"] == "cms-synthetic-rif"
    assert report["label_count"] == 2
    assert report["adjudication_required_count"] == 1


def test_gateway_creates_semantic_preparation_run() -> None:
    response = gateway_client.post(
        "/api/data-preparation/runs",
        json={"dataset_id": "mimic-iv-demo", "skipped_activities": {"deidentification": "sandbox replay"}},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["dataset_id"] == "mimic-iv-demo"
    assert any(activity["key"] == "deidentification" for activity in payload["activities"])
    assert payload["diagnostics"]["bundle_ready"] is False
    assert payload["diagnostics"]["bundle_lock_reason"]
    connector = next(activity for activity in payload["activities"] if activity["key"] == "connector-ingest")
    assert connector["diagnostics"]["blockers"]


def test_gateway_previews_semantic_preparation_run() -> None:
    response = gateway_client.post(
        "/api/data-preparation/runs/preview",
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


def test_gateway_rejects_semantic_preparation_blank_skip_reason() -> None:
    response = gateway_client.post(
        "/api/data-preparation/runs",
        json={"dataset_id": "mimic-iv-demo", "skipped_activities": {"deidentification": ""}},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "skip reason required: deidentification"


def test_gateway_rejects_semantic_preparation_unknown_activity() -> None:
    response = gateway_client.post(
        "/api/data-preparation/runs",
        json={"dataset_id": "mimic-iv-demo", "skipped_activities": {"not-a-real-step": "bad input"}},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "unknown skipped activity: not-a-real-step"


def test_gateway_exposes_semantic_preparation_run_audit() -> None:
    create_response = gateway_client.post(
        "/api/data-preparation/runs",
        json={"dataset_id": "mimic-iv-demo"},
    )
    run_id = create_response.json()["run_id"]

    response = gateway_client.get(f"/api/data-preparation/runs/{run_id}/audit")

    assert response.status_code == 200
    payload = response.json()
    assert payload[0]["event_type"] == "run_created"
    assert payload[-1]["event_type"] == "bundle_status"


def test_gateway_exposes_phase2_entity_summary() -> None:
    response = gateway_client.get("/api/data-preparation/datasets/cms-synthetic-rif/entity-summary")

    assert response.status_code == 200
    payload = response.json()
    assert payload["patient_count"] == 1
