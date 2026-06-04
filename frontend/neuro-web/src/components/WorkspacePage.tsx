import { useState } from "react";

import { serviceTabContent } from "../config/page-content";
import type { ClinicalServiceWorkspace, WorkspaceTab } from "../config/clinical-services";
import { workspaceTabs } from "../config/workspace-tabs";
import { WorkspaceTabs } from "./WorkspaceTabs";

interface WorkspacePageProps {
  workspace: ClinicalServiceWorkspace;
}

export function WorkspacePage({ workspace }: WorkspacePageProps) {
  const defaultTab = workspace.tabs.includes("development") ? "development" : workspace.tabs[0];
  const [activeTab, setActiveTab] = useState<WorkspaceTab>(defaultTab);
  const content = serviceTabContent[workspace.key][activeTab];

  return (
    <main className="content">
      <header className="hero">
        <div>
          <p className="eyebrow">Clinical AI service</p>
          <h2>{workspace.label}</h2>
          <p className="hero-copy">{workspace.description}</p>
        </div>
        <div className="hero-grid">
          <article className="metric-card">
            <span>Deployment tier</span>
            <strong>{workspace.deploymentTier}</strong>
          </article>
          <article className="metric-card">
            <span>Primary agents</span>
            <strong>{workspace.primaryAgents.length}</strong>
          </article>
          <article className="metric-card">
            <span>MCP servers</span>
            <strong>{workspace.mcpServers.length}</strong>
          </article>
          <article className="metric-card">
            <span>Interfaces</span>
            <strong>{workspace.apiSurfaces.join(", ")}</strong>
          </article>
        </div>
      </header>

      <section className="summary-grid">
        <article className="summary-card">
          <p className="eyebrow">Users</p>
          <h3>Intended teams</h3>
          <ul className="tag-list">
            {workspace.intendedUsers.map((user) => (
              <li key={user}>{user}</li>
            ))}
          </ul>
        </article>

        <article className="summary-card">
          <p className="eyebrow">Agents</p>
          <h3>Operating agents</h3>
          <ul className="detail-list compact">
            {workspace.primaryAgents.map((agent) => (
              <li key={agent}>{agent}</li>
            ))}
          </ul>
        </article>

        <article className="summary-card">
          <p className="eyebrow">MCP</p>
          <h3>Connected servers</h3>
          <ul className="detail-list compact">
            {workspace.mcpServers.map((server) => (
              <li key={server}>{server}</li>
            ))}
          </ul>
        </article>
      </section>

      <WorkspaceTabs
        activeTab={activeTab}
        onChange={setActiveTab}
        section={content}
        tabs={workspaceTabs}
        workspace={workspace}
      />
    </main>
  );
}
