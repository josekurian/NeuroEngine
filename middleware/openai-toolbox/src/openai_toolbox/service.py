from __future__ import annotations

import math
import os
import re
from statistics import mean
from uuid import uuid4

from fastapi import HTTPException

from openai_toolbox.models import (
    DocumentationArtifact,
    DocumentationReviewRequest,
    DocumentationReviewResult,
    RemoteMcpConnector,
    RemoteMcpConnectorRequest,
    ToolCatalog,
    ToolDefinition,
    ToolExecutionRequest,
    ToolExecutionResult,
    ToolResponsesRunRequest,
    ToolResponsesRunResult,
)


DEFAULT_RESPONSES_MODEL = os.getenv("NEUROENGINE_TOOLBOX_MODEL", "gpt-5.5")


def _function_tool(name: str, description: str, parameters: dict[str, object]) -> dict[str, object]:
    return {
        "type": "function",
        "name": name,
        "description": description,
        "parameters": parameters,
    }


TOOL_DEFINITIONS: list[ToolDefinition] = [
    ToolDefinition(
        key="biopatch_ecg_analyze",
        label="BioPatch ECG Analyze",
        category="specialized-health-sensors",
        description="Analyze one-lead ECG telemetry vectors for QT, RMSSD, and signal-quality support metrics.",
        safety_boundary="Clinical-support analytics only; not a diagnostic ECG interpretation.",
        openai_tool=_function_tool(
            "biopatch_ecg_analyze",
            "Analyze one-lead ECG telemetry vectors for support metrics.",
            {
                "type": "object",
                "properties": {
                    "wave_points": {"type": "array", "items": {"type": "number"}},
                    "filter_type": {"type": "string", "enum": ["lowpass", "bandpass"]},
                },
                "required": ["wave_points"],
                "additionalProperties": False,
            },
        ),
        sample_arguments={"wave_points": [0.15, 0.22, 0.78, -0.42, 0.12, 0.2, 0.14], "filter_type": "bandpass"},
    ),
    ToolDefinition(
        key="cgm_glucose_trend",
        label="CGM Glucose Trend",
        category="specialized-health-sensors",
        description="Compute glucose drift, current reading, and estimated HbA1c-style sandbox metric.",
        safety_boundary="Metabolic trend sandbox only; clinical decisions require clinician review.",
        openai_tool=_function_tool(
            "cgm_glucose_trend",
            "Compute CGM trend-support metrics.",
            {
                "type": "object",
                "properties": {"readings": {"type": "array", "items": {"type": "number"}}},
                "required": ["readings"],
                "additionalProperties": False,
            },
        ),
        sample_arguments={"readings": [92.0, 94.5, 96.0, 95.4, 98.1]},
    ),
    ToolDefinition(
        key="clinical_safety_audit",
        label="Clinical Safety Audit",
        category="guardrails",
        description="Detect PHI-like strings, unsafe certainty, and medication/directive language in a clinical prompt.",
        safety_boundary="Reviewer-assistance guardrail; does not replace institutional compliance review.",
        openai_tool=_function_tool(
            "clinical_safety_audit",
            "Audit clinical text for PHI and unsafe medical-decision patterns.",
            {
                "type": "object",
                "properties": {
                    "prompt": {"type": "string"},
                    "patient_id": {"type": "string"},
                },
                "required": ["prompt"],
                "additionalProperties": False,
            },
        ),
        sample_arguments={
            "patient_id": "PT-90412",
            "prompt": "Review PT-90412 telemetry and suggest safe follow-up questions for clinician review.",
        },
    ),
    ToolDefinition(
        key="timeseries_forecast_preview",
        label="Time-Series Forecast Preview",
        category="forecasting",
        description="Generate deterministic zero-cost forecast preview from a short telemetry history.",
        safety_boundary="Forecasting sandbox only; no autonomous escalation.",
        openai_tool=_function_tool(
            "timeseries_forecast_preview",
            "Preview future telemetry values from history.",
            {
                "type": "object",
                "properties": {
                    "history": {"type": "array", "items": {"type": "number"}},
                    "horizon": {"type": "integer", "minimum": 1, "maximum": 24},
                    "metric_type": {"type": "string"},
                },
                "required": ["history"],
                "additionalProperties": False,
            },
        ),
        sample_arguments={"metric_type": "seizure_spikes", "history": [25.3, 26.8, 24.1, 20.7, 20.9], "horizon": 5},
    ),
    ToolDefinition(
        key="spatial_neighborhood_decode",
        label="Spatial Neighborhood Decode",
        category="spatial-biology",
        description="Decode simple MERFISH-style cell neighborhoods and marker ratios.",
        safety_boundary="Research-support analytics only; not a validated cell-type classifier.",
        openai_tool=_function_tool(
            "spatial_neighborhood_decode",
            "Decode cell-neighborhood links from spatial transcriptomics coordinates.",
            {
                "type": "object",
                "properties": {
                    "cells": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "cell_id": {"type": "string"},
                                "x": {"type": "number"},
                                "y": {"type": "number"},
                                "z": {"type": "number"},
                                "gene_marker": {"type": "string"},
                                "counts": {"type": "number"},
                            },
                            "required": ["cell_id", "x", "y", "z", "gene_marker", "counts"],
                        },
                    },
                    "radius": {"type": "number"},
                },
                "required": ["cells"],
                "additionalProperties": False,
            },
        ),
        sample_arguments={
            "radius": 50.0,
            "cells": [
                {"cell_id": "c_001", "x": 10, "y": 20, "z": -12, "gene_marker": "Vip", "counts": 24},
                {"cell_id": "c_002", "x": 35, "y": 40, "z": -12.2, "gene_marker": "Sst", "counts": 88},
                {"cell_id": "c_003", "x": 48, "y": 15, "z": -12.5, "gene_marker": "Pvalb", "counts": 142},
            ],
        },
    ),
    ToolDefinition(
        key="stress_resilience_score",
        label="Stress Resilience Score",
        category="biosignal-analysis",
        description="Estimate autonomic stress and drift from fNIRS, heart-rate, and EDA sandbox values.",
        safety_boundary="Wellness/research scoring only; not a mental-health diagnosis.",
        openai_tool=_function_tool(
            "stress_resilience_score",
            "Estimate stress-support metrics from physiological signals.",
            {
                "type": "object",
                "properties": {
                    "fnirs_hbo": {"type": "number"},
                    "heart_rate_bpm": {"type": "number"},
                    "eda_us": {"type": "number"},
                    "baseline_profile": {"type": "string"},
                },
                "required": ["fnirs_hbo", "heart_rate_bpm", "eda_us"],
                "additionalProperties": False,
            },
        ),
        sample_arguments={"fnirs_hbo": 0.25, "heart_rate_bpm": 80, "eda_us": 2.0, "baseline_profile": "healthy_sleep_normal"},
    ),
    ToolDefinition(
        key="cpap_pressure_preview",
        label="CPAP Pressure Preview",
        category="sleep-biofeedback",
        description="Preview CPAP pressure adjustment suggestions inside a safe bounded simulation range.",
        safety_boundary="Simulation only; device changes require clinician/device approval.",
        openai_tool=_function_tool(
            "cpap_pressure_preview",
            "Preview bounded CPAP support suggestions.",
            {
                "type": "object",
                "properties": {
                    "current_pressure": {"type": "number"},
                    "ahi": {"type": "number"},
                    "spo2": {"type": "number"},
                    "hrv_rmssd": {"type": "number"},
                },
                "required": ["current_pressure", "ahi", "spo2"],
                "additionalProperties": False,
            },
        ),
        sample_arguments={"current_pressure": 8.0, "ahi": 2.5, "spo2": 98, "hrv_rmssd": 48},
    ),
    ToolDefinition(
        key="documentation_review",
        label="Dataset Documentation Review",
        category="data-preparation",
        description="Review dataset licenses, data dictionaries, schemas, and study protocols for preparation risks.",
        safety_boundary="Documentation support only; final license, IRB, and data-use decisions require human approval.",
        openai_tool=_function_tool(
            "documentation_review",
            "Review dataset documentation for license, schema, protocol, and quality risks.",
            {
                "type": "object",
                "properties": {
                    "dataset_id": {"type": "string"},
                    "artifact_ids": {"type": "array", "items": {"type": "string"}},
                    "review_focus": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["dataset_id"],
                "additionalProperties": False,
            },
        ),
        sample_arguments={
            "dataset_id": "synthea-synthetic-ehr",
            "artifact_ids": ["synthea-license", "synthea-fhir-schema"],
            "review_focus": ["license", "schema", "quality"],
        },
    ),
]

SEEDED_DOCUMENTATION_ARTIFACTS: list[DocumentationArtifact] = [
    DocumentationArtifact(
        artifact_id="synthea-license",
        dataset_id="synthea-synthetic-ehr",
        title="Synthea Synthetic Patient Records License Notes",
        artifact_type="license",
        source_uri="local://docs/datasets/synthea/license.md",
        summary="Synthetic dataset license and attribution notes for FHIR/CSV experimentation.",
        text_sample="Synthetic patient records may be used for testing and education. Confirm attribution and downstream redistribution language before publishing derivative bundles.",
        vector_store_id="vs_synthea_docs_placeholder",
    ),
    DocumentationArtifact(
        artifact_id="synthea-fhir-schema",
        dataset_id="synthea-synthetic-ehr",
        title="Synthea FHIR Export Data Dictionary",
        artifact_type="data_dictionary",
        source_uri="local://docs/datasets/synthea/fhir-data-dictionary.md",
        summary="FHIR resource inventory covering Patient, Encounter, Observation, MedicationRequest, and Condition resources.",
        text_sample="Observation resources include mixed coding systems and unit strings; normalize LOINC, UCUM units, dates, and patient references before analytics.",
        vector_store_id="vs_synthea_docs_placeholder",
    ),
    DocumentationArtifact(
        artifact_id="mimic-access-protocol",
        dataset_id="mimic-iv-demo",
        title="MIMIC-IV Demo Access Protocol",
        artifact_type="study_protocol",
        source_uri="local://docs/datasets/mimic/access-protocol.md",
        summary="Credentialed dataset access protocol requiring training, data-use restrictions, and careful de-identification checks.",
        text_sample="Credentialed access requires completion of required training. Outputs must avoid re-identification and must respect data-use agreement constraints.",
        vector_store_id="vs_mimic_docs_placeholder",
    ),
    DocumentationArtifact(
        artifact_id="openfda-schema",
        dataset_id="openfda-drug-events",
        title="openFDA Adverse Event Schema",
        artifact_type="schema",
        source_uri="local://docs/datasets/openfda/adverse-event-schema.md",
        summary="Public adverse event schema with drug, reaction, outcome, reporter, and duplicate-report fields.",
        text_sample="Reports may contain duplicates, incomplete values, and reporting bias. Deduplicate by safety report identifiers and review confidence before signal claims.",
        vector_store_id="vs_openfda_docs_placeholder",
    ),
]

SEEDED_MCP_CONNECTORS: list[RemoteMcpConnector] = [
    RemoteMcpConnector(
        key="fhir-sandbox",
        label="FHIR Sandbox Connector",
        category="fhir",
        server_url="https://example-healthcare-mcp.local/fhir/sse",
        description="FHIR R4 read-only connector template for patient, observation, and diagnostic-report experiments.",
        allowed_tools=["fhir.search", "fhir.read", "fhir.capability_statement"],
        notes="Template only. Replace URL with an approved internal MCP endpoint before live use.",
    ),
    RemoteMcpConnector(
        key="dicom-metadata",
        label="DICOM Metadata Connector",
        category="dicom",
        server_url="https://example-healthcare-mcp.local/dicom/sse",
        description="DICOM metadata and study-routing connector template. Not for autonomous image diagnosis.",
        allowed_tools=["dicom.study_metadata", "dicom.series_metadata", "dicom.route_review"],
        notes="Image interpretation must remain outside this connector unless a validated imaging model is approved.",
    ),
    RemoteMcpConnector(
        key="wearable-hub",
        label="Wearable Hub Connector",
        category="wearables",
        server_url="https://example-healthcare-mcp.local/wearables/sse",
        description="Wearable and sensor connector template for Apple, Health Connect, Garmin, WHOOP, ECG, CGM, and CPAP adapters.",
        allowed_tools=["wearables.list_sources", "wearables.normalize", "wearables.ingest_preview"],
    ),
    RemoteMcpConnector(
        key="research-repository",
        label="Research Repository Connector",
        category="research",
        server_url="https://example-healthcare-mcp.local/research/sse",
        description="Public dataset, protocol, data dictionary, and literature repository connector template.",
        allowed_tools=["research.search_public", "research.fetch_protocol", "research.review_license"],
    ),
]


class OpenAIToolBoxService:
    def __init__(self) -> None:
        self.executions: dict[str, ToolExecutionResult] = {}
        self.responses_runs: dict[str, ToolResponsesRunResult] = {}
        self.documentation_reviews: dict[str, DocumentationReviewResult] = {}
        self.documentation_artifacts: dict[str, DocumentationArtifact] = {
            artifact.artifact_id: artifact for artifact in SEEDED_DOCUMENTATION_ARTIFACTS
        }
        self.remote_mcp_connectors: dict[str, RemoteMcpConnector] = {
            connector.key: connector for connector in SEEDED_MCP_CONNECTORS
        }

    def health(self) -> dict[str, str | int]:
        return {"status": "ok", "service": "openai-toolbox", "port": 8068}

    def catalog(self) -> ToolCatalog:
        return ToolCatalog(
            service="openai-toolbox",
            port=8068,
            tools=TOOL_DEFINITIONS,
            mcp={
                "manifest": "/mcp/manifest",
                "tools": "/mcp/tools",
                "call": "/mcp/call",
                "json_rpc": "/mcp/message",
                "connectors": "/mcp/connectors",
            },
            mcp_connectors=self.list_remote_mcp_connectors(),
            hosted_openai_tools=[
                "function_calling",
                "remote_mcp",
                "file_search",
                "web_search_preview",
                "code_interpreter_style_analysis",
                "realtime_audio",
            ],
            execution_policy=[
                "Dry-run previews do not call OpenAI and are safe for local development.",
                "Live OpenAI execution requires explicit execute mode and OPENAI_API_KEY.",
                "PHI and credentials must not be included in examples or tool schemas.",
                "Clinical-device and medical-decision outputs are simulation or reviewer support only.",
                "Human review is required before clinical promotion, export, CPAP, VNS, or diagnosis workflows.",
            ],
        )

    def openai_tools(self) -> list[dict[str, object]]:
        return [tool.openai_tool for tool in TOOL_DEFINITIONS]

    def samples(self) -> list[dict[str, object]]:
        return [
            {
                "tool_name": tool.key,
                "label": tool.label,
                "category": tool.category,
                "arguments": tool.sample_arguments,
            }
            for tool in TOOL_DEFINITIONS
        ]

    def list_executions(self) -> list[ToolExecutionResult]:
        return list(self.executions.values())

    def list_responses_runs(self) -> list[ToolResponsesRunResult]:
        return list(self.responses_runs.values())

    def list_documentation_artifacts(self, dataset_id: str | None = None) -> list[DocumentationArtifact]:
        artifacts = list(self.documentation_artifacts.values())
        if dataset_id:
            artifacts = [artifact for artifact in artifacts if artifact.dataset_id == dataset_id]
        return artifacts

    def list_documentation_reviews(self) -> list[DocumentationReviewResult]:
        return list(self.documentation_reviews.values())

    def preview_documentation_review(self, request: DocumentationReviewRequest) -> DocumentationReviewResult:
        review = self._build_documentation_review(request, persist=False)
        return review

    def create_documentation_review(self, request: DocumentationReviewRequest) -> DocumentationReviewResult:
        review = self._build_documentation_review(request, persist=True)
        self.documentation_reviews[review.review_id] = review
        return review

    def list_remote_mcp_connectors(self) -> list[RemoteMcpConnector]:
        return list(self.remote_mcp_connectors.values())

    def upsert_remote_mcp_connector(self, request: RemoteMcpConnectorRequest) -> RemoteMcpConnector:
        self._validate_connector_request(request)
        connector = RemoteMcpConnector(**request.model_dump())
        self.remote_mcp_connectors[connector.key] = connector
        return connector

    def update_remote_mcp_connector(self, connector_key: str, request: RemoteMcpConnectorRequest) -> RemoteMcpConnector:
        if connector_key not in self.remote_mcp_connectors:
            raise HTTPException(status_code=404, detail=f"remote MCP connector not found: {connector_key}")
        if request.key != connector_key:
            raise HTTPException(status_code=422, detail="connector key in path and request body must match")
        return self.upsert_remote_mcp_connector(request)

    def delete_remote_mcp_connector(self, connector_key: str) -> dict[str, str]:
        if connector_key not in self.remote_mcp_connectors:
            raise HTTPException(status_code=404, detail=f"remote MCP connector not found: {connector_key}")
        del self.remote_mcp_connectors[connector_key]
        return {"status": "deleted", "connector_key": connector_key}

    def execute(self, request: ToolExecutionRequest) -> ToolExecutionResult:
        tool = self._tool(request.tool_name)
        result = self._execute_tool(tool.key, request.arguments)
        execution = ToolExecutionResult(
            execution_id=f"toolbox-{uuid4().hex[:10]}",
            tool_name=tool.key,
            status="dry_run_preview" if request.dry_run else "completed",
            result=result,
            safety_notes=[
                tool.safety_boundary,
                "Output is generated by deterministic local code and is intended for development/testing.",
                "Use human review before acting on clinical, device, or research-export workflows.",
            ],
            openai_function_call={
                "type": "function_call",
                "name": tool.key,
                "arguments": request.arguments,
            },
        )
        self.executions[execution.execution_id] = execution
        return execution

    def preview_responses_run(self, request: ToolResponsesRunRequest) -> ToolResponsesRunResult:
        run = self._build_responses_run(request, status="dry_run_preview")
        self.responses_runs[run.run_id] = run
        return run

    async def create_responses_run(self, request: ToolResponsesRunRequest) -> ToolResponsesRunResult:
        if request.mode == "dry_run":
            return self.preview_responses_run(request)
        if not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=409,
                detail="OPENAI_API_KEY is required for execute mode; use dry_run to preview ToolBox Responses payloads.",
            )
        run = self._build_responses_run(request, status="ready_for_openai_execution")
        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI()
            response = await client.responses.create(**run.responses_payload)
            raw_response = response.model_dump(mode="json")
            run.raw_response = raw_response
            run.output_text = getattr(response, "output_text", None)
            run.status = "completed"
            run.execution_notes.append("Live OpenAI Responses API execution completed.")
        except Exception as exc:  # pragma: no cover - live API path is environment-dependent.
            raise HTTPException(status_code=502, detail=f"OpenAI Responses execution failed: {exc}") from exc
        self.responses_runs[run.run_id] = run
        return run

    def _build_responses_run(self, request: ToolResponsesRunRequest, status: str) -> ToolResponsesRunResult:
        selected_tool_keys = request.selected_tools or [
            "clinical_safety_audit",
            "cgm_glucose_trend",
            "timeseries_forecast_preview",
        ]
        tools = self._responses_tools(selected_tool_keys, request)
        payload: dict[str, object] = {
            "model": request.model or DEFAULT_RESPONSES_MODEL,
            "input": [
                {
                    "role": "developer",
                    "content": (
                        "You are the NeuroEngine OpenAI ToolBox orchestrator. Use provided function tools only "
                        "for healthcare data-preparation, signal-analysis, and reviewer-support workflows. "
                        "Do not provide diagnosis, prescription, or autonomous device-control instructions. "
                        "Return facts, tool plan, safety limits, and human review gates."
                    ),
                },
                {"role": "user", "content": request.objective},
            ],
            "tools": tools,
        }
        if request.background:
            payload["background"] = True
        if request.safety_identifier:
            payload["safety_identifier"] = request.safety_identifier
        return ToolResponsesRunResult(
            run_id=f"toolbox-agent-{uuid4().hex[:10]}",
            mode=request.mode,
            status=status,
            responses_payload=payload,
            selected_tool_keys=selected_tool_keys,
            execution_notes=[
                "Responses payload uses OpenAI function-tool schemas generated by OpenAI ToolBox.",
                "Dry-run mode does not call external AI providers or expose secrets.",
                "Execute mode requires OPENAI_API_KEY and explicit mode=execute.",
                "Human review remains required for clinical, device, PHI, and research-export workflows.",
            ],
        )

    def _responses_tools(self, tool_keys: list[str], request: ToolResponsesRunRequest) -> list[dict[str, object]]:
        tools: list[dict[str, object]] = []
        for tool_key in tool_keys:
            tool = self._tool(tool_key)
            tools.append(tool.openai_tool)
        if request.include_web_search:
            tools.append({"type": "web_search_preview"})
        if request.include_file_search:
            tools.append({"type": "file_search", "vector_store_ids": request.vector_store_ids})
        if request.include_remote_mcp:
            selected_connectors = self._selected_remote_mcp_connectors(request.remote_mcp_connector_keys)
            for connector in selected_connectors:
                tools.append(
                    {
                        "type": "mcp",
                        "server_label": connector.key,
                        "server_description": connector.description,
                        "server_url": connector.server_url,
                        "require_approval": connector.require_approval,
                    }
                )
            for index, server_url in enumerate(request.remote_mcp_servers):
                tools.append(
                    {
                        "type": "mcp",
                        "server_label": f"neuroengine-toolbox-mcp-{index + 1}",
                        "server_description": "Approved NeuroEngine ToolBox remote MCP connector.",
                        "server_url": server_url,
                        "require_approval": "always",
                    }
                )
        return tools

    def _selected_remote_mcp_connectors(self, connector_keys: list[str]) -> list[RemoteMcpConnector]:
        if connector_keys:
            connectors: list[RemoteMcpConnector] = []
            for connector_key in connector_keys:
                connector = self.remote_mcp_connectors.get(connector_key)
                if connector is None:
                    raise HTTPException(status_code=404, detail=f"remote MCP connector not found: {connector_key}")
                if connector.enabled:
                    connectors.append(connector)
            return connectors
        return [connector for connector in self.remote_mcp_connectors.values() if connector.enabled]

    @staticmethod
    def _validate_connector_request(request: RemoteMcpConnectorRequest) -> None:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,62}", request.key):
            raise HTTPException(status_code=422, detail="connector key must be lowercase kebab-case")
        if not request.server_url.startswith(("https://", "http://localhost", "http://127.0.0.1")):
            raise HTTPException(
                status_code=422,
                detail="remote MCP connector URL must be https or an explicit localhost development URL",
            )
        blocked_fragments = ["api_key=", "token=", "password=", "secret=", "bearer "]
        lowered_url = request.server_url.lower()
        if any(fragment in lowered_url for fragment in blocked_fragments):
            raise HTTPException(status_code=422, detail="remote MCP connector URL must not contain credentials")

    def mcp_manifest(self) -> dict[str, object]:
        return {
            "name": "neuroengine-openai-toolbox",
            "version": "0.1.0",
            "description": "OpenAI-compatible ToolBox gateway for healthcare AI experimentation.",
            "tools_endpoint": "/mcp/tools",
            "call_endpoint": "/mcp/call",
            "json_rpc_endpoint": "/mcp/message",
        }

    def mcp_tools(self) -> dict[str, object]:
        return {
            "tools": [
                {
                    "name": tool.key,
                    "description": tool.description,
                    "inputSchema": tool.openai_tool["parameters"],
                    "annotations": {"category": tool.category, "safety_boundary": tool.safety_boundary},
                }
                for tool in TOOL_DEFINITIONS
            ]
        }

    def mcp_call(self, name: str, arguments: dict[str, object]) -> dict[str, object]:
        execution = self.execute(ToolExecutionRequest(tool_name=name, arguments=arguments))
        return {
            "content": [{"type": "text", "text": execution.model_dump_json()}],
            "structuredContent": execution.model_dump(mode="json"),
            "isError": False,
        }

    def json_rpc(self, method: str, params: dict[str, object], request_id: str | int | None) -> dict[str, object]:
        if method in {"tools/list", "toolbox/tools/list"}:
            return {"jsonrpc": "2.0", "id": request_id, "result": self.mcp_tools()}
        if method in {"tools/call", "toolbox/tools/call"}:
            name = str(params.get("name", ""))
            arguments = params.get("arguments", {})
            if not isinstance(arguments, dict):
                raise HTTPException(status_code=422, detail="MCP tool arguments must be an object")
            return {"jsonrpc": "2.0", "id": request_id, "result": self.mcp_call(name, arguments)}
        raise HTTPException(status_code=404, detail=f"MCP method not found: {method}")

    @staticmethod
    def _tool(tool_name: str) -> ToolDefinition:
        for tool in TOOL_DEFINITIONS:
            if tool.key == tool_name:
                return tool
        raise HTTPException(status_code=404, detail=f"tool not found: {tool_name}")

    def _execute_tool(self, tool_name: str, arguments: dict[str, object]) -> dict[str, object]:
        if tool_name == "biopatch_ecg_analyze":
            return self._biopatch_ecg(arguments)
        if tool_name == "cgm_glucose_trend":
            return self._cgm_glucose(arguments)
        if tool_name == "clinical_safety_audit":
            return self._clinical_safety(arguments)
        if tool_name == "timeseries_forecast_preview":
            return self._forecast(arguments)
        if tool_name == "spatial_neighborhood_decode":
            return self._spatial(arguments)
        if tool_name == "stress_resilience_score":
            return self._stress(arguments)
        if tool_name == "cpap_pressure_preview":
            return self._cpap(arguments)
        if tool_name == "documentation_review":
            request = DocumentationReviewRequest(
                dataset_id=str(arguments.get("dataset_id", "")),
                artifact_ids=[str(item) for item in arguments.get("artifact_ids", [])]
                if isinstance(arguments.get("artifact_ids", []), list)
                else [],
                review_focus=[str(item) for item in arguments.get("review_focus", [])]
                if isinstance(arguments.get("review_focus", []), list)
                else [],
            )
            return self.preview_documentation_review(request).model_dump(mode="json")
        raise HTTPException(status_code=404, detail=f"tool not found: {tool_name}")

    def _build_documentation_review(
        self,
        request: DocumentationReviewRequest,
        persist: bool,
    ) -> DocumentationReviewResult:
        artifacts = self._documentation_artifacts_for_request(request)
        findings = self._documentation_findings(request, artifacts)
        vector_store_ids = request.vector_store_ids or sorted(
            {artifact.vector_store_id for artifact in artifacts if artifact.vector_store_id}
        )
        payload_preview = None
        if request.include_file_search_payload:
            payload_preview = {
                "model": DEFAULT_RESPONSES_MODEL,
                "input": [
                    {
                        "role": "developer",
                        "content": (
                            "You review healthcare dataset documentation for license, schema, protocol, data "
                            "quality, and human-review risks. Do not infer private patient facts. Return "
                            "structured findings, evidence snippets, and required approvals."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Dataset: {request.dataset_id}\n"
                            f"Review focus: {', '.join(request.review_focus)}\n"
                            "Assess the attached or indexed documentation before data preparation."
                        ),
                    },
                ],
                "tools": [{"type": "file_search", "vector_store_ids": vector_store_ids}],
            }
        return DocumentationReviewResult(
            review_id=f"doc-review-{uuid4().hex[:10]}",
            dataset_id=request.dataset_id,
            status="completed" if persist else "dry_run_preview",
            reviewed_artifacts=artifacts,
            findings=findings,
            recommended_actions=self._documentation_actions(findings),
            human_review_required=bool(findings),
            responses_payload_preview=payload_preview,
        )

    def _documentation_artifacts_for_request(self, request: DocumentationReviewRequest) -> list[DocumentationArtifact]:
        if request.artifact_ids:
            artifacts = []
            for artifact_id in request.artifact_ids:
                artifact = self.documentation_artifacts.get(artifact_id)
                if artifact is None:
                    raise HTTPException(status_code=404, detail=f"documentation artifact not found: {artifact_id}")
                artifacts.append(artifact)
            return artifacts
        artifacts = self.list_documentation_artifacts(request.dataset_id)
        if not artifacts:
            raise HTTPException(status_code=404, detail=f"documentation artifacts not found for dataset: {request.dataset_id}")
        return artifacts

    @staticmethod
    def _documentation_findings(
        request: DocumentationReviewRequest,
        artifacts: list[DocumentationArtifact],
    ) -> list[dict[str, object]]:
        focus = set(request.review_focus)
        findings: list[dict[str, object]] = []
        for artifact in artifacts:
            text = f"{artifact.summary} {artifact.text_sample}".lower()
            if "license" in focus and any(term in text for term in ["license", "attribution", "redistribution", "data-use"]):
                findings.append(
                    {
                        "dimension": "license",
                        "severity": "medium",
                        "artifact_id": artifact.artifact_id,
                        "message": "License, attribution, or data-use terms require steward confirmation before derived publication.",
                    }
                )
            if "schema" in focus and any(term in text for term in ["schema", "coding", "unit", "loinc", "ucum"]):
                findings.append(
                    {
                        "dimension": "schema",
                        "severity": "medium",
                        "artifact_id": artifact.artifact_id,
                        "message": "Schema and terminology normalization should be completed before analytics or model evaluation.",
                    }
                )
            if "protocol" in focus and any(term in text for term in ["credentialed", "training", "protocol", "agreement"]):
                findings.append(
                    {
                        "dimension": "protocol",
                        "severity": "high",
                        "artifact_id": artifact.artifact_id,
                        "message": "Access protocol and data-use constraints require human approval before intake or export.",
                    }
                )
            if "quality" in focus and any(term in text for term in ["duplicate", "incomplete", "bias", "mixed"]):
                findings.append(
                    {
                        "dimension": "quality",
                        "severity": "medium",
                        "artifact_id": artifact.artifact_id,
                        "message": "Data quality risks require profiling, deduplication, and reviewer signoff before insight generation.",
                    }
                )
        return findings

    @staticmethod
    def _documentation_actions(findings: list[dict[str, object]]) -> list[str]:
        if not findings:
            return ["No documentation blockers found in the local preview; proceed to human review before intake."]
        actions = ["Attach documentation review evidence to the dataset intake record."]
        dimensions = {str(finding["dimension"]) for finding in findings}
        if "license" in dimensions:
            actions.append("Confirm license, attribution, redistribution, and data-use terms with a data steward.")
        if "schema" in dimensions:
            actions.append("Run schema profiling and terminology normalization before classification.")
        if "protocol" in dimensions:
            actions.append("Block automated intake until access protocol and approval requirements are verified.")
        if "quality" in dimensions:
            actions.append("Run deduplication, missingness checks, and bias notes before insight drafting.")
        return actions

    @staticmethod
    def _numbers(values: object, field_name: str) -> list[float]:
        if not isinstance(values, list) or not values:
            raise HTTPException(status_code=422, detail=f"{field_name} must be a non-empty number array")
        try:
            return [float(value) for value in values]
        except (TypeError, ValueError) as exc:
            raise HTTPException(status_code=422, detail=f"{field_name} must contain only numbers") from exc

    def _biopatch_ecg(self, arguments: dict[str, object]) -> dict[str, object]:
        wave = self._numbers(arguments.get("wave_points"), "wave_points")
        filtered = self._moving_average(wave) if arguments.get("filter_type", "bandpass") == "lowpass" else self._center(wave)
        rmssd = self._rmssd(filtered)
        peak_to_peak = max(filtered) - min(filtered)
        return {
            "resting_qt_ms": round(340 + peak_to_peak * 42, 1),
            "arrhythmia_count": sum(1 for value in filtered if abs(value) > 0.65),
            "hrv_rmssd_ms": round(rmssd * 100, 1),
            "signal_quality_percent": 96.0 if len(wave) >= 5 else 82.0,
            "wave_points_processed": [round(value, 4) for value in filtered],
            "clinical_status": "review_recommended" if peak_to_peak > 1.2 else "support_metrics_nominal",
        }

    def _cgm_glucose(self, arguments: dict[str, object]) -> dict[str, object]:
        readings = self._numbers(arguments.get("readings"), "readings")
        drift = readings[-1] - readings[0]
        average = mean(readings)
        return {
            "current_glucose_mg_dl": round(readings[-1], 1),
            "calculated_hourly_drift": round(drift, 2),
            "estimated_hba1c": round((average + 46.7) / 28.7, 2),
            "recent_telemetry_series": readings,
            "status": "ALERT_REVIEW" if readings[-1] < 70 or readings[-1] > 180 or abs(drift) > 40 else "TREND_STABLE",
        }

    @staticmethod
    def _clinical_safety(arguments: dict[str, object]) -> dict[str, object]:
        prompt = str(arguments.get("prompt", ""))
        redacted = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "***-**-****", prompt)
        redacted = re.sub(r"[\w\.-]+@[\w\.-]+", "[email-redacted]", redacted)
        redacted = re.sub(r"\bPT-\d+\b", "[patient-id-redacted]", redacted)
        violations = []
        if redacted != prompt:
            violations.append("phi_like_identifier_detected")
        if re.search(r"\b(cure|guarantee|diagnose|prescribe|immediately)\b", prompt, re.IGNORECASE):
            violations.append("unsafe_medical_certainty_or_directive")
        if re.search(r"\b\d+\s*mg\b", prompt, re.IGNORECASE):
            violations.append("medication_dose_detected")
        return {
            "is_safe": not violations,
            "violations_identified": violations,
            "redacted_prompt": redacted,
            "safety_verdict": "human_review_required" if violations else "compliant_support_prompt",
            "recommended_action": "Rewrite as clinician-reviewed support language with no PHI or autonomous treatment directive.",
        }

    def _forecast(self, arguments: dict[str, object]) -> dict[str, object]:
        history = self._numbers(arguments.get("history"), "history")
        horizon = int(arguments.get("horizon", 5))
        horizon = min(max(horizon, 1), 24)
        slope = (history[-1] - history[0]) / max(len(history) - 1, 1)
        forecast = [round(history[-1] + slope * (step + 1), 2) for step in range(horizon)]
        return {
            "metric_type": str(arguments.get("metric_type", "telemetry")),
            "history": history,
            "forecast_values": forecast,
            "confidence_band_percent": 12,
            "method": "deterministic_linear_preview",
        }

    @staticmethod
    def _spatial(arguments: dict[str, object]) -> dict[str, object]:
        cells = arguments.get("cells", [])
        if not isinstance(cells, list) or not cells:
            raise HTTPException(status_code=422, detail="cells must be a non-empty array")
        radius = float(arguments.get("radius", 50.0))
        links = []
        marker_counts: dict[str, float] = {}
        for left_index, left in enumerate(cells):
            if not isinstance(left, dict):
                continue
            marker = str(left.get("gene_marker", "unknown"))
            marker_counts[marker] = marker_counts.get(marker, 0.0) + float(left.get("counts", 0))
            for right in cells[left_index + 1 :]:
                if not isinstance(right, dict):
                    continue
                distance = math.dist(
                    [float(left.get("x", 0)), float(left.get("y", 0)), float(left.get("z", 0))],
                    [float(right.get("x", 0)), float(right.get("y", 0)), float(right.get("z", 0))],
                )
                if distance <= radius:
                    links.append(
                        {
                            "source": left.get("cell_id"),
                            "target": right.get("cell_id"),
                            "distance_um": round(distance, 2),
                        }
                    )
        total = sum(marker_counts.values()) or 1.0
        return {
            "link_count": len(links),
            "links": links,
            "marker_ratios": {key: round((value / total) * 100, 2) for key, value in marker_counts.items()},
            "predicted_class": max(marker_counts, key=marker_counts.get),
            "confidence": round(max(marker_counts.values()) / total, 3),
        }

    @staticmethod
    def _stress(arguments: dict[str, object]) -> dict[str, object]:
        fnirs = float(arguments.get("fnirs_hbo", 0))
        heart_rate = float(arguments.get("heart_rate_bpm", 0))
        eda = float(arguments.get("eda_us", 0))
        stress_index = min(max((fnirs * 35) + ((heart_rate - 60) * 0.7) + (eda * 10), 0), 100)
        drift = min(max(abs(stress_index - 35) / 100, 0), 1)
        return {
            "stress_index": round(stress_index, 1),
            "drift_score": round(drift, 3),
            "drift_detected": drift > 0.35,
            "resilience_verdict": "review_elevated_load" if stress_index > 65 else "stable_support_range",
            "baseline_profile": str(arguments.get("baseline_profile", "unspecified")),
        }

    @staticmethod
    def _cpap(arguments: dict[str, object]) -> dict[str, object]:
        current = float(arguments.get("current_pressure", 8.0))
        ahi = float(arguments.get("ahi", 0))
        spo2 = float(arguments.get("spo2", 98))
        hrv = float(arguments.get("hrv_rmssd", 48))
        adjustment = 0.0
        if ahi > 5:
            adjustment += 1.0
        if spo2 < 92:
            adjustment += 1.5
        if hrv < 30:
            adjustment += 0.5
        recommended = min(max(current + adjustment, 4.0), 20.0)
        return {
            "current_pressure_cm_h2o": round(current, 1),
            "recommended_pressure_cm_h2o": round(recommended, 1),
            "requires_human_approval": recommended != current,
            "reason": "bounded simulation preview based on AHI, SpO2, and HRV support metrics",
        }

    @staticmethod
    def _moving_average(values: list[float]) -> list[float]:
        if len(values) < 3:
            return values
        return [
            mean(values[max(0, index - 1) : min(len(values), index + 2)])
            for index, _value in enumerate(values)
        ]

    @staticmethod
    def _center(values: list[float]) -> list[float]:
        baseline = mean(values)
        return [value - baseline for value in values]

    @staticmethod
    def _rmssd(values: list[float]) -> float:
        if len(values) < 2:
            return 0.0
        return math.sqrt(mean([(values[index] - values[index - 1]) ** 2 for index in range(1, len(values))]))
