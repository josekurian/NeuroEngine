# MCP Server Catalog

## Current target servers

- `ehr-mcp`: FHIR, EHR, and enterprise healthcare workflow access
- `eeg-mcp`: EEG ingestion, preprocessing, and signal analytics tools
- `wearable-mcp`: Oura, WHOOP, Apple, and remote monitoring telemetry
- `sleep-mcp`: sleep analytics pipelines and staging tools
- `imaging-mcp`: MRI and CT retrieval plus imaging inference tool access
- `voice-mcp`: speech, fatigue, and behavioral signal processing
- `ai-gateway-mcp`: model routing, tool execution, and structured output controls
- `compliance-mcp`: policy checks, audit emission, and approval validations
- `research-mcp`: PubMed, study retrieval, protocols, and evidence synthesis
- `device-mcp`: bedside, home, and IoT neurological device integrations

## Design requirements

- Every server must declare allowed tools, patient-data sensitivity, and audit requirements
- Clinical and research tool scopes must be separable
- Tool calls must carry tenant, facility, user-role, and workflow context
- MCP availability and latency must be observable from the frontend service workspaces
