# OpenAI ToolBox Gateway

## Purpose

The OpenAI ToolBox Gateway converts Google-style NeuroEngine ToolBox capabilities into OpenAI-compatible function tools, deterministic local execution previews, and MCP-ready healthcare connector endpoints.

## Initial Capability Set

- BioPatch ECG Analyze: one-lead ECG support metrics for QT, RMSSD, arrhythmia-count sandboxing, and signal quality.
- CGM Glucose Trend: glucose drift, current reading, and estimated HbA1c-style sandbox metrics.
- Clinical Safety Audit: PHI-like identifier redaction and unsafe clinical directive detection.
- Time-Series Forecast Preview: deterministic forecasting preview for short telemetry histories.
- Spatial Neighborhood Decode: MERFISH-style neighborhood links and marker-ratio summaries.
- Stress Resilience Score: fNIRS, heart-rate, and EDA support scoring.
- CPAP Pressure Preview: bounded simulation of pressure-support suggestions.
- Dataset Documentation Review: license, data dictionary, schema, protocol, and quality-risk review with file-search payload previews.

## Gateway Interfaces

- Service health: `GET /health`
- Tool catalog: `GET /tools/catalog`
- OpenAI function schemas: `GET /tools/openai`
- Sample requests: `GET /tools/samples`
- Local execution: `POST /tools/execute`
- Responses run history: `GET /responses/runs`
- Responses dry-run preview: `POST /responses/preview`
- Responses guarded execution: `POST /responses/runs`
- Documentation artifacts: `GET /documentation/artifacts`
- Documentation review history: `GET /documentation/reviews`
- Documentation review preview: `POST /documentation/reviews/preview`
- Documentation review creation: `POST /documentation/reviews`
- MCP manifest: `GET /mcp/manifest`
- MCP tools: `GET /mcp/tools`
- MCP connector registry: `GET /mcp/connectors`, `POST /mcp/connectors`, `PUT /mcp/connectors/{connector_key}`, `DELETE /mcp/connectors/{connector_key}`
- MCP call wrapper: `POST /mcp/call`
- MCP JSON-RPC wrapper: `POST /mcp/message`

The API gateway exposes the same capability through `/api/openai-toolbox/*` routes for frontend use.

## Safety Boundaries

- Responses dry-run previews do not call OpenAI and are safe for local development.
- Live OpenAI execution requires explicit `mode=execute` and `OPENAI_API_KEY`.
- Function outputs are deterministic local previews intended for development and testing.
- PHI, passwords, bearer tokens, and connector secrets must not appear in sample requests or documentation.
- Human review is required before acting on clinical, medical-device, de-identification, research-export, or diagnostic workflows.
- PACS/DICOM and specialty medical images must be treated as metadata, workflow, and report-support surfaces unless a validated medical imaging model is integrated separately.

## Expansion Plan

1. Add remote MCP server registration for FHIR, DICOM, wearable, research, compliance, Snowflake, Databricks, and cloud storage connectors.
2. Expand file-search backed documentation review from seeded artifacts into uploaded data dictionaries, protocols, public dataset licenses, and clinical study packages.
3. Add Realtime API support for speech and clinician copilot workflows.
4. Add governed Code Interpreter-style analysis jobs for uploaded CSV, FHIR, EDF, and sensor files.
5. Add observability records for function calls, MCP calls, safety decisions, reviewer approvals, and dataset lineage.

## Responses API Run Layer

The ToolBox now includes a Responses run layer that builds OpenAI-compatible request payloads from selected ToolBox functions.

- `mode=dry_run` stores and returns the payload without external network calls.
- `mode=execute` is blocked unless `OPENAI_API_KEY` is available.
- The generated payload includes developer safety instructions, user objective, selected function tools, optional hosted web search, optional file search, optional remote MCP descriptors, background mode, and an optional safety identifier.
- Live execution stores output text and raw response metadata when enabled.

## Remote MCP Connector Registry

The ToolBox now includes a governed remote MCP connector registry. The initial registry is seeded with connector templates for:

- FHIR Sandbox Connector: read-only FHIR R4 experimentation.
- DICOM Metadata Connector: study and series metadata support, not autonomous image diagnosis.
- Wearable Hub Connector: Apple, Health Connect, Garmin, WHOOP, ECG, CGM, and CPAP adapter routing.
- Research Repository Connector: public dataset, protocol, data dictionary, and literature review routing.

Connector rules:

- Connector keys must use lowercase kebab-case.
- URLs must be `https://` or explicit localhost development URLs.
- URLs must not contain credentials, tokens, API keys, passwords, bearer values, or secrets.
- `require_approval` defaults to `always`.
- Responses previews can include selected registered connectors as OpenAI remote MCP tool descriptors.

## File-Search Documentation Review

The ToolBox now includes a deterministic dataset documentation review surface for healthcare data-preparation workflows. It is designed to prepare future OpenAI file-search integration without requiring external calls during local development.

- Seeded artifacts cover Synthea synthetic EHR notes, Synthea FHIR data dictionary notes, MIMIC-IV Demo access protocol notes, and openFDA adverse event schema notes.
- `GET /documentation/artifacts` lists available documentation artifacts and can filter by `dataset_id`.
- `POST /documentation/reviews/preview` returns a dry-run review with findings, recommended actions, human-review status, and a Responses API payload preview that includes `file_search` vector store IDs.
- `POST /documentation/reviews` persists the deterministic review for audit and future data-intake linkage.
- The `documentation_review` function tool is also exposed through `/tools/execute`, `/mcp/tools`, and `/mcp/call`.
- Current vector store IDs are placeholders for local testing. Production deployments should map approved uploaded files or hosted vector stores during dataset intake.
- Human approval remains required for license, IRB, data-use, re-identification, schema normalization, and research-export decisions.
