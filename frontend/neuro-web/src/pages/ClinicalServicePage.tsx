import { useEffect, useMemo, useState } from "react";

import type { ClinicalServiceWorkspace, WorkspaceTab } from "../config/clinical-services";
import { workspaceTabs } from "../config/workspace-tabs";
import {
  fetchRuntime,
  fetchRuntimeSamples,
  fetchWearableAdapters,
  fetchWearableSamples,
  runWearableSampleIngest,
  runRuntimeSample,
  type RuntimePayload,
  type RuntimeSample,
  type RuntimeSampleResult,
  type WearableAdapterManifest,
  type WearableSample,
  type WearableSampleRunResult,
} from "../lib/api";

interface ClinicalServicePageProps {
  workspace: ClinicalServiceWorkspace;
}

const tabDescriptions: Record<WorkspaceTab, string> = {
  overview: "Service purpose, target users, deployment tier, and ownership.",
  development: "Prompt versions, model providers, feature flags, and release work.",
  testing: "Evaluation datasets, replay workflows, regression suites, and safety gates.",
  monitoring: "Latency, uptime, alerting, drift, and operational dashboards.",
  agents: "Workspace agents, AI agent teams, handoffs, and operating permissions.",
  mcp: "Connected MCP servers, approved tools, and integration health status.",
  api: "REST, GraphQL, WebSocket, gRPC, and MCP entry points for this service.",
  workflows: "Temporal, n8n, streaming, and escalation automations.",
  datasets: "Validation cohorts, modality mappings, and provenance controls.",
  governance: "Clinical review requirements, audit controls, and rollout approvals.",
};

const laneTitles: Partial<Record<WorkspaceTab, string>> = {
  development: "Development lane capabilities",
  testing: "Independent testing steps",
  monitoring: "Monitoring summary",
};

function renderTabBody(activeTab: WorkspaceTab, runtime: RuntimePayload | null, workspace: ClinicalServiceWorkspace) {
  if (!runtime) {
    return <p>Connecting to backend runtime...</p>;
  }

  if (activeTab === "development") {
    const capabilities = runtime.capabilities.development?.capabilities ?? runtime.catalog.development_capabilities;
    return (
      <ul className="bullet-list">
        {capabilities.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    );
  }

  if (activeTab === "testing") {
    if (runtime.testing_steps.length > 0) {
      return (
        <div className="step-list">
          {runtime.testing_steps.map((step) => (
            <article className="step-card" key={step.key}>
              <h4>{step.name}</h4>
              <p>{step.objective}</p>
              <small>{step.required_inputs.join(" • ")}</small>
            </article>
          ))}
        </div>
      );
    }
    return (
      <ul className="bullet-list">
        {(runtime.capabilities.testing?.capabilities ?? runtime.catalog.testing_capabilities).map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    );
  }

  if (activeTab === "monitoring") {
    const metrics = runtime.monitoring_summary?.metrics ?? [];
    const alerts = runtime.monitoring_summary?.alerts ?? runtime.catalog.monitoring_capabilities;
    return (
      <div className="runtime-grid">
        <div>
          <h4>Metrics</h4>
          <ul className="bullet-list">
            {metrics.map((metric) => (
              <li key={metric.name}>
                {metric.name}: target {metric.target}, status {metric.status}
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h4>Alerts</h4>
          <ul className="bullet-list">
            {alerts.map((alert) => (
              <li key={alert}>{alert}</li>
            ))}
          </ul>
        </div>
      </div>
    );
  }

  if (activeTab === "api") {
    return (
      <ul className="bullet-list">
        {runtime.catalog.api_interfaces.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    );
  }

  if (activeTab === "mcp") {
    return (
      <ul className="bullet-list">
        {runtime.catalog.mcp_servers.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    );
  }

  if (activeTab === "agents") {
    return (
      <ul className="bullet-list">
        {workspace.primaryAgents.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    );
  }

  return <p>{tabDescriptions[activeTab]}</p>;
}

export function ClinicalServicePage({ workspace }: ClinicalServicePageProps) {
  const [activeTab, setActiveTab] = useState<WorkspaceTab>(workspace.tabs[0]);
  const [runtime, setRuntime] = useState<RuntimePayload | null>(null);
  const [samples, setSamples] = useState<RuntimeSample[]>([]);
  const [sampleResult, setSampleResult] = useState<RuntimeSampleResult | null>(null);
  const [loadingSample, setLoadingSample] = useState<string | null>(null);
  const [wearableAdapters, setWearableAdapters] = useState<WearableAdapterManifest[]>([]);
  const [wearableSamples, setWearableSamples] = useState<WearableSample[]>([]);
  const [wearableResult, setWearableResult] = useState<WearableSampleRunResult | null>(null);
  const [loadingWearable, setLoadingWearable] = useState<string | null>(null);

  const selectedTab = useMemo(
    () => workspaceTabs.find((tab) => tab.key === activeTab),
    [activeTab],
  );

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [runtimePayload, samplePayload] = await Promise.all([
          fetchRuntime(workspace.key),
          fetchRuntimeSamples(workspace.key),
        ]);
        if (!cancelled) {
          setRuntime(runtimePayload);
          setSamples(samplePayload);
        }
        if (workspace.key === "neuro-wellness" || workspace.key === "sleep-analytics") {
          const [adapterPayload, wearableSamplePayload] = await Promise.all([
            fetchWearableAdapters(),
            fetchWearableSamples(),
          ]);
          if (!cancelled) {
            setWearableAdapters(adapterPayload.adapters);
            setWearableSamples(wearableSamplePayload);
          }
        } else if (!cancelled) {
          setWearableAdapters([]);
          setWearableSamples([]);
        }
      } catch {
        if (!cancelled) {
          setRuntime(null);
          setSamples([]);
          setWearableAdapters([]);
          setWearableSamples([]);
        }
      }
    }

    void load();
    return () => {
      cancelled = true;
    };
  }, [workspace.key]);

  async function handleRunSample(sampleName: string) {
    setLoadingSample(sampleName);
    try {
      const result = await runRuntimeSample(workspace.key, sampleName);
      setSampleResult(result);
    } finally {
      setLoadingSample(null);
    }
  }

  async function handleRunWearable(vendorKey: string) {
    setLoadingWearable(vendorKey);
    try {
      const result = await runWearableSampleIngest(vendorKey, workspace.key);
      setWearableResult(result);
    } finally {
      setLoadingWearable(null);
    }
  }

  return (
    <section className="page">
      <header className="page-header">
        <p className="eyebrow">Clinical Service Workspace</p>
        <div className="title-row">
          <h2>{runtime?.catalog.label ?? workspace.label}</h2>
          <span className="port-pill">
            {workspace.backendServiceName}:{runtime?.catalog.port ?? workspace.port}
          </span>
        </div>
        <p>{runtime?.catalog.description ?? workspace.description}</p>
      </header>

      <div className="panel summary-grid">
        <article>
          <h3>Runtime health</h3>
          <p>{runtime?.health.status ?? "unavailable"}</p>
        </article>
        <article>
          <h3>Deployment tier</h3>
          <p>{runtime?.catalog.deployment_tier ?? workspace.deploymentTier}</p>
        </article>
        <article>
          <h3>MCP servers</h3>
          <p>{(runtime?.catalog.mcp_servers ?? workspace.mcpServers).join(", ")}</p>
        </article>
        <article>
          <h3>Interfaces</h3>
          <p>{(runtime?.catalog.api_interfaces ?? workspace.apiSurfaces).join(", ")}</p>
        </article>
      </div>

      <div className="tab-row">
        {workspace.tabs.map((tab) => (
          <button
            key={tab}
            className={tab === activeTab ? "tab active" : "tab"}
            onClick={() => setActiveTab(tab)}
            type="button"
          >
            {workspaceTabs.find((item) => item.key === tab)?.label ?? tab}
          </button>
        ))}
      </div>

      <div className="panel tab-panel">
        <h3>{laneTitles[activeTab] ?? selectedTab?.label}</h3>
        <p>{selectedTab?.purpose}</p>
        {renderTabBody(activeTab, runtime, workspace)}
      </div>

      {samples.length > 0 ? (
        <div className="panel">
          <h3>Sample use cases</h3>
          <div className="sample-grid">
            {samples.map((sample) => (
              <article className="sample-card" key={sample.name}>
                <h4>{sample.label}</h4>
                <p>{sample.endpoint}</p>
                <button
                  className="sample-button"
                  disabled={loadingSample === sample.name}
                  onClick={() => void handleRunSample(sample.name)}
                  type="button"
                >
                  {loadingSample === sample.name ? "Running..." : "Run sample"}
                </button>
              </article>
            ))}
          </div>
          {sampleResult ? (
            <pre className="sample-result">{JSON.stringify(sampleResult.result, null, 2)}</pre>
          ) : null}
        </div>
      ) : null}

      {wearableAdapters.length > 0 ? (
        <div className="panel">
          <h3>Wearable adapters</h3>
          <div className="sample-grid">
            {wearableAdapters.map((adapter) => (
              <article className="sample-card" key={adapter.key}>
                <h4>{adapter.display_name}</h4>
                <p>{adapter.supported_signals.join(" • ")}</p>
              </article>
            ))}
          </div>
          <h3 className="wearable-heading">Wearable sample ingest</h3>
          <div className="sample-grid">
            {wearableSamples.map((sample) => (
              <article className="sample-card" key={sample.vendor_key}>
                <h4>{sample.label}</h4>
                <p>{sample.vendor_key}</p>
                <button
                  className="sample-button"
                  disabled={loadingWearable === sample.vendor_key}
                  onClick={() => void handleRunWearable(sample.vendor_key)}
                  type="button"
                >
                  {loadingWearable === sample.vendor_key ? "Ingesting..." : "Ingest into service"}
                </button>
              </article>
            ))}
          </div>
          {wearableResult ? (
            <pre className="sample-result">{JSON.stringify(wearableResult.ingest_result, null, 2)}</pre>
          ) : null}
        </div>
      ) : null}
    </section>
  );
}
