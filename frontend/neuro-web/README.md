# Neuro Web

The neuro web frontend should present every clinical AI capability as an isolated service workspace with its own page, menu entry, and operational tabs.

## Required UX rules

- Every clinical AI service gets a separate route under `/services/*`
- Every service page exposes tabs for development, testing, and monitoring before feature-specific tabs are added
- Clinical and research modes must be visibly distinct
- Hospital deployment context must be selectable so one platform can support multiple systems and facilities
- Agent, MCP, API, workflow, and governance views must be reachable without leaving the service workspace

## Source of truth

- Navigation structure: `src/config/navigation.ts`
- Service workspace definitions: `src/config/clinical-services.ts`
- Shared tab definitions: `src/config/workspace-tabs.ts`
