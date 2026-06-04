# Agent Topology

## Layers

- `AI Agencies`: organizational containers aligned to major business or clinical domains
- `AI Agent Teams`: collaborating agent groups for a service line or workflow
- `Workspace Agents`: persistent domain entities with memory and operating context
- `Task Agents`: bounded execution agents for specific analyses or automations

## Recommended AI agencies

- Clinical Operations Agency
- Neurology Intelligence Agency
- Pediatric Intelligence Agency
- Remote Monitoring Agency
- Research and Evidence Agency
- Platform Governance Agency

## Example agent teams

### Seizure Intelligence Team

- Seizure Analysis Agent
- Tele-neurology Agent
- Clinical Documentation Agent
- Care Coordination Agent

### Pediatric Biomarker Team

- Pediatric Monitoring Agent
- Sleep Intelligence Agent
- Clinical Documentation Agent
- Care Coordination Agent

### Hospital Integration Team

- EHR Integration Agent
- Compliance Validation Agent
- Workflow Release Agent
- Observability Triage Agent

## OpenAI and Codex optimization boundaries

- OpenAI models should be routed through the AI abstraction layer, never called directly from random service code
- Codex should be used as a development and tuning copilot for prompts, workflows, evaluations, and integration code paths
- Prompt variants, structured output schemas, and tool policies should be versioned per service workspace
- Tuning should focus on clinical task fit, latency, cost envelopes, and traceable evaluation evidence
- Any clinically consequential setting changes require replay validation and audit capture before production release
