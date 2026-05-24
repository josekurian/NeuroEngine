# Agents and MCP Architecture

## Agent model

NeuroEngine separates long-lived workspace agents from task-oriented execution agents.

- Workspace agents own domain context and longitudinal workstreams
- Execution agents complete bounded tasks such as EEG interpretation, escalation triage, chart summarization, and anomaly detection
- Workflow engines coordinate handoffs, retries, approvals, and external notifications

## Recommended workspace agents

- Neurology Research Agent
- Pediatric Monitoring Agent
- Seizure Analysis Agent
- Sleep Intelligence Agent
- Burnout Risk Agent
- Clinical Documentation Agent
- Care Coordination Agent
- Tele-neurology Agent
- Neuro-Wellness Coach

## MCP role

MCP servers provide the integration surface between agent cognition and enterprise systems.

- `ehr-mcp` handles FHIR and EHR interoperability
- `eeg-mcp` exposes EEG ingestion and derived signal tools
- `wearable-mcp` connects Oura, WHOOP, Apple, and device streams
- `imaging-mcp` manages MRI and CT access workflows
- `ai-gateway-mcp` exposes model routing and tool execution controls
- `compliance-mcp` centralizes audit and policy checks

## Control model

- Agents call only approved MCP tools
- Model access is mediated through the AI abstraction layer
- Sensitive clinical actions require workflow-mediated approvals
- All tool and model actions emit audit events for governance review
