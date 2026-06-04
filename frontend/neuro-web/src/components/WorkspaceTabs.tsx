import type { WorkspaceTabDefinition } from "../config/workspace-tabs";
import type { ClinicalServiceWorkspace, WorkspaceTab } from "../config/clinical-services";
import type { WorkspaceSection } from "../config/page-content";

interface WorkspaceTabsProps {
  workspace: ClinicalServiceWorkspace;
  tabs: WorkspaceTabDefinition[];
  activeTab: WorkspaceTab;
  onChange: (tab: WorkspaceTab) => void;
  section: WorkspaceSection;
}

export function WorkspaceTabs({ workspace, tabs, activeTab, onChange, section }: WorkspaceTabsProps) {
  const visibleTabs = tabs.filter((tab) => workspace.tabs.includes(tab.key));

  return (
    <section className="workspace-panel">
      <div className="tab-row">
        {visibleTabs.map((tab) => (
          <button
            className={tab.key === activeTab ? "tab-chip active" : "tab-chip"}
            key={tab.key}
            onClick={() => onChange(tab.key)}
            type="button"
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="tab-card">
        <div className="tab-card-header">
          <div>
            <p className="eyebrow">Workspace tab</p>
            <h3>{section.title}</h3>
          </div>
          <p className="tab-purpose">
            {visibleTabs.find((tab) => tab.key === activeTab)?.purpose}
          </p>
        </div>
        <p className="section-summary">{section.summary}</p>
        <ul className="detail-list">
          {section.bullets.map((bullet) => (
            <li key={bullet}>{bullet}</li>
          ))}
        </ul>
      </div>
    </section>
  );
}
