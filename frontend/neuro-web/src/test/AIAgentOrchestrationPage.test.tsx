import { act, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { AIAgentOrchestrationPage } from "../pages/AIAgentOrchestrationPage";

const fetchMock = vi.fn();

describe("AIAgentOrchestrationPage", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    fetchMock.mockImplementation((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.includes("/api/ai-agents/catalog")) {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              agents: [
                {
                  key: "data-preparation-orchestrator",
                  label: "Data Preparation Orchestrator",
                  description: "Coordinates governed preparation.",
                  default_model: "gpt-5.5",
                  instructions: "Use NeuroEngine tools.",
                  supported_tools: ["list_datasets", "create_profiling_report"],
                  recommended_workflows: ["Public dataset readiness review"],
                },
              ],
              tools: [
                {
                  key: "create_profiling_report",
                  label: "Create profiling report",
                  tool_type: "function",
                  description: "Generate profile.",
                  target: "POST /api/data-preparation/profiling/reports",
                  enabled_by_default: true,
                  request_schema: {},
                },
              ],
              tuning_capabilities: [
                {
                  key: "prompt-optimization",
                  label: "Prompt Optimization",
                  category: "prompt",
                  short_description: "Improve instructions and output schemas.",
                  recommended_neuroengine_use: "First tuning layer for every agent.",
                  implementation_status: "preview_ready",
                  required_inputs: ["prompt version"],
                  safety_gates: ["prompt provenance"],
                  supported_agents: ["data-preparation-orchestrator"],
                },
                {
                  key: "eval-driven-tuning",
                  label: "Eval-Driven Tuning",
                  category: "evaluation",
                  short_description: "Use regression suites before promotion.",
                  recommended_neuroengine_use: "Required promotion gate.",
                  implementation_status: "preview_ready",
                  required_inputs: ["golden dataset"],
                  safety_gates: ["eval data isolation"],
                  supported_agents: ["data-preparation-orchestrator"],
                },
              ],
              hosted_tool_options: ["web_search_preview", "file_search", "remote_mcp"],
              cloud_expansion_targets: ["Azure Health Data Services FHIR/DICOM/MedTech"],
            }),
          ),
        );
      }
      if (url.includes("/api/ai-agents/runs/preview") && init?.method === "POST") {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              run_id: "agent-123",
              agent_key: "data-preparation-orchestrator",
              mode: "dry_run",
              status: "dry_run_preview",
              created_at: "2026-05-30T00:00:00Z",
              responses_payload: {
                model: "gpt-5.5",
                input: [{ role: "user", content: "Objective" }],
                tools: [{ type: "function", name: "create_profiling_report" }],
              },
              selected_tool_keys: ["create_profiling_report"],
              execution_notes: ["Dry-run mode does not call external AI providers or expose secrets."],
              output_text: null,
              raw_response: null,
            }),
          ),
        );
      }
      if (url.includes("/api/ai-tunings/plans/preview") && init?.method === "POST") {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              plan_id: "tuning-plan-123",
              status: "dry_run_preview",
              created_at: "2026-06-03T00:00:00Z",
              dataset_id: "cms-synthetic-rif",
              target_agent_key: "data-preparation-orchestrator",
              selected_tunings: [
                {
                  key: "prompt-optimization",
                  label: "Prompt Optimization",
                  category: "prompt",
                  short_description: "Improve instructions and output schemas.",
                  recommended_neuroengine_use: "First tuning layer for every agent.",
                  implementation_status: "preview_ready",
                  required_inputs: ["prompt version"],
                  safety_gates: ["prompt provenance"],
                  supported_agents: ["data-preparation-orchestrator"],
                },
              ],
              ordered_steps: [{ step: 1, tuning_key: "prompt-optimization" }],
              required_evidence: ["baseline evaluation result", "human review owner"],
              safety_notes: ["This tuning plan is a governed preview and does not start live model training."],
              responses_payload_preview: {
                model: "gpt-5.5",
                tools: [{ type: "function", name: "preview_tuning_plan" }],
              },
            }),
          ),
        );
      }
      return Promise.reject(new Error(`Unhandled fetch: ${url}`));
    });
    vi.stubGlobal("fetch", fetchMock);
  });

  it("loads agent catalog and previews Responses API payloads", async () => {
    render(<AIAgentOrchestrationPage />);

    await waitFor(() => {
      expect(screen.getAllByText("Data Preparation Orchestrator").length).toBeGreaterThan(0);
      expect(screen.getByText("Azure Health Data Services FHIR/DICOM/MedTech")).toBeInTheDocument();
      expect(screen.getByText("AI tuning catalog")).toBeInTheDocument();
      expect(screen.getByText("Prompt Optimization")).toBeInTheDocument();
      expect(screen.getByText("Eval-Driven Tuning")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Preview agent payload").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Agent run preview")).toBeInTheDocument();
      expect(screen.getByText("agent-123 • dry_run_preview • 1 tool(s)")).toBeInTheDocument();
      expect(screen.getByText(/create_profiling_report/)).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Preview tuning plan").click();
    });

    await waitFor(() => {
      expect(screen.getByText("AI tuning plan preview")).toBeInTheDocument();
      expect(screen.getByText("tuning-plan-123 • dry_run_preview • 1 tuning(s)")).toBeInTheDocument();
      expect(screen.getByText(/preview_tuning_plan/)).toBeInTheDocument();
    });
  });
});
