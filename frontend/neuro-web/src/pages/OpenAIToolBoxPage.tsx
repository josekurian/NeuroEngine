import { useEffect, useState } from "react";

import {
  executeOpenAITool,
  fetchOpenAIToolCatalog,
  fetchOpenAIToolDocumentationArtifacts,
  fetchOpenAIToolSamples,
  previewOpenAIToolDocumentationReview,
  previewOpenAIToolResponsesRun,
  type DocumentationArtifact,
  type DocumentationReviewResult,
  type OpenAIToolCatalog,
  type OpenAIToolExecutionResult,
  type OpenAIToolResponsesRunResult,
  type OpenAIToolSample,
} from "../lib/api";

export function OpenAIToolBoxPage() {
  const [catalog, setCatalog] = useState<OpenAIToolCatalog | null>(null);
  const [samples, setSamples] = useState<OpenAIToolSample[]>([]);
  const [selectedTool, setSelectedTool] = useState("clinical_safety_audit");
  const [argumentsText, setArgumentsText] = useState("{}");
  const [result, setResult] = useState<OpenAIToolExecutionResult | null>(null);
  const [documentationArtifacts, setDocumentationArtifacts] = useState<DocumentationArtifact[]>([]);
  const [selectedDataset, setSelectedDataset] = useState("synthea-synthetic-ehr");
  const [documentationReview, setDocumentationReview] = useState<DocumentationReviewResult | null>(null);
  const [responsesPreview, setResponsesPreview] = useState<OpenAIToolResponsesRunResult | null>(null);
  const [selectedConnectorKeys, setSelectedConnectorKeys] = useState<string[]>(["fhir-sandbox"]);
  const [objective, setObjective] = useState(
    "Build a governed ToolBox plan for safety audit, telemetry trend analysis, and human review gates.",
  );
  const [error, setError] = useState<string | null>(null);
  const [isRunning, setIsRunning] = useState(false);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [catalogPayload, samplePayload, documentationPayload] = await Promise.all([
          fetchOpenAIToolCatalog(),
          fetchOpenAIToolSamples(),
          fetchOpenAIToolDocumentationArtifacts(),
        ]);
        if (cancelled) return;
        setCatalog(catalogPayload);
        setSamples(samplePayload);
        setDocumentationArtifacts(documentationPayload);
        const firstSample = samplePayload[0];
        if (firstSample) {
          setSelectedTool(firstSample.tool_name);
          setArgumentsText(JSON.stringify(firstSample.arguments, null, 2));
        }
        setError(null);
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : "Unable to load OpenAI ToolBox catalog.");
        }
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  function handleToolChange(toolName: string) {
    setSelectedTool(toolName);
    const sample = samples.find((item) => item.tool_name === toolName);
    setArgumentsText(JSON.stringify(sample?.arguments ?? {}, null, 2));
    setResult(null);
    setResponsesPreview(null);
  }

  async function handleExecute(dryRun: boolean) {
    setIsRunning(true);
    setError(null);
    try {
      const args = JSON.parse(argumentsText) as Record<string, unknown>;
      const execution = await executeOpenAITool(selectedTool, args, dryRun);
      setResult(execution);
    } catch (executeError) {
      setError(executeError instanceof Error ? executeError.message : "Unable to execute OpenAI ToolBox tool.");
    } finally {
      setIsRunning(false);
    }
  }

  async function handlePreviewResponsesPayload() {
    setIsRunning(true);
    setError(null);
    try {
      const preview = await previewOpenAIToolResponsesRun(objective, [selectedTool], selectedConnectorKeys);
      setResponsesPreview(preview);
    } catch (previewError) {
      setError(previewError instanceof Error ? previewError.message : "Unable to preview Responses payload.");
    } finally {
      setIsRunning(false);
    }
  }

  async function handlePreviewDocumentationReview() {
    setIsRunning(true);
    setError(null);
    try {
      const review = await previewOpenAIToolDocumentationReview(selectedDataset);
      setDocumentationReview(review);
    } catch (reviewError) {
      setError(reviewError instanceof Error ? reviewError.message : "Unable to preview documentation review.");
    } finally {
      setIsRunning(false);
    }
  }

  return (
    <section className="page">
      <header className="page-header">
        <p className="eyebrow">OpenAI Tool Layer</p>
        <h2>OpenAI ToolBox Gateway</h2>
        <p>
          Convert the Google-style ToolBox capabilities into OpenAI-compatible function tools, local execution
          previews, and MCP-ready healthcare connectors.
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
            <h3>Gateway coverage</h3>
            <div className="summary-grid">
              <article>
                <h3>Function tools</h3>
                <p>
                  {catalog.tools.length} tools exposed on port {catalog.port}:{" "}
                  {catalog.tools.map((tool) => tool.label).join(", ")}
                </p>
              </article>
              <article>
                <h3>MCP endpoints</h3>
                <p>{Object.entries(catalog.mcp).map(([key, path]) => `${key}: ${path}`).join("; ")}</p>
              </article>
            </div>
          </div>

          <div className="panel">
            <h3>Remote MCP connector registry</h3>
            <div className="sample-grid">
              {catalog.mcp_connectors.map((connector) => (
                <article className="sample-card" key={connector.key}>
                  <h4>{connector.label}</h4>
                  <p>{connector.description}</p>
                  <small>
                    {connector.category} • {connector.enabled ? "enabled" : "disabled"} • approval{" "}
                    {connector.require_approval}
                  </small>
                  <p className="safety-note">{connector.server_url}</p>
                </article>
              ))}
            </div>
          </div>

          <div className="panel">
            <h3>Tool catalog</h3>
            <div className="sample-grid">
              {catalog.tools.map((tool) => (
                <article className="sample-card" key={tool.key}>
                  <h4>{tool.label}</h4>
                  <p>{tool.description}</p>
                  <small>{tool.category}</small>
                  <p className="safety-note">{tool.safety_boundary}</p>
                </article>
              ))}
            </div>
          </div>

          <div className="panel">
            <h3>Dataset documentation review</h3>
            <div className="summary-grid">
              <article>
                <h3>Available artifacts</h3>
                <p>
                  {documentationArtifacts.length} artifact(s):{" "}
                  {documentationArtifacts.map((artifact) => artifact.title).join("; ")}
                </p>
              </article>
              <article>
                <h3>File-search preview</h3>
                <p>Builds an OpenAI Responses payload with `file_search` vector store IDs when available.</p>
              </article>
            </div>
            <label>
              Dataset
              <select value={selectedDataset} onChange={(event) => setSelectedDataset(event.target.value)}>
                {Array.from(new Set(documentationArtifacts.map((artifact) => artifact.dataset_id))).map((datasetId) => (
                  <option key={datasetId} value={datasetId}>
                    {datasetId}
                  </option>
                ))}
              </select>
            </label>
            <button
              className="sample-button"
              type="button"
              disabled={isRunning}
              onClick={() => void handlePreviewDocumentationReview()}
            >
              Preview documentation review
            </button>
          </div>

          <div className="panel">
            <h3>Execute sample through gateway</h3>
            <label>
              Tool
              <select value={selectedTool} onChange={(event) => handleToolChange(event.target.value)}>
                {samples.map((sample) => (
                  <option key={sample.tool_name} value={sample.tool_name}>
                    {sample.label}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Arguments
              <textarea value={argumentsText} onChange={(event) => setArgumentsText(event.target.value)} />
            </label>
            <div className="button-row">
              <button className="sample-button" type="button" disabled={isRunning} onClick={() => void handleExecute(true)}>
                Preview function call
              </button>
              <button className="sample-button" type="button" disabled={isRunning} onClick={() => void handleExecute(false)}>
                Execute local tool
              </button>
            </div>
          </div>

          <div className="panel">
            <h3>Preview OpenAI Responses payload</h3>
            <label>
              Objective
              <textarea value={objective} onChange={(event) => setObjective(event.target.value)} />
            </label>
            <label>
              Remote MCP connectors
              <select
                multiple
                value={selectedConnectorKeys}
                onChange={(event) =>
                  setSelectedConnectorKeys(
                    Array.from(event.target.selectedOptions).map((option) => option.value),
                  )
                }
              >
                {catalog.mcp_connectors.map((connector) => (
                  <option key={connector.key} value={connector.key}>
                    {connector.label}
                  </option>
                ))}
              </select>
            </label>
            <button
              className="sample-button"
              type="button"
              disabled={isRunning}
              onClick={() => void handlePreviewResponsesPayload()}
            >
              Preview Responses API payload
            </button>
          </div>

          <div className="panel">
            <h3>Execution policy</h3>
            <ul className="bullet-list">
              {catalog.execution_policy.map((policy) => (
                <li key={policy}>{policy}</li>
              ))}
            </ul>
          </div>
        </>
      ) : null}

      {result ? (
        <div className="panel">
          <h3>Tool execution result</h3>
          <p>
            {result.execution_id} • {result.tool_name} • {result.status}
          </p>
          <pre className="sample-result">{JSON.stringify(result, null, 2)}</pre>
        </div>
      ) : null}

      {responsesPreview ? (
        <div className="panel">
          <h3>Responses API payload preview</h3>
          <p>
            {responsesPreview.run_id} • {responsesPreview.status} •{" "}
            {responsesPreview.selected_tool_keys.length} tool(s)
          </p>
          <pre className="sample-result">{JSON.stringify(responsesPreview.responses_payload, null, 2)}</pre>
        </div>
      ) : null}

      {documentationReview ? (
        <div className="panel">
          <h3>Documentation review preview</h3>
          <p>
            {documentationReview.review_id} • {documentationReview.dataset_id} •{" "}
            {documentationReview.findings.length} finding(s)
          </p>
          <pre className="sample-result">{JSON.stringify(documentationReview, null, 2)}</pre>
        </div>
      ) : null}
    </section>
  );
}
