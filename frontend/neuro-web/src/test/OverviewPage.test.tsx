import { render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { OverviewPage } from "../pages/OverviewPage";

describe("OverviewPage", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn((input: RequestInfo | URL) => {
        const url = String(input);
        if (url.includes("/api/catalog")) {
          return Promise.resolve(new Response(JSON.stringify(new Array(7).fill({}))));
        }
        if (url.includes("/api/interfaces")) {
          return Promise.resolve(new Response(JSON.stringify({ gateway_port: 8052, interfaces: {} })));
        }
        if (url.includes("/api/lanes/testing")) {
          return Promise.resolve(new Response(JSON.stringify({ lane: "testing", services: new Array(2).fill({}) })));
        }
        return Promise.reject(new Error(`Unhandled fetch: ${url}`));
      }),
    );
  });

  it("renders live overview stats from the gateway", async () => {
    render(<OverviewPage />);

    await waitFor(() => {
      expect(screen.getByText("7")).toBeInTheDocument();
    });

    expect(screen.getByText("8052")).toBeInTheDocument();
  });
});
