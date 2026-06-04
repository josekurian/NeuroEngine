import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ClinicalServicePage } from "../pages/ClinicalServicePage";
import { clinicalServiceWorkspaces } from "../config/clinical-services";

describe("ClinicalServicePage", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn((input: RequestInfo | URL) => {
        const url = String(input);
        if (url.includes("/api/runtime/neuro-wellness/samples")) {
          return Promise.resolve(
            new Response(
              JSON.stringify([
                {
                  name: "testing-full-run",
                  label: "Full independent testing run",
                  endpoint: "/testing/run",
                  method: "POST",
                  payload: {},
                },
              ]),
            ),
          );
        }
        if (url.includes("/api/wearables/adapters")) {
          return Promise.resolve(
            new Response(
              JSON.stringify({
                server: "wearable-mcp",
                adapters: [
                  {
                    key: "whoop-adapter",
                    vendor: "whoop",
                    display_name: "WHOOP Adapter",
                    capabilities: [],
                    supported_signals: ["recovery.score.v1"],
                  },
                ],
              }),
            ),
          );
        }
        if (url.includes("/api/wearables/samples")) {
          return Promise.resolve(
            new Response(
              JSON.stringify([
                {
                  vendor_key: "whoop",
                  label: "WHOOP recovery and respiration",
                  payload: {},
                },
              ]),
            ),
          );
        }
        if (url.includes("/api/runtime/neuro-wellness")) {
          return Promise.resolve(
            new Response(
              JSON.stringify({
                catalog: {
                  key: "neuro-wellness",
                  label: "Neuro-Wellness AI",
                  port: 8054,
                  deployment_tier: "hybrid",
                  description: "Stress, sleep, recovery, and behavioral guidance copilot surfaces.",
                  api_interfaces: ["rest", "graphql"],
                  mcp_servers: ["wearable-mcp"],
                  development_capabilities: ["Prompt iteration"],
                  testing_capabilities: ["Replay testing"],
                  monitoring_capabilities: ["Engagement telemetry"],
                },
                health: { status: "ok", service: "neuro-wellness", port: 8054 },
                service_info: {},
                workspace: {},
                capabilities: {
                  development: { lane: "development", capabilities: ["Prompt iteration"], status: "ready" },
                  testing: { lane: "testing", capabilities: ["Replay testing"], status: "ready" },
                  monitoring: { lane: "monitoring", capabilities: ["Engagement telemetry"], status: "ready" },
                },
                testing_steps: [
                  {
                    key: "input-validation",
                    name: "Input Validation",
                    objective: "Validate intake inputs",
                    required_inputs: ["sleep_hours"],
                    success_criteria: [],
                  },
                ],
                monitoring_summary: {
                  service_key: "neuro-wellness",
                  metrics: [{ name: "copilot_latency_ms", target: 800, status: "healthy" }],
                  alerts: ["Escalate on low recovery"],
                },
              }),
            ),
          );
        }
        return Promise.reject(new Error(`Unhandled fetch: ${url}`));
      }),
    );
  });

  it("renders live runtime data and sample use cases", async () => {
    render(
      <MemoryRouter>
        <ClinicalServicePage workspace={clinicalServiceWorkspaces[0]} />
      </MemoryRouter>,
    );

    await waitFor(() => {
      expect(screen.getByText("Runtime health")).toBeInTheDocument();
    });

    expect(screen.getByText("Full independent testing run")).toBeInTheDocument();
    expect(screen.getByText("WHOOP Adapter")).toBeInTheDocument();
    expect(screen.getByText("WHOOP recovery and respiration")).toBeInTheDocument();
    expect(screen.getByText("ok")).toBeInTheDocument();
  });
});
