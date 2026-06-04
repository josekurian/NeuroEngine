# Clinical Service Workspaces

## Goal

Every AI clinical service must be independently buildable, testable, observable, and governable without coupling its workflow to unrelated services.

## Frontend organization model

Each clinical service receives:

- Its own left-nav menu entry
- Its own route namespace under `/services/<service>`
- Mandatory tabs for `Development`, `Testing`, and `Monitoring`
- Service-scoped views for agents, MCP integrations, APIs, workflows, datasets, and governance

## Required workspace tabs

- `Overview`: service purpose, owners, deployment tier, and environment
- `Development`: prompts, model policies, tool wiring, feature flags, and release status
- `Testing`: golden datasets, offline evaluation, simulation replays, and safety gates
- `Monitoring`: service health, latency, drift, risk signals, alerts, and audit events
- `Agents`: assigned agents, task permissions, and team handoffs
- `MCP`: connected MCP servers, approved tools, and integration health
- `API`: external and internal contracts plus auth expectations
- `Workflows`: orchestration entrypoints and background jobs
- `Datasets`: modality mappings, validation cohorts, and provenance records
- `Governance`: approvals, clinical review state, and operational constraints

## Enterprise expansion requirements

- A hospital system selector must scope tenants, facilities, departments, and policies
- Shared platform services remain central, but operational views are partitioned per hospital or program
- Clinical services must support research-only, clinician-in-the-loop, and production-clinical deployment tiers
