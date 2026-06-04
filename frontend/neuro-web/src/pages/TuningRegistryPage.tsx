import { useEffect, useState } from "react";

import {
  fetchTuningRegistryRecords,
  fetchTuningRegistrySummary,
  promoteTuningRegistryRecord,
  reviewTuningRegistryRecord,
  updateTuningRegistryRecord,
  type TuningEvalSet,
  type TuningPromotionDecision,
  type TuningRegistryRecord,
  type TuningRegistryRecordRequest,
  type TuningRegistrySourceFlow,
  type TuningRegistrySummary,
  type TuningRegistryType,
  type TuningReviewerStatus,
} from "../lib/api";

const tuningTypes: TuningRegistryType[] = [
  "tool-orchestration",
  "documentation-review",
  "confidence-calibration",
  "weak-label",
  "entity-resolution",
  "prompt-policy",
  "rag-retrieval",
  "eval-driven",
  "safety-guardrail",
  "cost-latency",
];

const sourceFlows: TuningRegistrySourceFlow[] = [
  "openai-toolbox",
  "semantic-preparation",
  "agent-orchestration",
  "clinical-service",
  "platform",
];

const reviewerStatuses: TuningReviewerStatus[] = [
  "not_started",
  "ready_for_review",
  "approved",
  "changes_requested",
  "rejected",
];

const promotionDecisions: TuningPromotionDecision[] = [
  "not_requested",
  "blocked",
  "approved_for_shadow",
  "promoted",
  "rolled_back",
];

interface TuningRegistryFormState {
  name: string;
  tuningType: TuningRegistryType;
  owner: string;
  datasetId: string;
  sourceFlow: TuningRegistrySourceFlow;
  target: string;
  modelOrToolConfigText: string;
  thresholdsText: string;
  evalSetText: string;
  reviewerStatus: TuningReviewerStatus;
  promotionDecision: TuningPromotionDecision;
  safetyGatesText: string;
  evidenceText: string;
  notes: string;
}

function formatStatus(value: string) {
  return value.replace(/_/g, " ").replace(/-/g, " ");
}

function toTextList(items: string[]) {
  return items.join("\n");
}

function fromTextList(value: string) {
  return value
    .split("\n")
    .map((item) => item.trim())
    .filter((item) => item.length > 0);
}

function recordToForm(record: TuningRegistryRecord): TuningRegistryFormState {
  return {
    name: record.name,
    tuningType: record.tuning_type,
    owner: record.owner,
    datasetId: record.dataset_id,
    sourceFlow: record.source_flow,
    target: record.target,
    modelOrToolConfigText: JSON.stringify(record.model_or_tool_config, null, 2),
    thresholdsText: JSON.stringify(record.thresholds, null, 2),
    evalSetText: JSON.stringify(record.eval_set, null, 2),
    reviewerStatus: record.reviewer_status,
    promotionDecision: record.promotion_decision,
    safetyGatesText: toTextList(record.safety_gates),
    evidenceText: toTextList(record.evidence),
    notes: record.notes ?? "",
  };
}

function formToRequest(form: TuningRegistryFormState): TuningRegistryRecordRequest {
  return {
    name: form.name,
    tuning_type: form.tuningType,
    owner: form.owner,
    dataset_id: form.datasetId,
    source_flow: form.sourceFlow,
    target: form.target,
    model_or_tool_config: JSON.parse(form.modelOrToolConfigText) as Record<string, unknown>,
    thresholds: JSON.parse(form.thresholdsText) as Record<string, number>,
    eval_set: JSON.parse(form.evalSetText) as TuningEvalSet,
    reviewer_status: form.reviewerStatus,
    promotion_decision: form.promotionDecision,
    safety_gates: fromTextList(form.safetyGatesText),
    evidence: fromTextList(form.evidenceText),
    notes: form.notes.trim().length > 0 ? form.notes : null,
  };
}

export function TuningRegistryPage() {
  const [records, setRecords] = useState<TuningRegistryRecord[]>([]);
  const [summary, setSummary] = useState<TuningRegistrySummary | null>(null);
  const [selectedRecordId, setSelectedRecordId] = useState<string | null>(null);
  const [form, setForm] = useState<TuningRegistryFormState | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [recordPayload, summaryPayload] = await Promise.all([
          fetchTuningRegistryRecords(),
          fetchTuningRegistrySummary(),
        ]);
        if (cancelled) return;
        setRecords(recordPayload);
        setSummary(summaryPayload);
        const firstRecord = recordPayload[0] ?? null;
        setSelectedRecordId(firstRecord?.record_id ?? null);
        setForm(firstRecord ? recordToForm(firstRecord) : null);
        setError(null);
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : "Unable to load tuning registry.");
        }
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  async function refreshSummary() {
    const nextSummary = await fetchTuningRegistrySummary();
    setSummary(nextSummary);
  }

  function handleSelect(record: TuningRegistryRecord) {
    setSelectedRecordId(record.record_id);
    setForm(recordToForm(record));
    setError(null);
  }

  function replaceRecord(updatedRecord: TuningRegistryRecord) {
    setRecords((current) =>
      current.map((record) => (record.record_id === updatedRecord.record_id ? updatedRecord : record)),
    );
    setSelectedRecordId(updatedRecord.record_id);
    setForm(recordToForm(updatedRecord));
  }

  async function handleSave() {
    if (!selectedRecordId || !form) return;
    setIsSaving(true);
    setError(null);
    try {
      const updatedRecord = await updateTuningRegistryRecord(selectedRecordId, formToRequest(form));
      replaceRecord(updatedRecord);
      await refreshSummary();
    } catch (saveError) {
      setError(
        saveError instanceof Error
          ? saveError.message
          : "Unable to save tuning registry record. Check the JSON fields.",
      );
    } finally {
      setIsSaving(false);
    }
  }

  async function handleReview(reviewerStatus: TuningReviewerStatus) {
    if (!selectedRecordId) return;
    setIsSaving(true);
    setError(null);
    try {
      const updatedRecord = await reviewTuningRegistryRecord(selectedRecordId, reviewerStatus);
      replaceRecord(updatedRecord);
      await refreshSummary();
    } catch (reviewError) {
      setError(reviewError instanceof Error ? reviewError.message : "Unable to update reviewer status.");
    } finally {
      setIsSaving(false);
    }
  }

  async function handlePromotion(promotionDecision: TuningPromotionDecision) {
    if (!selectedRecordId) return;
    setIsSaving(true);
    setError(null);
    try {
      const updatedRecord = await promoteTuningRegistryRecord(selectedRecordId, promotionDecision);
      replaceRecord(updatedRecord);
      await refreshSummary();
    } catch (promotionError) {
      setError(promotionError instanceof Error ? promotionError.message : "Unable to update promotion decision.");
    } finally {
      setIsSaving(false);
    }
  }

  const selectedRecord = records.find((record) => record.record_id === selectedRecordId) ?? null;

  return (
    <section className="page">
      <header className="page-header">
        <p className="eyebrow">AI Tuning</p>
        <h2>Tuning Registry</h2>
        <p>
          Governed tuning records for ToolBox tool routing, documentation review, semantic classification,
          weak labeling, eval gates, thresholds, and promotion decisions.
        </p>
      </header>

      {error ? (
        <div className="error-banner" role="alert">
          {error}
        </div>
      ) : null}

      {summary ? (
        <div className="stats-grid">
          <article className="stat-card">
            <span>{summary.total_records}</span>
            <p>Total records</p>
          </article>
          <article className="stat-card">
            <span>{summary.review_queue_count}</span>
            <p>Review queue</p>
          </article>
          <article className="stat-card">
            <span>{summary.blocked_count}</span>
            <p>Blocked decisions</p>
          </article>
        </div>
      ) : null}

      <div className="panel">
        <h3>Registry entries</h3>
        <div className="sample-grid">
          {records.map((record) => (
            <article className="sample-card" key={record.record_id}>
              <h4>{record.name}</h4>
              <p>{record.target}</p>
              <small>
                {formatStatus(record.tuning_type)} • {record.owner} • {record.dataset_id}
              </small>
              <p className="safety-note">
                {formatStatus(record.reviewer_status)} • {formatStatus(record.promotion_decision)}
              </p>
              <button className="sample-button" type="button" onClick={() => handleSelect(record)}>
                Edit record
              </button>
            </article>
          ))}
        </div>
      </div>

      {form && selectedRecord ? (
        <div className="panel">
          <div className="title-row">
            <div>
              <h3>Edit registry entry</h3>
              <p>
                {selectedRecord.record_id} • updated {new Date(selectedRecord.updated_at).toLocaleString()}
              </p>
            </div>
          </div>

          <div className="summary-grid">
            <label>
              Name
              <input value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} />
            </label>
            <label>
              Owner
              <input value={form.owner} onChange={(event) => setForm({ ...form, owner: event.target.value })} />
            </label>
            <label>
              Tuning type
              <select
                value={form.tuningType}
                onChange={(event) =>
                  setForm({ ...form, tuningType: event.target.value as TuningRegistryType })
                }
              >
                {tuningTypes.map((tuningType) => (
                  <option key={tuningType} value={tuningType}>
                    {formatStatus(tuningType)}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Source flow
              <select
                value={form.sourceFlow}
                onChange={(event) =>
                  setForm({ ...form, sourceFlow: event.target.value as TuningRegistrySourceFlow })
                }
              >
                {sourceFlows.map((sourceFlow) => (
                  <option key={sourceFlow} value={sourceFlow}>
                    {formatStatus(sourceFlow)}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Dataset
              <input
                value={form.datasetId}
                onChange={(event) => setForm({ ...form, datasetId: event.target.value })}
              />
            </label>
            <label>
              Reviewer status
              <select
                value={form.reviewerStatus}
                onChange={(event) =>
                  setForm({ ...form, reviewerStatus: event.target.value as TuningReviewerStatus })
                }
              >
                {reviewerStatuses.map((status) => (
                  <option key={status} value={status}>
                    {formatStatus(status)}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Promotion decision
              <select
                value={form.promotionDecision}
                onChange={(event) =>
                  setForm({ ...form, promotionDecision: event.target.value as TuningPromotionDecision })
                }
              >
                {promotionDecisions.map((decision) => (
                  <option key={decision} value={decision}>
                    {formatStatus(decision)}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <label>
            Target
            <textarea value={form.target} onChange={(event) => setForm({ ...form, target: event.target.value })} />
          </label>
          <label>
            Model or tool config
            <textarea
              value={form.modelOrToolConfigText}
              onChange={(event) => setForm({ ...form, modelOrToolConfigText: event.target.value })}
            />
          </label>
          <label>
            Thresholds
            <textarea
              value={form.thresholdsText}
              onChange={(event) => setForm({ ...form, thresholdsText: event.target.value })}
            />
          </label>
          <label>
            Eval set
            <textarea
              value={form.evalSetText}
              onChange={(event) => setForm({ ...form, evalSetText: event.target.value })}
            />
          </label>
          <div className="summary-grid">
            <label>
              Safety gates
              <textarea
                value={form.safetyGatesText}
                onChange={(event) => setForm({ ...form, safetyGatesText: event.target.value })}
              />
            </label>
            <label>
              Evidence
              <textarea
                value={form.evidenceText}
                onChange={(event) => setForm({ ...form, evidenceText: event.target.value })}
              />
            </label>
          </div>
          <label>
            Notes
            <textarea value={form.notes} onChange={(event) => setForm({ ...form, notes: event.target.value })} />
          </label>

          <div className="button-row">
            <button className="sample-button" type="button" disabled={isSaving} onClick={() => void handleSave()}>
              Save registry entry
            </button>
            <button
              className="sample-button"
              type="button"
              disabled={isSaving}
              onClick={() => void handleReview("approved")}
            >
              Approve review
            </button>
            <button
              className="sample-button"
              type="button"
              disabled={isSaving}
              onClick={() => void handleReview("changes_requested")}
            >
              Request changes
            </button>
            <button
              className="sample-button"
              type="button"
              disabled={isSaving}
              onClick={() => void handlePromotion("approved_for_shadow")}
            >
              Approve shadow
            </button>
          </div>
        </div>
      ) : null}
    </section>
  );
}
