import { useEffect, useState } from "react";

import {
  fetchAgentCapabilityCatalog,
  previewTuningPlan,
  previewAgentRun,
  type AgentCapabilityCatalog,
  type AgentRunResult,
  type TuningPlanResult,
} from "../lib/api";

export function AIAgentOrchestrationPage() {
  const [catalog, setCatalog] = useState<AgentCapabilityCatalog | null>(null);
  const [selectedAgent, setSelectedAgent] = useState("data-preparation-orchestrator");
  const [selectedDataset, setSelectedDataset] = useState("cms-synthetic-rif");
  const [objective, setObjective] = useState(
    "Plan the next safe data-preparation steps and identify human review gates.",
  );
  const [preview, setPreview] = useState<AgentRunResult | null>(null);
  const [selectedTuningKeys, setSelectedTuningKeys] = useState<string[]>([]);
  const [tuningPlan, setTuningPlan] = useState<TuningPlanResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const payload = await fetchAgentCapabilityCatalog();
        if (!cancelled) {
          setCatalog(payload);
          setSelectedTuningKeys(payload.tuning_capabilities.map((tuning) => tuning.key));
          setError(null);
        }
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : "Unable to load AI agent catalog.");
        }
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  async function handlePreview() {
    setError(null);
    try {
      const result = await previewAgentRun(selectedAgent, objective, selectedDataset);
      setPreview(result);
    } catch (previewError) {
      setError(previewError instanceof Error ? previewError.message : "Unable to preview agent run.");
    }
  }

  async function handlePreviewTuningPlan() {
    setError(null);
    try {
      const result = await previewTuningPlan(selectedTuningKeys, objective, selectedDataset, selectedAgent);
      setTuningPlan(result);
    } catch (previewError) {
      setError(previewError instanceof Error ? previewError.message : "Unable to preview tuning plan.");
    }
  }

  function toggleTuning(tuningKey: string) {
    setSelectedTuningKeys((current) =>
      current.includes(tuningKey) ? current.filter((key) => key !== tuningKey) : [...current, tuningKey],
    );
  }

  return (
    <section className="page">
      <header className="page-header">
        <p className="eyebrow">Phase 7</p>
        <h2>AI Agent Orchestration</h2>
        <p>
          Responses API oriented agent layer for data preparation, research assistance, reviewer copilots, and
          insight-generation workflows.
        </p>
      </header>

      {error ? (
        <div className="error-banner" role="alert">
          {error}
        </div>
      ) : null}

      {catalog ? (
        <>
          <div className="panel">
            <h3>Agent catalog</h3>
            <div className="sample-grid">
              {catalog.agents.map((agent) => (
                <article className="sample-card" key={agent.key}>
                  <h4>{agent.label}</h4>
                  <p>{agent.description}</p>
                  <small>{agent.default_model}</small>
                  <ul className="bullet-list">
                    {agent.recommended_workflows.map((workflow) => (
                      <li key={workflow}>{workflow}</li>
                    ))}
                  </ul>
                </article>
              ))}
            </div>
          </div>

          <div className="panel">
            <h3>Preview Responses API run</h3>
            <label>
              Agent
              <select value={selectedAgent} onChange={(event) => setSelectedAgent(event.target.value)}>
                {catalog.agents.map((agent) => (
                  <option key={agent.key} value={agent.key}>
                    {agent.label}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Dataset
              <input value={selectedDataset} onChange={(event) => setSelectedDataset(event.target.value)} />
            </label>
            <label>
              Objective
              <textarea value={objective} onChange={(event) => setObjective(event.target.value)} />
            </label>
            <button className="sample-button" type="button" onClick={() => void handlePreview()}>
              Preview agent payload
            </button>
          </div>

          <div className="panel">
            <h3>Available tool expansion targets</h3>
            <div className="summary-grid">
              <article>
                <h3>Hosted tools</h3>
                <p>{catalog.hosted_tool_options.join(", ")}</p>
              </article>
              <article>
                <h3>Cloud and MCP targets</h3>
                <p>{catalog.cloud_expansion_targets.join("; ")}</p>
              </article>
            </div>
          </div>

          <div className="panel">
            <h3>AI tuning catalog</h3>
            <p>
              {catalog.tuning_capabilities.length} governed tuning type(s) are available for planning. Select the
              tuning layers to include in a dry-run plan.
            </p>
            <div className="sample-grid">
              {catalog.tuning_capabilities.map((tuning) => (
                <article className="sample-card" key={tuning.key}>
                  <label className="checkbox-row">
                    <input
                      type="checkbox"
                      checked={selectedTuningKeys.includes(tuning.key)}
                      onChange={() => toggleTuning(tuning.key)}
                    />
                    <span>{tuning.label}</span>
                  </label>
                  <p>{tuning.short_description}</p>
                  <small>
                    {tuning.category} • {tuning.implementation_status.replace(/_/g, " ")}
                  </small>
                  <p className="safety-note">{tuning.recommended_neuroengine_use}</p>
                </article>
              ))}
            </div>
            <button className="sample-button" type="button" onClick={() => void handlePreviewTuningPlan()}>
              Preview tuning plan
            </button>
          </div>
        </>
      ) : null}

      {preview ? (
        <div className="panel">
          <h3>Agent run preview</h3>
          <p>
            {preview.run_id} • {preview.status} • {preview.selected_tool_keys.length} tool(s)
          </p>
          <pre className="sample-result">{JSON.stringify(preview.responses_payload, null, 2)}</pre>
        </div>
      ) : null}

      {tuningPlan ? (
        <div className="panel">
          <h3>AI tuning plan preview</h3>
          <p>
            {tuningPlan.plan_id} • {tuningPlan.status} • {tuningPlan.selected_tunings.length} tuning(s)
          </p>
          <div className="summary-grid">
            <article>
              <h3>Required evidence</h3>
              <p>{tuningPlan.required_evidence.join(", ")}</p>
            </article>
            <article>
              <h3>Safety gates</h3>
              <p>{tuningPlan.safety_notes.join(" ")}</p>
            </article>
          </div>
          <pre className="sample-result">{JSON.stringify(tuningPlan.responses_payload_preview, null, 2)}</pre>
        </div>
      ) : null}
    </section>
  );
}
