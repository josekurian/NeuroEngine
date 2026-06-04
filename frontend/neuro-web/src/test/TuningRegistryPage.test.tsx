import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { TuningRegistryPage } from "../pages/TuningRegistryPage";

const fetchMock = vi.fn();

const baseRecord = {
  record_id: "toolbox-safety-routing-v1",
  name: "OpenAI ToolBox safety and function routing",
  tuning_type: "tool-orchestration",
  owner: "AI Platform Tooling",
  dataset_id: "synthea-synthetic-ehr",
  source_flow: "openai-toolbox",
  target: "OpenAI ToolBox Responses preview for safety audit and telemetry tools",
  model_or_tool_config: {
    model: "gpt-5.5",
    selected_tools: ["clinical_safety_audit", "documentation_review"],
  },
  thresholds: {
    safety_audit_min_precision: 0.98,
    human_review_confidence_floor: 0.92,
  },
  eval_set: {
    eval_set_id: "eval-toolbox-safety-docreview-v1",
    name: "ToolBox safety and documentation review regression set",
    description: "Synthetic EHR prompts and documentation artifacts.",
    sample_count: 48,
    metrics: { safety_precision: 0.99 },
    required_pass_thresholds: { safety_precision: 0.98 },
  },
  reviewer_status: "changes_requested",
  promotion_decision: "blocked",
  safety_gates: ["All remote MCP connectors require approval before execution."],
  evidence: ["OpenAI ToolBox catalog exposes clinical_safety_audit."],
  notes: "Reviewer asked for an explicit latency threshold.",
  reviewer_id: "governance-reviewer",
  review_notes: "Add latency budget.",
  reviewed_at: "2026-06-03T09:00:00Z",
  promotion_decided_by: "release-owner",
  promotion_notes: "Blocked until latency is validated.",
  promotion_decided_at: "2026-06-03T09:00:00Z",
  created_at: "2026-06-03T09:00:00Z",
  updated_at: "2026-06-03T09:00:00Z",
};

const semanticRecord = {
  ...baseRecord,
  record_id: "semantic-classification-confidence-v1",
  name: "Semantic classification confidence calibration",
  tuning_type: "confidence-calibration",
  owner: "Semantic Preparation",
  dataset_id: "cms-synthetic-rif",
  source_flow: "semantic-preparation",
  reviewer_status: "approved",
  promotion_decision: "promoted",
};

describe("TuningRegistryPage", () => {
  beforeEach(() => {
    let currentRecord = { ...baseRecord };
    fetchMock.mockReset();
    fetchMock.mockImplementation((input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);

      if (url.includes("/api/ai-tunings/registry/summary")) {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              total_records: 2,
              by_tuning_type: { "tool-orchestration": 1, "confidence-calibration": 1 },
              by_source_flow: { "openai-toolbox": 1, "semantic-preparation": 1 },
              by_reviewer_status: { changes_requested: 1, approved: 1 },
              by_promotion_decision: { blocked: 1, promoted: 1 },
              review_queue_count: 1,
              promotion_ready_count: 0,
              blocked_count: 1,
            }),
          ),
        );
      }

      if (url.endsWith("/api/ai-tunings/registry") && !init) {
        return Promise.resolve(new Response(JSON.stringify([currentRecord, semanticRecord])));
      }

      if (url.includes("/api/ai-tunings/registry/toolbox-safety-routing-v1") && init?.method === "PUT") {
        const payload = JSON.parse(String(init.body));
        currentRecord = {
          ...currentRecord,
          ...payload,
          updated_at: "2026-06-03T10:00:00Z",
        };
        return Promise.resolve(new Response(JSON.stringify(currentRecord)));
      }

      if (url.includes("/api/ai-tunings/registry/toolbox-safety-routing-v1/review") && init?.method === "POST") {
        const payload = JSON.parse(String(init.body));
        currentRecord = {
          ...currentRecord,
          reviewer_status: payload.reviewer_status,
          reviewer_id: payload.reviewer_id,
          review_notes: payload.notes,
          reviewed_at: "2026-06-03T10:15:00Z",
          updated_at: "2026-06-03T10:15:00Z",
        };
        return Promise.resolve(new Response(JSON.stringify(currentRecord)));
      }

      if (url.includes("/api/ai-tunings/registry/toolbox-safety-routing-v1/promotion") && init?.method === "POST") {
        const payload = JSON.parse(String(init.body));
        currentRecord = {
          ...currentRecord,
          promotion_decision: payload.promotion_decision,
          promotion_decided_by: payload.decided_by,
          promotion_notes: payload.notes,
          promotion_decided_at: "2026-06-03T10:30:00Z",
          updated_at: "2026-06-03T10:30:00Z",
        };
        return Promise.resolve(new Response(JSON.stringify(currentRecord)));
      }

      return Promise.reject(new Error(`Unhandled fetch: ${url}`));
    });
    vi.stubGlobal("fetch", fetchMock);
  });

  it("loads, edits, reviews, and promotes registry entries", async () => {
    render(<TuningRegistryPage />);

    await waitFor(() => {
      expect(screen.getByText("OpenAI ToolBox safety and function routing")).toBeInTheDocument();
      expect(screen.getByText("Semantic classification confidence calibration")).toBeInTheDocument();
      expect(screen.getByText("Total records")).toBeInTheDocument();
      expect(screen.getByText("Edit registry entry")).toBeInTheDocument();
    });

    fireEvent.change(screen.getByLabelText("Owner"), { target: { value: "AI Platform Governance" } });

    await act(async () => {
      screen.getByText("Save registry entry").click();
    });

    await waitFor(() => {
      const putCall = fetchMock.mock.calls.find(
        ([url, init]) => String(url).includes("/toolbox-safety-routing-v1") && init?.method === "PUT",
      );
      expect(putCall).toBeTruthy();
      const payload = JSON.parse(String(putCall?.[1]?.body));
      expect(payload.owner).toBe("AI Platform Governance");
    });

    await act(async () => {
      screen.getByText("Approve review").click();
    });

    await waitFor(() => {
      const reviewCall = fetchMock.mock.calls.find(
        ([url, init]) => String(url).includes("/review") && init?.method === "POST",
      );
      expect(reviewCall).toBeTruthy();
      expect(JSON.parse(String(reviewCall?.[1]?.body)).reviewer_status).toBe("approved");
    });

    await act(async () => {
      screen.getByText("Approve shadow").click();
    });

    await waitFor(() => {
      const promotionCall = fetchMock.mock.calls.find(
        ([url, init]) => String(url).includes("/promotion") && init?.method === "POST",
      );
      expect(promotionCall).toBeTruthy();
      expect(JSON.parse(String(promotionCall?.[1]?.body)).promotion_decision).toBe("approved_for_shadow");
    });
  });
});
