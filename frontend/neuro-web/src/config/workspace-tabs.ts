import type { WorkspaceTab } from "./clinical-services";

export interface WorkspaceTabDefinition {
  key: WorkspaceTab;
  label: string;
  purpose: string;
}

export const workspaceTabs: WorkspaceTabDefinition[] = [
  { key: "overview", label: "Overview", purpose: "Clinical purpose, status, and operating context." },
  { key: "development", label: "Development", purpose: "Independent service implementation, prompts, and provider settings." },
  { key: "testing", label: "Testing", purpose: "Model validation, replay datasets, safety checks, and regression tracking." },
  { key: "monitoring", label: "Monitoring", purpose: "Runtime health, alerts, latency, clinical drift, and usage telemetry." },
  { key: "agents", label: "Agents", purpose: "Assigned agents, agent teams, handoff paths, and operating permissions." },
  { key: "mcp", label: "MCP", purpose: "Connected MCP servers, tools, and integration contracts." },
  { key: "api", label: "API", purpose: "External and internal interfaces, schemas, and access controls." },
  { key: "workflows", label: "Workflows", purpose: "Temporal, n8n, and streaming automations for service operations." },
  { key: "datasets", label: "Datasets", purpose: "Validation cohorts, modality mappings, and provenance controls." },
  { key: "governance", label: "Governance", purpose: "Compliance, approval steps, audit rules, and deployment policy." },
];
