import { NavLink, Route, Routes } from "react-router-dom";

import { neuroWebNavigation } from "./config/navigation";
import { clinicalServiceWorkspaces } from "./config/clinical-services";
import { ClinicalServicePage } from "./pages/ClinicalServicePage";
import { AIAgentOrchestrationPage } from "./pages/AIAgentOrchestrationPage";
import { DashboardPage } from "./pages/DashboardPage";
import { DataPreparationInsightsPage } from "./pages/DataPreparationInsightsPage";
import { OverviewPage } from "./pages/OverviewPage";
import { OpenAIToolBoxPage } from "./pages/OpenAIToolBoxPage";
import { ResearchAcademicPage } from "./pages/ResearchAcademicPage";
import { SemanticPreparationPage } from "./pages/SemanticPreparationPage";
import { SimpleInfoPage } from "./pages/SimpleInfoPage";
import { TuningRegistryPage } from "./pages/TuningRegistryPage";

function App() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-block">
          <p className="eyebrow">NeuroEngine</p>
          <h1>Clinical AI Platform</h1>
          <p className="muted">Independent workspaces for development, testing, and monitoring.</p>
        </div>
        <nav className="nav">
          {neuroWebNavigation.map((item) =>
            item.type === "group" ? (
              <div key={item.label} className="nav-group">
                <span className="nav-group-label">{item.label}</span>
                {item.children?.map((child) => (
                  <NavLink
                    key={child.route}
                    className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}
                    to={child.route}
                  >
                    {child.label}
                  </NavLink>
                ))}
              </div>
            ) : (
              <NavLink
                key={item.route}
                className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}
                to={item.route}
              >
                {item.label}
              </NavLink>
            ),
          )}
        </nav>
      </aside>
      <main className="content">
        <Routes>
          <Route path="/" element={<OverviewPage />} />
          <Route path="/services" element={<DashboardPage />} />
          {clinicalServiceWorkspaces.map((workspace) => (
            <Route
              key={workspace.key}
              path={workspace.route}
              element={<ClinicalServicePage workspace={workspace} />}
            />
          ))}
          <Route
            path="/agent-teams"
            element={
              <SimpleInfoPage
                title="Agent Teams"
                summary="Map AI agencies, agent teams, and workspace agents to each service workspace without cross-service coupling."
                bullets={[
                  "Assign team-level ownership per service line.",
                  "Keep monitoring, escalation, and documentation agents visible next to each service.",
                  "Version prompts and tool permissions independently by service.",
                ]}
              />
            }
          />
          <Route path="/research-academics" element={<ResearchAcademicPage />} />
          <Route path="/data-preparation-insights" element={<DataPreparationInsightsPage />} />
          <Route path="/semantic-preparation" element={<SemanticPreparationPage />} />
          <Route path="/ai-agent-orchestration" element={<AIAgentOrchestrationPage />} />
          <Route path="/openai-toolbox" element={<OpenAIToolBoxPage />} />
          <Route path="/tuning-registry" element={<TuningRegistryPage />} />
          <Route
            path="/mcp-servers"
            element={
              <SimpleInfoPage
                title="MCP Servers"
                summary="Track approved MCP servers, tool scopes, and integration health for each service workspace."
                bullets={[
                  "Show server health and policy state.",
                  "Separate clinical and research tool scopes.",
                  "Audit tool usage by tenant, facility, and service workspace.",
                ]}
              />
            }
          />
          <Route
            path="/api-gateway"
            element={
              <SimpleInfoPage
                title="API Gateway"
                summary="Use the gateway as the single hospital-facing control plane for auth, routing, and API governance."
                bullets={[
                  "Route REST, GraphQL, WebSocket, and MCP traffic through one layer.",
                  "Inject tenant and facility context before downstream service access.",
                  "Apply model usage controls, audit propagation, and throttling centrally.",
                ]}
              />
            }
          />
          <Route
            path="/hospital-deployments"
            element={
              <SimpleInfoPage
                title="Hospital Deployments"
                summary="Support large health systems with isolated service views, shared governance, and facility-specific workflows."
                bullets={[
                  "Partition workspaces by hospital, clinic, and program.",
                  "Keep research, pilot, and clinical production tiers distinct.",
                  "Expose rollout state, approvals, and monitoring per tenant.",
                ]}
              />
            }
          />
          <Route
            path="/governance"
            element={
              <SimpleInfoPage
                title="Governance"
                summary="Track readiness, review state, and operational controls for all clinical AI services."
                bullets={[
                  "Expose validation status before promotion.",
                  "Record policy requirements for model and tool changes.",
                  "Keep deployment and monitoring evidence attached to each service.",
                ]}
              />
            }
          />
        </Routes>
      </main>
    </div>
  );
}

export default App;
