import { clinicalServiceWorkspaces } from "./clinical-services";

export interface NavigationItem {
  label: string;
  route: string;
  type: "page" | "group";
  children?: NavigationItem[];
}

export const neuroWebNavigation: NavigationItem[] = [
  { label: "Platform Overview", route: "/", type: "page" },
  {
    label: "Clinical AI Services",
    route: "/services",
    type: "group",
    children: clinicalServiceWorkspaces.map((workspace) => ({
      label: workspace.label,
      route: workspace.route,
      type: "page",
    })),
  },
  { label: "Agent Teams", route: "/agent-teams", type: "page" },
  { label: "Research & Academics", route: "/research-academics", type: "page" },
  { label: "Data Preparation", route: "/data-preparation-insights", type: "page" },
  { label: "Semantic Pipeline", route: "/semantic-preparation", type: "page" },
  { label: "AI Agent Orchestration", route: "/ai-agent-orchestration", type: "page" },
  { label: "OpenAI ToolBox", route: "/openai-toolbox", type: "page" },
  { label: "Tuning Registry", route: "/tuning-registry", type: "page" },
  { label: "MCP Servers", route: "/mcp-servers", type: "page" },
  { label: "API Gateway", route: "/api-gateway", type: "page" },
  { label: "Hospital Deployments", route: "/hospital-deployments", type: "page" },
  { label: "Governance", route: "/governance", type: "page" },
];
