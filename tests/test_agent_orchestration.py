from fastapi.testclient import TestClient

from agent_orchestration.main import app


client = TestClient(app)


def test_agent_orchestration_exposes_catalog() -> None:
    response = client.get("/agents/catalog")

    assert response.status_code == 200
    payload = response.json()
    assert any(agent["key"] == "data-preparation-orchestrator" for agent in payload["agents"])
    assert any(tool["key"] == "create_profiling_report" for tool in payload["tools"])
    assert any(tuning["key"] == "supervised-fine-tuning" for tuning in payload["tuning_capabilities"])
    assert any(tuning["key"] == "cost-latency-tuning" for tuning in payload["tuning_capabilities"])
    assert "web_search_preview" in payload["hosted_tool_options"]
    assert any("Azure Health Data Services" in target for target in payload["cloud_expansion_targets"])


def test_agent_orchestration_previews_responses_payload() -> None:
    response = client.post(
        "/agents/runs/preview",
        json={
            "agent_key": "data-preparation-orchestrator",
            "objective": "Plan safe preparation for claims data.",
            "dataset_id": "cms-synthetic-rif",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "dry_run_preview"
    assert payload["responses_payload"]["model"]
    assert any(tool["type"] == "function" for tool in payload["responses_payload"]["tools"])
    assert "create_profiling_report" in payload["selected_tool_keys"]


def test_agent_orchestration_requires_api_key_for_execute_mode() -> None:
    response = client.post(
        "/agents/runs",
        json={
            "agent_key": "data-preparation-orchestrator",
            "objective": "Execute data-preparation plan.",
            "dataset_id": "cms-synthetic-rif",
            "mode": "execute",
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "OPENAI_API_KEY is required for execute mode; use dry_run to preview payloads."


def test_agent_orchestration_previews_all_tuning_types() -> None:
    catalog_response = client.get("/tunings/catalog")
    assert catalog_response.status_code == 200
    catalog = catalog_response.json()
    assert len(catalog) == 15
    assert {item["key"] for item in catalog} >= {
        "supervised-fine-tuning",
        "reinforcement-fine-tuning",
        "direct-preference-optimization",
        "model-distillation",
        "vision-multimodal-fine-tuning",
        "prompt-optimization",
        "rag-retrieval-tuning",
        "tool-selection-tuning",
        "hyperparameter-tuning",
        "eval-driven-tuning",
        "safety-guardrail-tuning",
        "dataset-curation-tuning",
        "federated-tuning",
        "continual-monitoring-tuning",
        "cost-latency-tuning",
    }

    preview_response = client.post(
        "/tunings/plans/preview",
        json={
            "objective": "Prepare all requested AI tuning types.",
            "dataset_id": "cms-synthetic-rif",
            "target_agent_key": "data-preparation-orchestrator",
        },
    )

    assert preview_response.status_code == 200
    preview = preview_response.json()
    assert preview["status"] == "dry_run_preview"
    assert len(preview["selected_tunings"]) == 15
    assert "baseline evaluation result" in preview["required_evidence"]
    assert preview["responses_payload_preview"]["tools"][0]["name"] == "preview_tuning_plan"
