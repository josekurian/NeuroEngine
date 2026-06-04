import { act, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { OpenAIToolBoxPage } from "../pages/OpenAIToolBoxPage";

const fetchMock = vi.fn();

describe("OpenAIToolBoxPage", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    fetchMock.mockImplementation((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.includes("/api/openai-toolbox/catalog")) {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              service: "openai-toolbox",
              port: 8068,
              tools: [
                {
                  key: "clinical_safety_audit",
                  label: "Clinical Safety Audit",
                  category: "guardrails",
                  description: "Audit prompt safety.",
                  safety_boundary: "Reviewer assistance only.",
                  openai_tool: { type: "function", name: "clinical_safety_audit" },
                  sample_arguments: { prompt: "Review telemetry." },
                },
              ],
              mcp_connectors: [
                {
                  key: "fhir-sandbox",
                  label: "FHIR Sandbox Connector",
                  category: "fhir",
                  server_url: "https://example-healthcare-mcp.local/fhir/sse",
                  description: "FHIR R4 read-only connector template.",
                  enabled: true,
                  require_approval: "always",
                  allowed_tools: ["fhir.search"],
                  created_at: "2026-05-31T00:00:00Z",
                  notes: "Template only.",
                },
              ],
              mcp: { tools: "/mcp/tools", call: "/mcp/call" },
              hosted_openai_tools: ["function_calling", "remote_mcp"],
              execution_policy: ["No live OpenAI call is made by this gateway slice."],
            }),
          ),
        );
      }
      if (url.includes("/api/openai-toolbox/samples")) {
        return Promise.resolve(
          new Response(
            JSON.stringify([
              {
                tool_name: "clinical_safety_audit",
                label: "Clinical Safety Audit",
                category: "guardrails",
                arguments: { prompt: "Review telemetry." },
              },
            ]),
          ),
        );
      }
      if (url.includes("/api/openai-toolbox/documentation/artifacts")) {
        return Promise.resolve(
          new Response(
            JSON.stringify([
              {
                artifact_id: "synthea-license",
                dataset_id: "synthea-synthetic-ehr",
                title: "Synthea Synthetic Patient Records License Notes",
                artifact_type: "license",
                source_uri: "local://docs/datasets/synthea/license.md",
                summary: "Synthetic dataset license and attribution notes.",
                text_sample: "Confirm attribution before derived publication.",
                vector_store_id: "vs_synthea_docs_placeholder",
                created_at: "2026-05-31T00:00:00Z",
              },
              {
                artifact_id: "synthea-fhir-schema",
                dataset_id: "synthea-synthetic-ehr",
                title: "Synthea FHIR Export Data Dictionary",
                artifact_type: "data_dictionary",
                source_uri: "local://docs/datasets/synthea/fhir-data-dictionary.md",
                summary: "FHIR resource inventory.",
                text_sample: "Normalize LOINC and UCUM units.",
                vector_store_id: "vs_synthea_docs_placeholder",
                created_at: "2026-05-31T00:00:00Z",
              },
            ]),
          ),
        );
      }
      if (url.includes("/api/openai-toolbox/execute") && init?.method === "POST") {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              execution_id: "toolbox-123",
              tool_name: "clinical_safety_audit",
              status: "completed",
              created_at: "2026-05-31T00:00:00Z",
              result: { is_safe: true, safety_verdict: "compliant_support_prompt" },
              safety_notes: ["Reviewer assistance only."],
              openai_function_call: { type: "function_call", name: "clinical_safety_audit" },
            }),
          ),
        );
      }
      if (url.includes("/api/openai-toolbox/documentation/reviews/preview") && init?.method === "POST") {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              review_id: "doc-review-123",
              dataset_id: "synthea-synthetic-ehr",
              status: "dry_run_preview",
              created_at: "2026-05-31T00:00:00Z",
              reviewed_artifacts: [],
              findings: [{ dimension: "license", severity: "medium", artifact_id: "synthea-license" }],
              recommended_actions: ["Confirm license terms with a data steward."],
              human_review_required: true,
              responses_payload_preview: {
                model: "gpt-5.5",
                tools: [{ type: "file_search", vector_store_ids: ["vs_synthea_docs_placeholder"] }],
              },
            }),
          ),
        );
      }
      if (url.includes("/api/openai-toolbox/responses/preview") && init?.method === "POST") {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              run_id: "toolbox-agent-123",
              mode: "dry_run",
              status: "dry_run_preview",
              created_at: "2026-05-31T00:00:00Z",
              responses_payload: {
                model: "gpt-5.5",
                input: [{ role: "user", content: "Build a governed ToolBox plan." }],
                tools: [{ type: "function", name: "clinical_safety_audit" }],
              },
              selected_tool_keys: ["clinical_safety_audit"],
              execution_notes: ["Dry-run mode does not call external AI providers or expose secrets."],
              output_text: null,
              raw_response: null,
            }),
          ),
        );
      }
      return Promise.reject(new Error(`Unhandled fetch: ${url}`));
    });
    vi.stubGlobal("fetch", fetchMock);
  });

  it("loads ToolBox catalog and executes a sample tool", async () => {
    render(<OpenAIToolBoxPage />);

    await waitFor(() => {
      expect(screen.getAllByText("Clinical Safety Audit").length).toBeGreaterThan(0);
      expect(screen.getByText(/MCP endpoints/)).toBeInTheDocument();
      expect(screen.getAllByText("FHIR Sandbox Connector").length).toBeGreaterThan(0);
      expect(screen.getByText("Dataset documentation review")).toBeInTheDocument();
      expect(screen.getByText(/Synthea Synthetic Patient Records License Notes/)).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Preview documentation review").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Documentation review preview")).toBeInTheDocument();
      expect(screen.getByText("doc-review-123 • synthea-synthetic-ehr • 1 finding(s)")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Execute local tool").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Tool execution result")).toBeInTheDocument();
      expect(screen.getByText("toolbox-123 • clinical_safety_audit • completed")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Preview Responses API payload").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Responses API payload preview")).toBeInTheDocument();
      expect(screen.getByText("toolbox-agent-123 • dry_run_preview • 1 tool(s)")).toBeInTheDocument();
    });
  });
});
