from fastapi.testclient import TestClient

from openai_toolbox.main import app


client = TestClient(app)


def test_openai_toolbox_exposes_openai_function_tools() -> None:
    response = client.get("/tools/catalog")

    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == "openai-toolbox"
    assert any(tool["key"] == "clinical_safety_audit" for tool in payload["tools"])
    assert any(connector["key"] == "fhir-sandbox" for connector in payload["mcp_connectors"])
    assert "remote_mcp" in payload["hosted_openai_tools"]

    tools_response = client.get("/tools/openai")
    assert tools_response.status_code == 200
    tools = tools_response.json()
    assert any(tool["type"] == "function" and tool["name"] == "cgm_glucose_trend" for tool in tools)


def test_openai_toolbox_executes_deterministic_tool() -> None:
    response = client.post(
        "/tools/execute",
        json={
            "tool_name": "cgm_glucose_trend",
            "arguments": {"readings": [92.0, 94.5, 96.0, 95.4, 98.1]},
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "completed"
    assert payload["result"]["current_glucose_mg_dl"] == 98.1
    assert payload["openai_function_call"]["name"] == "cgm_glucose_trend"


def test_openai_toolbox_mcp_call_wrapper() -> None:
    response = client.post(
        "/mcp/call",
        json={
            "name": "timeseries_forecast_preview",
            "arguments": {"history": [10, 12, 14], "horizon": 2, "metric_type": "sandbox"},
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["isError"] is False
    assert payload["structuredContent"]["result"]["forecast_values"] == [16.0, 18.0]


def test_openai_toolbox_previews_responses_payload() -> None:
    response = client.post(
        "/responses/preview",
        json={
            "objective": "Build a governed ToolBox plan.",
            "selected_tools": ["clinical_safety_audit", "cgm_glucose_trend"],
            "mode": "dry_run",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "dry_run_preview"
    assert payload["responses_payload"]["model"]
    assert [tool["name"] for tool in payload["responses_payload"]["tools"]] == [
        "clinical_safety_audit",
        "cgm_glucose_trend",
    ]


def test_openai_toolbox_reviews_dataset_documentation_with_file_search_preview() -> None:
    artifacts_response = client.get("/documentation/artifacts?dataset_id=synthea-synthetic-ehr")
    assert artifacts_response.status_code == 200
    artifacts = artifacts_response.json()
    assert {artifact["artifact_id"] for artifact in artifacts} == {"synthea-license", "synthea-fhir-schema"}
    assert all(artifact["vector_store_id"] == "vs_synthea_docs_placeholder" for artifact in artifacts)

    preview_response = client.post(
        "/documentation/reviews/preview",
        json={
            "dataset_id": "synthea-synthetic-ehr",
            "artifact_ids": ["synthea-license", "synthea-fhir-schema"],
            "review_focus": ["license", "schema", "quality"],
        },
    )

    assert preview_response.status_code == 200
    preview = preview_response.json()
    assert preview["status"] == "dry_run_preview"
    assert preview["human_review_required"] is True
    assert any(finding["dimension"] == "license" for finding in preview["findings"])
    assert any(finding["dimension"] == "schema" for finding in preview["findings"])
    file_search_tool = preview["responses_payload_preview"]["tools"][0]
    assert file_search_tool["type"] == "file_search"
    assert file_search_tool["vector_store_ids"] == ["vs_synthea_docs_placeholder"]


def test_openai_toolbox_executes_documentation_review_tool() -> None:
    response = client.post(
        "/tools/execute",
        json={
            "tool_name": "documentation_review",
            "arguments": {
                "dataset_id": "openfda-drug-events",
                "artifact_ids": ["openfda-schema"],
                "review_focus": ["schema", "quality"],
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["tool_name"] == "documentation_review"
    assert payload["result"]["dataset_id"] == "openfda-drug-events"
    assert payload["result"]["status"] == "dry_run_preview"
    assert any(finding["dimension"] == "quality" for finding in payload["result"]["findings"])


def test_openai_toolbox_manages_remote_mcp_connectors() -> None:
    create_response = client.post(
        "/mcp/connectors",
        json={
            "key": "local-fhir-dev",
            "label": "Local FHIR Dev",
            "category": "fhir",
            "server_url": "http://localhost:9999/sse",
            "description": "Local read-only FHIR MCP server for development.",
            "allowed_tools": ["fhir.search"],
        },
    )
    assert create_response.status_code == 200
    assert create_response.json()["require_approval"] == "always"

    preview_response = client.post(
        "/responses/preview",
        json={
            "objective": "Preview MCP connector routing.",
            "selected_tools": ["clinical_safety_audit"],
            "include_remote_mcp": True,
            "remote_mcp_connector_keys": ["local-fhir-dev"],
        },
    )
    assert preview_response.status_code == 200
    tools = preview_response.json()["responses_payload"]["tools"]
    assert any(tool["type"] == "mcp" and tool["server_label"] == "local-fhir-dev" for tool in tools)


def test_openai_toolbox_rejects_connector_urls_with_credentials() -> None:
    response = client.post(
        "/mcp/connectors",
        json={
            "key": "bad-secret",
            "label": "Bad Secret",
            "category": "fhir",
            "server_url": "https://example-healthcare-mcp.local/sse?api_key=secret",
            "description": "Invalid connector.",
        },
    )
    assert response.status_code == 422
    assert response.json()["detail"] == "remote MCP connector URL must not contain credentials"


def test_openai_toolbox_requires_api_key_for_responses_execute() -> None:
    response = client.post(
        "/responses/runs",
        json={
            "objective": "Execute governed ToolBox plan.",
            "selected_tools": ["clinical_safety_audit"],
            "mode": "execute",
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "OPENAI_API_KEY is required for execute mode; use dry_run to preview ToolBox Responses payloads."
    )
