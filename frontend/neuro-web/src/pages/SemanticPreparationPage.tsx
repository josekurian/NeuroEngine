import { useEffect, useState } from "react";

import {
  createSemanticPreparationRun,
  createSemanticIntakeJob,
  createSemanticClassificationReport,
  createSemanticEntityResolutionReport,
  createSemanticLabelingReport,
  createSemanticProfilingReport,
  fetchSemanticCanonicalBundle,
  fetchSemanticIntakeJobs,
  fetchSemanticIntakeReadiness,
  fetchSemanticClassificationReports,
  fetchSemanticEntityResolutionReports,
  fetchSemanticLabelingReports,
  fetchSemanticPreparationActivities,
  fetchSemanticPreparationDatasets,
  fetchSemanticPreparationRuns,
  fetchSemanticProfilingReports,
  fetchSemanticEntitySummary,
  fetchSemanticRunAudit,
  previewSemanticPreparationRun,
  type SemanticCanonicalBundle,
  type SemanticClassificationReport,
  type SemanticEntityResolutionReport,
  type SemanticIntakeJob,
  type SemanticIntakeReadiness,
  type SemanticLabelingReport,
  type SemanticPreparationActivity,
  type SemanticPreparationDataset,
  type SemanticEntitySummary,
  type SemanticPreparationRun,
  type SemanticPreparationRunPreview,
  type SemanticProfilingReport,
  type SemanticRunAuditEvent,
  verifySemanticPreparationInput,
  verifySemanticPreparationOutput,
  reviewSemanticIntakeJob,
} from "../lib/api";

export function SemanticPreparationPage() {
  const [datasets, setDatasets] = useState<SemanticPreparationDataset[]>([]);
  const [activities, setActivities] = useState<SemanticPreparationActivity[]>([]);
  const [runs, setRuns] = useState<SemanticPreparationRun[]>([]);
  const [intakeJobs, setIntakeJobs] = useState<SemanticIntakeJob[]>([]);
  const [profilingReports, setProfilingReports] = useState<SemanticProfilingReport[]>([]);
  const [classificationReports, setClassificationReports] = useState<SemanticClassificationReport[]>([]);
  const [entityResolutionReports, setEntityResolutionReports] = useState<SemanticEntityResolutionReport[]>([]);
  const [labelingReports, setLabelingReports] = useState<SemanticLabelingReport[]>([]);
  const [selectedReadiness, setSelectedReadiness] = useState<SemanticIntakeReadiness | null>(null);
  const [selectedSummary, setSelectedSummary] = useState<SemanticEntitySummary | null>(null);
  const [selectedBundle, setSelectedBundle] = useState<SemanticCanonicalBundle | null>(null);
  const [selectedAudit, setSelectedAudit] = useState<SemanticRunAuditEvent[] | null>(null);
  const [selectedPreview, setSelectedPreview] = useState<SemanticPreparationRunPreview | null>(null);
  const [loadingDatasetId, setLoadingDatasetId] = useState<string | null>(null);
  const [reviewingAction, setReviewingAction] = useState<string | null>(null);
  const [selectedActivities, setSelectedActivities] = useState<Record<string, string[]>>({});
  const [skippedActivities, setSkippedActivities] = useState<Record<string, Record<string, string>>>({});
  const [operationError, setOperationError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const [
          datasetPayload,
          activityPayload,
          runPayload,
          intakePayload,
          profilingPayload,
          classificationPayload,
          entityResolutionPayload,
          labelingPayload,
        ] = await Promise.all([
          fetchSemanticPreparationDatasets(),
          fetchSemanticPreparationActivities(),
          fetchSemanticPreparationRuns(),
          fetchSemanticIntakeJobs(),
          fetchSemanticProfilingReports(),
          fetchSemanticClassificationReports(),
          fetchSemanticEntityResolutionReports(),
          fetchSemanticLabelingReports(),
        ]);
        if (!cancelled) {
          setDatasets(datasetPayload);
          setActivities(activityPayload);
          setSelectedActivities((current) => {
            const next = { ...current };
            for (const dataset of datasetPayload) {
              if (!next[dataset.id]) {
                next[dataset.id] = dataset.available_activities;
              }
            }
            return next;
          });
          setRuns(runPayload);
          setIntakeJobs(intakePayload);
          setProfilingReports(profilingPayload);
          setClassificationReports(classificationPayload);
          setEntityResolutionReports(entityResolutionPayload);
          setLabelingReports(labelingPayload);
          setOperationError(null);
        }
      } catch (error) {
        if (!cancelled) {
          setDatasets([]);
          setActivities([]);
          setRuns([]);
          setIntakeJobs([]);
          setProfilingReports([]);
          setClassificationReports([]);
          setEntityResolutionReports([]);
          setLabelingReports([]);
          setOperationError(error instanceof Error ? error.message : "Unable to load semantic preparation data.");
        }
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, []);

  async function handleCreateRun(datasetId: string) {
    setLoadingDatasetId(datasetId);
    setOperationError(null);
    try {
      const { selected, skips } = buildRunConfiguration(datasetId);
      const run = await createSemanticPreparationRun(datasetId, selected, skips);
      setRuns((current) => [run, ...current]);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to create pipeline run.");
    } finally {
      setLoadingDatasetId(null);
    }
  }

  function buildRunConfiguration(datasetId: string) {
    const skips = Object.fromEntries(
      Object.entries(skippedActivities[datasetId] ?? {}).map(([activityKey, reason]) => [
        activityKey,
        reason.trim(),
      ]),
    );
    return {
      selected: selectedActivities[datasetId] ?? null,
      skips,
    };
  }

  async function handlePreviewRun(datasetId: string) {
    setLoadingDatasetId(datasetId);
    setOperationError(null);
    try {
      const { selected, skips } = buildRunConfiguration(datasetId);
      const preview = await previewSemanticPreparationRun(datasetId, selected, skips);
      setSelectedPreview(preview);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to preview pipeline run.");
    } finally {
      setLoadingDatasetId(null);
    }
  }

  async function handleInspectReadiness(datasetId: string) {
    setLoadingDatasetId(datasetId);
    setOperationError(null);
    try {
      const readiness = await fetchSemanticIntakeReadiness(datasetId);
      setSelectedReadiness(readiness);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to inspect intake readiness.");
    } finally {
      setLoadingDatasetId(null);
    }
  }

  async function handleCreateIntakeJob(dataset: SemanticPreparationDataset) {
    setLoadingDatasetId(dataset.id);
    setOperationError(null);
    try {
      const job = await createSemanticIntakeJob(dataset.id, dataset.sources?.[0]?.key);
      setIntakeJobs((current) => [job, ...current]);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to create intake job.");
    } finally {
      setLoadingDatasetId(null);
    }
  }

  async function handleReviewIntakeJob(
    intakeId: string,
    decision: "approved" | "rejected" | "changes_requested",
  ) {
    const actionKey = `${intakeId}:intake:${decision}`;
    setReviewingAction(actionKey);
    setOperationError(null);
    try {
      const updatedJob = await reviewSemanticIntakeJob(intakeId, decision);
      setIntakeJobs((current) => current.map((job) => (job.intake_id === intakeId ? updatedJob : job)));
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to submit intake review.");
    } finally {
      setReviewingAction(null);
    }
  }

  async function handleCreateProfilingReport(datasetId: string) {
    setLoadingDatasetId(datasetId);
    setOperationError(null);
    try {
      const report = await createSemanticProfilingReport(datasetId);
      setProfilingReports((current) => [report, ...current]);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to create profiling report.");
    } finally {
      setLoadingDatasetId(null);
    }
  }

  async function handleCreateClassificationReport(datasetId: string) {
    setLoadingDatasetId(datasetId);
    setOperationError(null);
    try {
      const report = await createSemanticClassificationReport(datasetId);
      setClassificationReports((current) => [report, ...current]);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to create classification report.");
    } finally {
      setLoadingDatasetId(null);
    }
  }

  async function handleCreateEntityResolutionReport(datasetId: string) {
    setLoadingDatasetId(datasetId);
    setOperationError(null);
    try {
      const report = await createSemanticEntityResolutionReport(datasetId);
      setEntityResolutionReports((current) => [report, ...current]);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to create entity resolution report.");
    } finally {
      setLoadingDatasetId(null);
    }
  }

  async function handleCreateLabelingReport(datasetId: string) {
    setLoadingDatasetId(datasetId);
    setOperationError(null);
    try {
      const report = await createSemanticLabelingReport(datasetId);
      setLabelingReports((current) => [report, ...current]);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to create labeling report.");
    } finally {
      setLoadingDatasetId(null);
    }
  }

  function handleActivitySelectionToggle(datasetId: string, activityKey: string, checked: boolean) {
    const dataset = datasets.find((item) => item.id === datasetId);
    const availableKeys = new Set(dataset?.available_activities ?? []);
    const activityMap = new Map(activities.map((activity) => [activity.key, activity]));
    const collectDependencies = (key: string, collected = new Set<string>()) => {
      const activity = activityMap.get(key);
      if (!activity) {
        return collected;
      }
      for (const dependency of activity.depends_on) {
        if (availableKeys.has(dependency) && !collected.has(dependency)) {
          collected.add(dependency);
          collectDependencies(dependency, collected);
        }
      }
      return collected;
    };
    const collectDependents = (key: string, collected = new Set<string>()) => {
      for (const activity of activities) {
        if (!availableKeys.has(activity.key) || !activity.depends_on.includes(key) || collected.has(activity.key)) {
          continue;
        }
        collected.add(activity.key);
        collectDependents(activity.key, collected);
      }
      return collected;
    };
    const orderByDataset = (keys: Iterable<string>) => {
      const keySet = new Set(keys);
      return (dataset?.available_activities ?? []).filter((key) => keySet.has(key));
    };
    let removedKeys = new Set<string>();
    setSelectedActivities((current) => {
      const currentSelection = current[datasetId] ?? [];
      let nextSelection: string[];
      if (checked) {
        nextSelection = orderByDataset([...currentSelection, ...collectDependencies(activityKey), activityKey]);
      } else {
        removedKeys = new Set([activityKey, ...collectDependents(activityKey)]);
        nextSelection = currentSelection.filter((key) => !removedKeys.has(key));
      }
      return { ...current, [datasetId]: nextSelection };
    });
    if (!checked) {
      setSkippedActivities((current) => {
        const datasetSkips = { ...(current[datasetId] ?? {}) };
        for (const key of removedKeys) {
          delete datasetSkips[key];
        }
        return { ...current, [datasetId]: datasetSkips };
      });
    }
  }

  function handleSkipToggle(datasetId: string, activityKey: string, checked: boolean) {
    setSkippedActivities((current) => {
      const datasetSkips = { ...(current[datasetId] ?? {}) };
      if (checked) {
        datasetSkips[activityKey] = "";
      } else {
        delete datasetSkips[activityKey];
      }
      return { ...current, [datasetId]: datasetSkips };
    });
  }

  function handleSkipReasonChange(datasetId: string, activityKey: string, reason: string) {
    setSkippedActivities((current) => ({
      ...current,
      [datasetId]: {
        ...(current[datasetId] ?? {}),
        [activityKey]: reason,
      },
    }));
  }

  function hasIncompleteSkipReason(datasetId: string) {
    return Object.values(skippedActivities[datasetId] ?? {}).some((reason) => reason.trim().length === 0);
  }

  function isActivitySkipped(datasetId: string, activityKey: string) {
    return Object.prototype.hasOwnProperty.call(skippedActivities[datasetId] ?? {}, activityKey);
  }

  function isActivitySelected(datasetId: string, activityKey: string) {
    return (selectedActivities[datasetId] ?? []).includes(activityKey);
  }

  async function handleInspectDataset(datasetId: string) {
    setOperationError(null);
    try {
      const summary = await fetchSemanticEntitySummary(datasetId);
      setSelectedSummary(summary);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to inspect dataset entities.");
    }
  }

  async function handleInspectRun(runId: string) {
    setOperationError(null);
    try {
      const bundle = await fetchSemanticCanonicalBundle(runId);
      setSelectedBundle(bundle);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to load canonical bundle.");
    }
  }

  async function handleInspectAudit(runId: string) {
    setOperationError(null);
    try {
      const audit = await fetchSemanticRunAudit(runId);
      setSelectedAudit(audit);
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to load run audit trail.");
    }
  }

  async function handleVerifyInput(
    runId: string,
    activityKey: string,
    decision: "approved" | "rejected" | "changes_requested",
  ) {
    const actionKey = `${runId}:${activityKey}:input:${decision}`;
    setReviewingAction(actionKey);
    setOperationError(null);
    try {
      const updatedRun = await verifySemanticPreparationInput(runId, activityKey, decision);
      setRuns((current) => current.map((run) => (run.run_id === runId ? updatedRun : run)));
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to submit input review.");
    } finally {
      setReviewingAction(null);
    }
  }

  async function handleVerifyOutput(
    runId: string,
    activityKey: string,
    decision: "approved" | "rejected" | "changes_requested",
  ) {
    const actionKey = `${runId}:${activityKey}:output:${decision}`;
    setReviewingAction(actionKey);
    setOperationError(null);
    try {
      const updatedRun = await verifySemanticPreparationOutput(runId, activityKey, decision);
      setRuns((current) => current.map((run) => (run.run_id === runId ? updatedRun : run)));
    } catch (error) {
      setOperationError(error instanceof Error ? error.message : "Unable to submit output review.");
    } finally {
      setReviewingAction(null);
    }
  }

  function renderReviewSummary(
    label: string,
    review:
      | {
          reviewer_id: string;
          decision: "approved" | "rejected" | "changes_requested";
          notes?: string | null;
        }
      | null
      | undefined,
  ) {
    if (!review) {
      return <p>{label}: pending</p>;
    }
    return (
      <p>
        {label}: {review.decision} by {review.reviewer_id}
        {review.notes ? ` • ${review.notes}` : ""}
      </p>
    );
  }

  return (
    <section className="page">
      <header className="page-header">
        <p className="eyebrow">Phase 1</p>
        <h2>Semantic Preparation Pipeline</h2>
        <p>
          Public healthcare dataset registry, selectable preparation activities, and human verification checkpoints
          before analysis.
        </p>
      </header>

      {operationError ? (
        <div className="error-banner" role="alert">
          {operationError}
        </div>
      ) : null}

      <div className="panel">
        <h3>Registered datasets</h3>
        <div className="sample-grid">
          {datasets.map((dataset) => (
            <article className="sample-card" key={dataset.id}>
              <h4>{dataset.name}</h4>
              <p>{dataset.description}</p>
              <small>
                {dataset.domain} • {dataset.available_activities.length} activities
              </small>
              {dataset.access_notes ? <p>{dataset.access_notes}</p> : null}
              {dataset.data_modalities?.length ? (
                <p>
                  <strong>Modalities:</strong> {dataset.data_modalities.slice(0, 5).join(", ")}
                </p>
              ) : null}
              {dataset.insight_goals?.length ? (
                <ul className="bullet-list">
                  {dataset.insight_goals.slice(0, 3).map((goal) => (
                    <li key={goal}>{goal}</li>
                  ))}
                </ul>
              ) : null}
              {dataset.preparation_focus?.length ? (
                <p>
                  <strong>Preparation focus:</strong> {dataset.preparation_focus.slice(0, 3).join("; ")}
                </p>
              ) : null}
              {dataset.sources?.length ? (
                <div className="tab-row">
                  {dataset.sources.map((source) => (
                    <a
                      className="sample-button"
                      href={source.download_url}
                      key={source.key}
                      rel="noreferrer"
                      target="_blank"
                    >
                      {source.label}
                    </a>
                  ))}
                </div>
              ) : null}
              <div className="activity-skip-list">
                {activities
                  .filter((activity) => dataset.available_activities.includes(activity.key))
                  .map((activity) => (
                    <div className="activity-skip-item" key={activity.key}>
                      <label className="activity-skip-option">
                        <input
                          checked={isActivitySelected(dataset.id, activity.key)}
                          disabled={activity.required}
                          onChange={(event) =>
                            handleActivitySelectionToggle(dataset.id, activity.key, event.target.checked)
                          }
                          type="checkbox"
                        />
                        <span>
                          {activity.label}
                          {activity.required ? " (required)" : ""}
                        </span>
                      </label>
                      {isActivitySelected(dataset.id, activity.key) && !activity.required ? (
                        <label className="activity-skip-option">
                          <input
                            checked={isActivitySkipped(dataset.id, activity.key)}
                            onChange={(event) => handleSkipToggle(dataset.id, activity.key, event.target.checked)}
                            type="checkbox"
                          />
                          <span>Skip with reason</span>
                        </label>
                      ) : null}
                      {isActivitySkipped(dataset.id, activity.key) ? (
                        <input
                          aria-label={`Skip reason for ${activity.label}`}
                          className="activity-skip-reason"
                          onChange={(event) => handleSkipReasonChange(dataset.id, activity.key, event.target.value)}
                          placeholder="Reason for skipping this activity"
                          type="text"
                          value={skippedActivities[dataset.id]?.[activity.key] ?? ""}
                        />
                      ) : null}
                    </div>
                  ))}
              </div>
              <button
                className="sample-button"
                disabled={loadingDatasetId === dataset.id || hasIncompleteSkipReason(dataset.id)}
                onClick={() => void handleCreateRun(dataset.id)}
                type="button"
              >
                {loadingDatasetId === dataset.id ? "Creating..." : "Create run"}
              </button>
              <button
                className="sample-button"
                disabled={loadingDatasetId === dataset.id || hasIncompleteSkipReason(dataset.id)}
                onClick={() => void handlePreviewRun(dataset.id)}
                type="button"
              >
                Preview run
              </button>
              <button className="sample-button" onClick={() => void handleInspectDataset(dataset.id)} type="button">
                Inspect entities
              </button>
              <button
                className="sample-button"
                disabled={loadingDatasetId === dataset.id}
                onClick={() => void handleInspectReadiness(dataset.id)}
                type="button"
              >
                Inspect intake readiness
              </button>
              <button
                className="sample-button"
                disabled={loadingDatasetId === dataset.id}
                onClick={() => void handleCreateIntakeJob(dataset)}
                type="button"
              >
                Create intake job
              </button>
              <button
                className="sample-button"
                disabled={loadingDatasetId === dataset.id}
                onClick={() => void handleCreateProfilingReport(dataset.id)}
                type="button"
              >
                Generate profile report
              </button>
              <button
                className="sample-button"
                disabled={loadingDatasetId === dataset.id}
                onClick={() => void handleCreateClassificationReport(dataset.id)}
                type="button"
              >
                Generate classification report
              </button>
              <button
                className="sample-button"
                disabled={loadingDatasetId === dataset.id}
                onClick={() => void handleCreateEntityResolutionReport(dataset.id)}
                type="button"
              >
                Generate entity resolution report
              </button>
              <button
                className="sample-button"
                disabled={loadingDatasetId === dataset.id}
                onClick={() => void handleCreateLabelingReport(dataset.id)}
                type="button"
              >
                Generate labeling report
              </button>
            </article>
          ))}
        </div>
      </div>

      {selectedReadiness ? (
        <div className="panel">
          <h3>Intake readiness</h3>
          <p>
            {selectedReadiness.dataset_id} • {selectedReadiness.readiness_status} •{" "}
            {selectedReadiness.source_count} source(s)
          </p>
          <p>Formats: {selectedReadiness.expected_formats.join(", ")}</p>
          <ul className="bullet-list">
            {selectedReadiness.required_controls.map((control) => (
              <li key={control}>{control}</li>
            ))}
          </ul>
          {selectedReadiness.warnings.length ? (
            <ul className="bullet-list">
              {selectedReadiness.warnings.map((warning) => (
                <li key={warning}>{warning}</li>
              ))}
            </ul>
          ) : null}
        </div>
      ) : null}

      {intakeJobs.length ? (
        <div className="panel">
          <h3>Dataset intake jobs</h3>
          <div className="step-list">
            {intakeJobs.map((job) => (
              <article className="sample-card" key={job.intake_id}>
                <h4>{job.dataset_id}</h4>
                <p>
                  {job.intake_id} • {job.status}
                </p>
                <p>{job.intended_use}</p>
                <small>
                  {job.source_key} • {job.expected_format ?? "format pending"} • {job.local_landing_zone ?? "landing zone pending"}
                </small>
                <ul className="bullet-list">
                  {job.expected_artifacts.map((artifact) => (
                    <li key={artifact}>{artifact}</li>
                  ))}
                </ul>
                <div className="tab-row">
                  <button
                    className="sample-button"
                    disabled={reviewingAction === `${job.intake_id}:intake:approved`}
                    onClick={() => void handleReviewIntakeJob(job.intake_id, "approved")}
                    type="button"
                  >
                    Approve intake
                  </button>
                  <button
                    className="sample-button"
                    disabled={reviewingAction === `${job.intake_id}:intake:changes_requested`}
                    onClick={() => void handleReviewIntakeJob(job.intake_id, "changes_requested")}
                    type="button"
                  >
                    Request intake changes
                  </button>
                  <button
                    className="sample-button"
                    disabled={reviewingAction === `${job.intake_id}:intake:rejected`}
                    onClick={() => void handleReviewIntakeJob(job.intake_id, "rejected")}
                    type="button"
                  >
                    Reject intake
                  </button>
                </div>
              </article>
            ))}
          </div>
        </div>
      ) : null}

      {profilingReports.length ? (
        <div className="panel">
          <h3>Dataset profile and quality reports</h3>
          <div className="step-list">
            {profilingReports.map((report) => (
              <article className="sample-card" key={report.profile_id}>
                <h4>{report.dataset_id}</h4>
                <p>
                  {report.profile_id} • quality score {Math.round(report.quality_score * 100)}%
                </p>
                <small>
                  {report.sample_record_count} sample record(s) • human review{" "}
                  {report.human_review_required ? "required" : "not required"}
                </small>
                {report.entity_summary ? (
                  <p>
                    Entities: {report.entity_summary.patient_count} patient(s),{" "}
                    {report.entity_summary.encounter_count} encounter(s),{" "}
                    {report.entity_summary.observation_count} observation(s)
                  </p>
                ) : null}
                <ul className="bullet-list">
                  {report.findings.map((finding) => (
                    <li key={`${report.profile_id}:${finding.dimension}:${finding.message}`}>
                      {finding.severity} • {finding.dimension}: {finding.message} Action:{" "}
                      {finding.recommended_action}
                    </li>
                  ))}
                </ul>
                <p>
                  <strong>Next actions:</strong> {report.next_actions.join(" ")}
                </p>
              </article>
            ))}
          </div>
        </div>
      ) : null}

      {classificationReports.length ? (
        <div className="panel">
          <h3>Semantic classification reports</h3>
          <div className="step-list">
            {classificationReports.map((report) => (
              <article className="sample-card" key={report.classification_id}>
                <h4>{report.dataset_id}</h4>
                <p>
                  {report.classification_id} • {report.mapping_count} mapping(s) •{" "}
                  {report.review_required_count} require review
                </p>
                <small>
                  {report.high_confidence_count} auto-mapped • human review{" "}
                  {report.human_review_required ? "required" : "not required"}
                </small>
                <ul className="bullet-list">
                  {report.mappings.map((mapping) => (
                    <li key={`${report.classification_id}:${mapping.source_system}:${mapping.source_code}`}>
                      {mapping.status} • {mapping.source_system}:{mapping.source_code} →{" "}
                      {mapping.canonical_code} ({Math.round(mapping.confidence * 100)}%).{" "}
                      {mapping.reviewer_action}
                    </li>
                  ))}
                </ul>
                {report.ontology_optimization_candidates.length ? (
                  <p>
                    <strong>Ontology candidates:</strong>{" "}
                    {report.ontology_optimization_candidates
                      .map((candidate) => `${candidate.priority} ${candidate.alias}`)
                      .join(", ")}
                  </p>
                ) : null}
                <p>
                  <strong>Next actions:</strong> {report.recommended_next_steps.join(" ")}
                </p>
              </article>
            ))}
          </div>
        </div>
      ) : null}

      {entityResolutionReports.length ? (
        <div className="panel">
          <h3>Entity resolution and harmonization reports</h3>
          <div className="step-list">
            {entityResolutionReports.map((report) => (
              <article className="sample-card" key={report.resolution_id}>
                <h4>{report.dataset_id}</h4>
                <p>
                  {report.resolution_id} • {report.bundle_readiness_status} •{" "}
                  {report.resolved_observation_count} observation(s)
                </p>
                <small>
                  Patients: {report.source_patient_count} source → {report.canonical_patient_count} canonical •
                  Encounters: {report.source_encounter_count} source → {report.canonical_encounter_count} canonical
                </small>
                <ul className="bullet-list">
                  {report.linkage_groups.map((group) => (
                    <li key={`${report.resolution_id}:${group.canonical_id}`}>
                      {group.status} • {group.canonical_id} links {group.source_ids.join(", ")} (
                      {Math.round(group.confidence * 100)}%). {group.reviewer_action}
                    </li>
                  ))}
                </ul>
                {report.harmonization_findings.length ? (
                  <ul className="bullet-list">
                    {report.harmonization_findings.map((finding) => (
                      <li key={`${report.resolution_id}:${finding.dimension}:${finding.message}`}>
                        {finding.severity} • {finding.dimension}: {finding.message} Action:{" "}
                        {finding.recommended_action}
                      </li>
                    ))}
                  </ul>
                ) : null}
                <p>
                  <strong>Next actions:</strong> {report.recommended_next_steps.join(" ")}
                </p>
              </article>
            ))}
          </div>
        </div>
      ) : null}

      {labelingReports.length ? (
        <div className="panel">
          <h3>Weak labeling and adjudication reports</h3>
          <div className="step-list">
            {labelingReports.map((report) => (
              <article className="sample-card" key={report.labeling_id}>
                <h4>{report.dataset_id}</h4>
                <p>
                  {report.labeling_id} • {report.label_count} label(s) •{" "}
                  {report.adjudication_required_count} require adjudication
                </p>
                <small>
                  {report.auto_labeled_count} auto-labeled • {report.label_set_version} • human review{" "}
                  {report.human_review_required ? "required" : "not required"}
                </small>
                <ul className="bullet-list">
                  {report.labels.map((label) => (
                    <li key={`${report.labeling_id}:${label.label_id}`}>
                      {label.status} • {label.label_name}={label.label_value} for {label.patient_key} (
                      {Math.round(label.confidence * 100)}%). {label.reviewer_action}
                    </li>
                  ))}
                </ul>
                {report.adjudication_queue.length ? (
                  <p>
                    <strong>Adjudication queue:</strong>{" "}
                    {report.adjudication_queue
                      .map((item) => `${item.priority} ${item.label_id}: ${item.reason}`)
                      .join("; ")}
                  </p>
                ) : null}
                <p>
                  <strong>Next actions:</strong> {report.recommended_next_steps.join(" ")}
                </p>
              </article>
            ))}
          </div>
        </div>
      ) : null}

      {selectedSummary ? (
        <div className="panel">
          <h3>Entity analysis</h3>
          <div className="summary-grid">
            <article>
              <h3>Patients</h3>
              <p>{selectedSummary.patient_count}</p>
            </article>
            <article>
              <h3>Encounters</h3>
              <p>{selectedSummary.encounter_count}</p>
            </article>
            <article>
              <h3>Observations</h3>
              <p>{selectedSummary.observation_count}</p>
            </article>
            <article>
              <h3>Code systems</h3>
              <p>{selectedSummary.code_systems.join(", ")}</p>
            </article>
          </div>
        </div>
      ) : null}

      {selectedPreview ? (
        <div className="panel">
          <h3>Run preview</h3>
          <p>{selectedPreview.diagnostics?.bundle_lock_reason ?? "Preview diagnostics unavailable."}</p>
          <div className="step-list">
            {selectedPreview.activities.map((activity) => (
              <article className="sample-card" key={activity.key}>
                <h4>{activity.label}</h4>
                <p>{activity.skipped ? `Skipped: ${activity.skip_reason}` : activity.status}</p>
                {activity.depends_on?.length ? <p>Depends on: {activity.depends_on.join(", ")}</p> : null}
                {activity.diagnostics?.blockers.length ? (
                  <ul className="bullet-list">
                    {activity.diagnostics.blockers.map((blocker) => (
                      <li key={blocker}>{blocker}</li>
                    ))}
                  </ul>
                ) : null}
                {activity.diagnostics?.remediation_hints.length ? (
                  <ul className="bullet-list">
                    {activity.diagnostics.remediation_hints.map((hint) => (
                      <li key={hint}>{hint}</li>
                    ))}
                  </ul>
                ) : null}
              </article>
            ))}
          </div>
        </div>
      ) : null}

      <div className="panel">
        <h3>Recent pipeline runs</h3>
        <div className="step-list">
          {runs.map((run) => (
            <article className="step-card" key={run.run_id}>
              <h4>{run.dataset_id}</h4>
              <p>{run.run_id}</p>
              <small>
                {run.activities.filter((activity) => activity.skipped).length} skipped • {run.activities.length} total
              </small>
              <p>{run.diagnostics?.bundle_lock_reason ?? "Run diagnostics unavailable."}</p>
              {run.diagnostics?.policy_violations.length ? (
                <ul className="bullet-list">
                  {run.diagnostics.policy_violations.map((violation) => (
                    <li key={violation}>{violation}</li>
                  ))}
                </ul>
              ) : null}
              <div className="step-list">
                {run.activities.map((activity) => (
                  <article className="sample-card" key={activity.key}>
                    <h4>{activity.label}</h4>
                    <p>{activity.status}</p>
                    {activity.depends_on?.length ? (
                      <p>Depends on: {activity.depends_on.join(", ")}</p>
                    ) : (
                      <p>Depends on: none</p>
                    )}
                    {activity.diagnostics?.blockers.length ? (
                      <ul className="bullet-list">
                        {activity.diagnostics.blockers.map((blocker) => (
                          <li key={blocker}>{blocker}</li>
                        ))}
                      </ul>
                    ) : (
                      <p>No active dependency blockers.</p>
                    )}
                    {activity.diagnostics?.remediation_hints.length ? (
                      <ul className="bullet-list">
                        {activity.diagnostics.remediation_hints.map((hint) => (
                          <li key={hint}>{hint}</li>
                        ))}
                      </ul>
                    ) : null}
                    {renderReviewSummary("Input review", activity.input_verification)}
                    {renderReviewSummary("Output review", activity.output_verification)}
                    <div className="tab-row">
                      <button
                        className="sample-button"
                        disabled={
                          reviewingAction === `${run.run_id}:${activity.key}:input:approved` ||
                          activity.diagnostics?.can_review_input === false
                        }
                        onClick={() => void handleVerifyInput(run.run_id, activity.key, "approved")}
                        type="button"
                      >
                        Approve input
                      </button>
                      <button
                        className="sample-button"
                        disabled={
                          reviewingAction === `${run.run_id}:${activity.key}:input:changes_requested` ||
                          activity.diagnostics?.can_review_input === false
                        }
                        onClick={() => void handleVerifyInput(run.run_id, activity.key, "changes_requested")}
                        type="button"
                      >
                        Request input changes
                      </button>
                      <button
                        className="sample-button"
                        disabled={
                          reviewingAction === `${run.run_id}:${activity.key}:input:rejected` ||
                          activity.diagnostics?.can_review_input === false
                        }
                        onClick={() => void handleVerifyInput(run.run_id, activity.key, "rejected")}
                        type="button"
                      >
                        Reject input
                      </button>
                    </div>
                    <div className="tab-row">
                      <button
                        className="sample-button"
                        disabled={
                          reviewingAction === `${run.run_id}:${activity.key}:output:approved` ||
                          activity.diagnostics?.can_review_output === false
                        }
                        onClick={() => void handleVerifyOutput(run.run_id, activity.key, "approved")}
                        type="button"
                      >
                        Approve output
                      </button>
                      <button
                        className="sample-button"
                        disabled={
                          reviewingAction === `${run.run_id}:${activity.key}:output:changes_requested` ||
                          activity.diagnostics?.can_review_output === false
                        }
                        onClick={() => void handleVerifyOutput(run.run_id, activity.key, "changes_requested")}
                        type="button"
                      >
                        Request output changes
                      </button>
                      <button
                        className="sample-button"
                        disabled={
                          reviewingAction === `${run.run_id}:${activity.key}:output:rejected` ||
                          activity.diagnostics?.can_review_output === false
                        }
                        onClick={() => void handleVerifyOutput(run.run_id, activity.key, "rejected")}
                        type="button"
                      >
                        Reject output
                      </button>
                    </div>
                  </article>
                ))}
              </div>
              <button className="sample-button" onClick={() => void handleInspectRun(run.run_id)} type="button">
                View canonical bundle
              </button>
              <button className="sample-button" onClick={() => void handleInspectAudit(run.run_id)} type="button">
                View audit trail
              </button>
            </article>
          ))}
        </div>
      </div>

      {selectedAudit ? (
        <div className="panel">
          <h3>Run audit trail</h3>
          <div className="step-list">
            {selectedAudit.map((event) => (
              <article className="sample-card" key={event.event_id}>
                <h4>{event.event_type}</h4>
                <p>{event.summary}</p>
                <small>
                  {event.actor_id} • {new Date(event.occurred_at).toLocaleString()}
                </small>
                {event.decision ? <p>Decision: {event.decision}</p> : null}
                {event.notes ? <p>{event.notes}</p> : null}
              </article>
            ))}
          </div>
        </div>
      ) : null}

      {selectedBundle ? (
        <div className="panel">
          <h3>Canonical bundle preview</h3>
          <pre className="sample-result">{JSON.stringify(selectedBundle, null, 2)}</pre>
        </div>
      ) : null}
    </section>
  );
}
