import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { DataPreparationInsightsPage } from "../pages/DataPreparationInsightsPage";

describe("DataPreparationInsightsPage", () => {
  it("renders the healthcare data preparation plan", () => {
    render(<DataPreparationInsightsPage />);

    expect(screen.getByText("Healthcare Data Preparation And Insights Plan")).toBeInTheDocument();
    expect(screen.getByText("Semantic Normalization First")).toBeInTheDocument();
    expect(screen.getByText("Evidence-Preserving Labeling")).toBeInTheDocument();
    expect(screen.getByText("Insight Preparation Layer")).toBeInTheDocument();
    expect(screen.getByText("Ontology And Entity Optimization")).toBeInTheDocument();
    expect(screen.getByText("Configurable Preparation Pipeline")).toBeInTheDocument();
    expect(screen.getByText("Human-In-The-Loop Verification")).toBeInTheDocument();
  });
});
