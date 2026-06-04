import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ResearchAcademicPage } from "../pages/ResearchAcademicPage";

describe("ResearchAcademicPage", () => {
  it("renders current research tool tracks", () => {
    render(<ResearchAcademicPage />);

    expect(screen.getByText("Latest AI Tooling For Medical Research And Academic Projects")).toBeInTheDocument();
    expect(screen.getByText("Agentic Research Workflows")).toBeInTheDocument();
    expect(screen.getByText("Scholarly Retrieval")).toBeInTheDocument();
    expect(screen.getByText("Biomedical Model Stacks")).toBeInTheDocument();
  });
});
