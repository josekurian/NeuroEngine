import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { SemanticPreparationPage } from "../pages/SemanticPreparationPage";

const fetchMock = vi.fn();

describe("SemanticPreparationPage", () => {
  beforeEach(() => {
    fetchMock.mockReset();
    fetchMock.mockImplementation((input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.includes("/api/data-preparation/activities")) {
          return Promise.resolve(
            new Response(
              JSON.stringify([
                {
                  key: "dataset-registration",
                  label: "Dataset registration",
                  required: true,
                  depends_on: [],
                  input_artifacts: [],
                  output_artifacts: [],
                },
                {
                  key: "quality-checks",
                  label: "Data quality checks",
                  required: false,
                  depends_on: ["dataset-registration"],
                  input_artifacts: [],
                  output_artifacts: [],
                },
                {
                  key: "deidentification",
                  label: "De-identification or masking",
                  required: false,
                  depends_on: ["quality-checks"],
                  input_artifacts: [],
                  output_artifacts: [],
                },
                {
                  key: "entity-resolution",
                  label: "Entity resolution",
                  required: false,
                  depends_on: ["dataset-registration"],
                  input_artifacts: [],
                  output_artifacts: [],
                },
              ]),
            ),
          );
        }
        if (url.includes("/api/data-preparation/datasets")) {
          if (url.includes("/entity-summary")) {
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  patient_count: 1,
                  encounter_count: 1,
                  observation_count: 2,
                  code_systems: ["LOINC"],
                  canonical_concepts: ["LOINC:8480-6"],
                }),
              ),
            );
          }
          if (url.includes("/intake-readiness")) {
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  dataset_id: "mimic-iv-demo",
                  source_count: 1,
                  access_modes: ["credentialed-download"],
                  expected_formats: ["CSV"],
                  readiness_status: "ready_for_intake_review",
                  required_controls: ["Confirm dataset license and intended-use compatibility."],
                  warnings: ["Credentialed sources must not be fetched until access training and approvals are complete."],
                  recommended_next_steps: ["Create an intake job for the chosen public source."],
                }),
              ),
            );
          }
          return Promise.resolve(
            new Response(
              JSON.stringify([
                {
                  id: "mimic-iv-demo",
                  name: "MIMIC-IV Demo",
                  domain: "critical-care",
                  description: "Seeded critical care dataset",
                  tags: ["ehr", "research"],
                  access_notes: "Requires PhysioNet credentialing before full download.",
                  data_modalities: ["EHR tables", "ICU observations"],
                  insight_goals: ["Critical-care cohort discovery", "Clinical event normalization"],
                  preparation_focus: ["Schema fingerprinting", "LOINC and ICD harmonization"],
                  ai_experiment_areas: ["clinical summarization"],
                  sources: [
                    {
                      key: "physionet",
                      label: "PhysioNet MIMIC-IV Demo",
                      category: "public-research",
                      access_mode: "credentialed-download",
                      download_url: "https://physionet.org/content/mimic-iv-demo/1.0/",
                      license_type: "physionet-credentialed",
                      format: "CSV",
                    },
                  ],
                  available_activities: ["dataset-registration", "quality-checks", "deidentification", "entity-resolution"],
                },
              ]),
            ),
          );
        }
        if (url.includes("/api/data-preparation/intake/jobs")) {
          if (init?.method === "POST" && url.includes("/review")) {
            const requestBody = JSON.parse(String(init?.body ?? "{}"));
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  intake_id: "intake-123",
                  dataset_id: "mimic-iv-demo",
                  source_key: "physionet",
                  requested_by: "platform-operator",
                  intended_use: "public healthcare AI experimentation",
                  local_landing_zone: "local://neuroengine/public-healthcare/mimic-iv-demo",
                  status: requestBody.decision,
                  created_at: "2026-05-30T00:00:00Z",
                  source_url: "https://physionet.org/content/mimic-iv-demo/1.0/",
                  expected_format: "CSV",
                  required_controls: ["Confirm dataset license and intended-use compatibility."],
                  warnings: [],
                  expected_artifacts: ["source access approval", "retrieval manifest"],
                  reviewer_id: "frontend-reviewer",
                  reviewer_notes: "ok",
                }),
              ),
            );
          }
          if (init?.method === "POST") {
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  intake_id: "intake-123",
                  dataset_id: "mimic-iv-demo",
                  source_key: "physionet",
                  requested_by: "platform-operator",
                  intended_use: "public healthcare AI experimentation",
                  local_landing_zone: "local://neuroengine/public-healthcare/mimic-iv-demo",
                  status: "ready_for_review",
                  created_at: "2026-05-30T00:00:00Z",
                  source_url: "https://physionet.org/content/mimic-iv-demo/1.0/",
                  expected_format: "CSV",
                  required_controls: ["Confirm dataset license and intended-use compatibility."],
                  warnings: [],
                  expected_artifacts: ["source access approval", "retrieval manifest"],
                  reviewer_id: null,
                  reviewer_notes: null,
                }),
              ),
            );
          }
          return Promise.resolve(new Response(JSON.stringify([])));
        }
        if (url.includes("/api/data-preparation/profiling/reports")) {
          if (init?.method === "POST") {
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  profile_id: "profile-123",
                  dataset_id: "mimic-iv-demo",
                  requested_by: "platform-operator",
                  created_at: "2026-05-30T00:00:00Z",
                  modality_summary: ["EHR tables", "ICU observations"],
                  source_summary: ["PhysioNet MIMIC-IV Demo: credentialed-download, CSV"],
                  sample_record_count: 2,
                  entity_summary: {
                    patient_count: 1,
                    encounter_count: 1,
                    observation_count: 2,
                    code_systems: ["LOINC"],
                    canonical_concepts: ["LOINC:8867-4"],
                  },
                  quality_score: 0.74,
                  findings: [
                    {
                      severity: "high",
                      dimension: "access-control",
                      message: "Dataset includes credentialed-download sources.",
                      recommended_action: "Verify access training before ingestion.",
                    },
                  ],
                  recommended_pipeline: ["dataset-registration", "connector-ingest", "schema-profiling"],
                  human_review_required: true,
                  next_actions: ["Review all high and medium findings before semantic classification."],
                }),
              ),
            );
          }
          return Promise.resolve(new Response(JSON.stringify([])));
        }
        if (url.includes("/api/data-preparation/classification/reports")) {
          if (init?.method === "POST") {
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  classification_id: "classify-123",
                  dataset_id: "mimic-iv-demo",
                  requested_by: "platform-operator",
                  created_at: "2026-05-30T00:00:00Z",
                  mapping_count: 2,
                  high_confidence_count: 1,
                  review_required_count: 1,
                  mappings: [
                    {
                      source_system: "LOINC",
                      source_code: "8867-4",
                      source_display: "Heart rate",
                      canonical_code: "LOINC:8867-4",
                      canonical_display: "Heart rate",
                      confidence: 0.97,
                      status: "auto_mapped",
                      evidence: ["Source record mimic-obs-001"],
                      reviewer_action: "Approve mapping for downstream harmonization.",
                    },
                    {
                      source_system: "LOCAL",
                      source_code: "SpO2_local",
                      source_display: "Pulse oxygen saturation",
                      canonical_code: "LOINC:59408-5",
                      canonical_display: "Oxygen saturation in Arterial blood by Pulse oximetry",
                      confidence: 0.86,
                      status: "review_required",
                      evidence: ["Source record mimic-obs-002"],
                      reviewer_action: "Review local alias, confirm canonical target, and update ontology pack.",
                    },
                  ],
                  ontology_optimization_candidates: [
                    {
                      alias: "SpO2_local",
                      proposed_canonical_code: "LOINC:59408-5",
                      proposed_canonical_display: "Oxygen saturation in Arterial blood by Pulse oximetry",
                      priority: "high",
                      rationale: "Local code requires reviewer confirmation.",
                    },
                  ],
                  recommended_next_steps: ["Human-review all review_required mappings and ontology optimization candidates."],
                  human_review_required: true,
                }),
              ),
            );
          }
          return Promise.resolve(new Response(JSON.stringify([])));
        }
        if (url.includes("/api/data-preparation/entity-resolution/reports")) {
          if (init?.method === "POST") {
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  resolution_id: "resolve-123",
                  dataset_id: "mimic-iv-demo",
                  requested_by: "platform-operator",
                  created_at: "2026-05-30T00:00:00Z",
                  source_patient_count: 2,
                  canonical_patient_count: 1,
                  source_encounter_count: 1,
                  canonical_encounter_count: 1,
                  resolved_observation_count: 2,
                  linkage_groups: [
                    {
                      entity_type: "patient",
                      canonical_id: "patient:pt-1001",
                      source_ids: ["pt-1001-A", "pt-1001-B"],
                      confidence: 0.91,
                      status: "review_required",
                      evidence: ["Encounter overlap: enc-9001"],
                      reviewer_action: "Review source identifiers and encounter overlap before harmonization.",
                    },
                  ],
                  harmonization_findings: [
                    {
                      severity: "medium",
                      dimension: "identifier-stability",
                      message: "patient:pt-1001 links multiple source identifiers: pt-1001-A, pt-1001-B.",
                      recommended_action: "Human-review the linkage evidence before approving entity-resolution output.",
                    },
                  ],
                  canonical_preview: [],
                  bundle_readiness_status: "review_required",
                  recommended_next_steps: ["Review all identifier-stability and unit-harmonization findings."],
                  human_review_required: true,
                }),
              ),
            );
          }
          return Promise.resolve(new Response(JSON.stringify([])));
        }
        if (url.includes("/api/data-preparation/labeling/reports")) {
          if (init?.method === "POST") {
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  labeling_id: "labels-123",
                  dataset_id: "mimic-iv-demo",
                  requested_by: "platform-operator",
                  created_at: "2026-05-30T00:00:00Z",
                  label_count: 2,
                  auto_labeled_count: 1,
                  adjudication_required_count: 1,
                  labels: [
                    {
                      label_id: "label-mimic-iv-demo-001",
                      patient_key: "patient:pt-1001",
                      encounter_key: "mimic-iv-demo:enc-9001",
                      label_name: "vital_state",
                      label_value: "normal_heart_rate",
                      confidence: 0.94,
                      status: "auto_labeled",
                      evidence: ["Canonical concept LOINC:8867-4: Heart rate"],
                      reviewer_action: "Approve label for gold-set promotion.",
                    },
                    {
                      label_id: "label-mimic-iv-demo-002",
                      patient_key: "patient:pt-1001",
                      encounter_key: "mimic-iv-demo:enc-9001",
                      label_name: "oxygenation_state",
                      label_value: "normal_spo2",
                      confidence: 0.82,
                      status: "adjudication_required",
                      evidence: ["Canonical concept LOINC:59408-5"],
                      reviewer_action: "Adjudicate label evidence before gold-set promotion.",
                    },
                  ],
                  adjudication_queue: [
                    {
                      label_id: "label-mimic-iv-demo-002",
                      priority: "high",
                      reason: "label depends on local-code semantic mapping",
                      recommended_action: "Review source evidence before approving label.",
                    },
                  ],
                  label_set_version: "mimic-iv-demo-weak-labels-v1",
                  recommended_next_steps: ["Human-review all adjudication_required labels before gold-set promotion."],
                  human_review_required: true,
                }),
              ),
            );
          }
          return Promise.resolve(new Response(JSON.stringify([])));
        }
        if (url.includes("/api/data-preparation/runs") && init?.method === "POST") {
          if (url.includes("/preview")) {
            const requestBody = JSON.parse(String(init?.body ?? "{}"));
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  dataset_id: requestBody.dataset_id,
                  requested_by: "platform-operator",
                  diagnostics: {
                    bundle_ready: false,
                    bundle_lock_reason: "Locked because required activity entity-resolution is missing.",
                    policy_violations: [],
                    remediation_hints: ["Create a run that includes entity-resolution."],
                  },
                  activities: [
                    {
                      key: "dataset-registration",
                      label: "Dataset registration",
                      status: "ready_for_input_review",
                      skipped: false,
                      skip_reason: null,
                      depends_on: [],
                      diagnostics: {
                        blockers: ["Input review is pending."],
                        remediation_hints: ["Approve input for Dataset registration before output review."],
                        can_review_input: true,
                        can_review_output: false,
                      },
                    },
                    {
                      key: "quality-checks",
                      label: "Data quality checks",
                      status: "ready_for_input_review",
                      skipped: false,
                      skip_reason: null,
                      depends_on: ["dataset-registration"],
                      diagnostics: {
                        blockers: ["Dependency output pending review: Dataset registration"],
                        remediation_hints: ["Approve the output for Dataset registration before reviewing Data quality checks."],
                        can_review_input: false,
                        can_review_output: false,
                      },
                    },
                  ],
                }),
              ),
            );
          }
          if (url.includes("/verify-input")) {
            const requestBody = JSON.parse(String(init?.body ?? "{}"));
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  run_id: "spr-123",
                  dataset_id: "mimic-iv-demo",
                  requested_by: "platform-operator",
                  created_at: "2026-05-28T00:00:00Z",
                  diagnostics: {
                    bundle_ready: false,
                    bundle_lock_reason: "Locked until Entity resolution output is approved.",
                    policy_violations: [],
                    remediation_hints: ["Complete input and output review for Entity resolution."],
                  },
                activities: [
                  {
                    key: "dataset-registration",
                    label: "Dataset registration",
                    status: requestBody.decision === "approved" ? "input_verified" : requestBody.decision === "rejected" ? "input_rejected" : "input_changes_requested",
                    skipped: false,
                    skip_reason: null,
                    depends_on: [],
                    diagnostics: { blockers: requestBody.decision === "approved" ? [] : ["Input review is not approved."], remediation_hints: [], can_review_input: true, can_review_output: requestBody.decision === "approved" },
                    input_verification: { reviewer_id: "frontend-reviewer", decision: requestBody.decision, notes: "ok" },
                  },
                  {
                    key: "entity-resolution",
                    label: "Entity resolution",
                    status: "ready_for_input_review",
                    skipped: false,
                    skip_reason: null,
                    depends_on: ["dataset-registration"],
                    diagnostics: { blockers: ["Dependency output pending review: Dataset registration"], remediation_hints: ["Approve the output for Dataset registration before reviewing Entity resolution."], can_review_input: false, can_review_output: false },
                  },
                  {
                    key: "harmonization",
                    label: "Harmonization",
                    status: "ready_for_input_review",
                    skipped: false,
                    skip_reason: null,
                    depends_on: ["entity-resolution"],
                    diagnostics: { blockers: ["Dependency output pending review: Entity resolution"], remediation_hints: ["Approve the output for Entity resolution before reviewing Harmonization."], can_review_input: false, can_review_output: false },
                  },
                ],
              }),
              ),
            );
          }
          if (url.includes("/verify-output")) {
            const requestBody = JSON.parse(String(init?.body ?? "{}"));
            return Promise.resolve(
              new Response(
                JSON.stringify({
                  run_id: "spr-123",
                  dataset_id: "mimic-iv-demo",
                  requested_by: "platform-operator",
                  created_at: "2026-05-28T00:00:00Z",
                  diagnostics: {
                    bundle_ready: false,
                    bundle_lock_reason: "Locked until Entity resolution output is approved.",
                    policy_violations: [],
                    remediation_hints: ["Complete input and output review for Entity resolution."],
                  },
                activities: [
                  {
                    key: "dataset-registration",
                    label: "Dataset registration",
                    status: requestBody.decision === "approved" ? "output_verified" : requestBody.decision === "rejected" ? "output_rejected" : "output_changes_requested",
                    skipped: false,
                    skip_reason: null,
                    depends_on: [],
                    diagnostics: { blockers: [], remediation_hints: [], can_review_input: true, can_review_output: true },
                    input_verification: { reviewer_id: "frontend-reviewer", decision: "approved", notes: "ok" },
                    output_verification: { reviewer_id: "frontend-reviewer", decision: requestBody.decision, notes: "ok" },
                  },
                  {
                    key: "entity-resolution",
                    label: "Entity resolution",
                    status: "ready_for_input_review",
                    skipped: false,
                    skip_reason: null,
                    depends_on: ["dataset-registration"],
                    diagnostics: { blockers: requestBody.decision === "approved" ? [] : ["Dependency output not approved: Dataset registration"], remediation_hints: [], can_review_input: requestBody.decision === "approved", can_review_output: false },
                  },
                  {
                    key: "harmonization",
                    label: "Harmonization",
                    status: "ready_for_input_review",
                    skipped: false,
                    skip_reason: null,
                    depends_on: ["entity-resolution"],
                    diagnostics: { blockers: ["Dependency output pending review: Entity resolution"], remediation_hints: ["Approve the output for Entity resolution before reviewing Harmonization."], can_review_input: false, can_review_output: false },
                  },
                ],
              }),
              ),
            );
          }
          const createBody = JSON.parse(String(init?.body ?? "{}"));
          if (createBody.skipped_activities?.deidentification === "force-error") {
            return Promise.resolve(
              new Response(JSON.stringify({ detail: "skip reason rejected by backend" }), {
                status: 400,
                statusText: "Bad Request",
              }),
            );
          }
          return Promise.resolve(
            new Response(
              JSON.stringify({
                run_id: "spr-123",
                dataset_id: "mimic-iv-demo",
                requested_by: "platform-operator",
                created_at: "2026-05-28T00:00:00Z",
                diagnostics: {
                  bundle_ready: false,
                  bundle_lock_reason: "Locked until Entity resolution output is approved.",
                  policy_violations: [],
                  remediation_hints: ["Complete input and output review for Entity resolution."],
                },
                activities: [
                  { key: "dataset-registration", label: "Dataset registration", status: "ready_for_input_review", skipped: false, skip_reason: null, depends_on: [], diagnostics: { blockers: ["Input review is pending."], remediation_hints: ["Approve input for Dataset registration before output review."], can_review_input: true, can_review_output: false } },
                  { key: "entity-resolution", label: "Entity resolution", status: "ready_for_input_review", skipped: false, skip_reason: null, depends_on: ["dataset-registration"], diagnostics: { blockers: ["Dependency output pending review: Dataset registration"], remediation_hints: ["Approve the output for Dataset registration before reviewing Entity resolution."], can_review_input: false, can_review_output: false } },
                  { key: "harmonization", label: "Harmonization", status: "ready_for_input_review", skipped: false, skip_reason: null, depends_on: ["entity-resolution"], diagnostics: { blockers: ["Dependency output pending review: Entity resolution"], remediation_hints: ["Approve the output for Entity resolution before reviewing Harmonization."], can_review_input: false, can_review_output: false } },
                ],
              }),
            ),
          );
        }
        if (url.includes("/api/data-preparation/runs/") && url.includes("/audit")) {
          return Promise.resolve(
            new Response(
              JSON.stringify([
                {
                  event_id: "spr-123:created",
                  run_id: "spr-123",
                  activity_key: null,
                  activity_label: null,
                  event_type: "run_created",
                  actor_id: "platform-operator",
                  occurred_at: "2026-05-28T00:00:00Z",
                  decision: null,
                  notes: null,
                  summary: "Pipeline run created for dataset mimic-iv-demo.",
                },
                {
                  event_id: "spr-123:bundle:locked",
                  run_id: "spr-123",
                  activity_key: null,
                  activity_label: null,
                  event_type: "bundle_status",
                  actor_id: "semantic-preparation",
                  occurred_at: "2026-05-28T00:00:00Z",
                  decision: null,
                  notes: null,
                  summary: "Locked until Entity resolution output is approved.",
                },
              ]),
            ),
          );
        }
        if (url.includes("/api/data-preparation/runs/") && url.includes("/canonical-bundle")) {
          return Promise.resolve(
            new Response(
              JSON.stringify({
                run_id: "spr-123",
                dataset_id: "mimic-iv-demo",
                entity_summary: {
                  patient_count: 1,
                  encounter_count: 1,
                  observation_count: 2,
                  code_systems: ["LOINC"],
                  canonical_concepts: ["LOINC:8867-4"],
                },
                observations: [],
              }),
            ),
          );
        }
        if (url.includes("/api/data-preparation/runs")) {
          return Promise.resolve(new Response(JSON.stringify([])));
        }
        return Promise.reject(new Error(`Unhandled fetch: ${url}`));
      });
    vi.stubGlobal("fetch", fetchMock);
  });

  it("renders seeded datasets and recent runs", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Create run").click();
    });

    expect(screen.getByText("Registered datasets")).toBeInTheDocument();
    expect(screen.getByText("Recent pipeline runs")).toBeInTheDocument();
    expect(screen.getByText("Inspect entities")).toBeInTheDocument();
    expect(screen.getByText("Dataset registration (required)")).toBeInTheDocument();
    expect(screen.getByText("Critical-care cohort discovery")).toBeInTheDocument();
    expect(screen.getByText("PhysioNet MIMIC-IV Demo")).toHaveAttribute(
      "href",
      "https://physionet.org/content/mimic-iv-demo/1.0/",
    );
    await waitFor(() => {
      expect(screen.getByText("Locked until Entity resolution output is approved.")).toBeInTheDocument();
      expect(screen.getByText("Dependency output pending review: Dataset registration")).toBeInTheDocument();
    });
  });

  it("creates a configured run with selected skip activities", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("De-identification or masking")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getAllByLabelText("Skip with reason")[1].click();
    });

    expect(screen.getByText("Create run")).toBeDisabled();

    fireEvent.change(screen.getByLabelText("Skip reason for De-identification or masking"), {
      target: { value: "Source already de-identified by data steward" },
    });

    await act(async () => {
      screen.getByText("Create run").click();
    });

    await waitFor(() => {
      const createCall = fetchMock.mock.calls.find(
        ([input, init]) => String(input).includes("/api/data-preparation/runs") && init?.method === "POST",
      );
      expect(createCall).toBeTruthy();
      expect(JSON.parse(String(createCall?.[1]?.body))).toEqual({
        dataset_id: "mimic-iv-demo",
        selected_activities: ["dataset-registration", "quality-checks", "deidentification", "entity-resolution"],
        skipped_activities: {
          deidentification: "Source already de-identified by data steward",
        },
      });
    });
  });

  it("creates a partial run with deselected optional activities", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("Entity resolution")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByLabelText("Entity resolution").click();
    });

    await act(async () => {
      screen.getByText("Create run").click();
    });

    await waitFor(() => {
      const createCall = fetchMock.mock.calls.find(
        ([input, init]) => String(input).includes("/api/data-preparation/runs") && init?.method === "POST",
      );
      expect(JSON.parse(String(createCall?.[1]?.body))).toEqual({
        dataset_id: "mimic-iv-demo",
        selected_activities: ["dataset-registration", "quality-checks", "deidentification"],
        skipped_activities: {},
      });
    });
  });

  it("removes dependent activities when a prerequisite is deselected", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("Data quality checks")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByLabelText("Data quality checks").click();
    });

    await act(async () => {
      screen.getByText("Create run").click();
    });

    await waitFor(() => {
      const createCall = fetchMock.mock.calls.find(
        ([input, init]) => String(input).includes("/api/data-preparation/runs") && init?.method === "POST",
      );
      expect(JSON.parse(String(createCall?.[1]?.body))).toEqual({
        dataset_id: "mimic-iv-demo",
        selected_activities: ["dataset-registration", "entity-resolution"],
        skipped_activities: {},
      });
    });
  });

  it("previews a configured run without creating it", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Preview run").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Run preview")).toBeInTheDocument();
      expect(screen.getByText("Locked because required activity entity-resolution is missing.")).toBeInTheDocument();
      expect(screen.getByText("Dependency output pending review: Dataset registration")).toBeInTheDocument();
      expect(screen.getByText("Approve the output for Dataset registration before reviewing Data quality checks.")).toBeInTheDocument();
      const previewCall = fetchMock.mock.calls.find(
        ([input, init]) => String(input).includes("/api/data-preparation/runs/preview") && init?.method === "POST",
      );
      expect(previewCall).toBeTruthy();
      expect(JSON.parse(String(previewCall?.[1]?.body))).toEqual({
        dataset_id: "mimic-iv-demo",
        selected_activities: ["dataset-registration", "quality-checks", "deidentification", "entity-resolution"],
        skipped_activities: {},
      });
    });
  });

  it("creates and reviews dataset intake jobs", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Inspect intake readiness").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Intake readiness")).toBeInTheDocument();
      expect(screen.getByText("Confirm dataset license and intended-use compatibility.")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Create intake job").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Dataset intake jobs")).toBeInTheDocument();
      expect(screen.getByText("intake-123 • ready_for_review")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Approve intake").click();
    });

    await waitFor(() => {
      expect(screen.getByText("intake-123 • approved")).toBeInTheDocument();
    });
  });

  it("generates dataset profile and quality reports", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Generate profile report").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Dataset profile and quality reports")).toBeInTheDocument();
      expect(screen.getByText("profile-123 • quality score 74%")).toBeInTheDocument();
      expect(screen.getByText(/access-control: Dataset includes credentialed-download sources/)).toBeInTheDocument();
    });
  });

  it("generates semantic classification reports", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Generate classification report").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Semantic classification reports")).toBeInTheDocument();
      expect(screen.getByText("classify-123 • 2 mapping(s) • 1 require review")).toBeInTheDocument();
      expect(screen.getByText(/review_required • LOCAL:SpO2_local/)).toBeInTheDocument();
      expect(screen.getByText(/Ontology candidates:/)).toBeInTheDocument();
    });
  });

  it("generates entity resolution and harmonization reports", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Generate entity resolution report").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Entity resolution and harmonization reports")).toBeInTheDocument();
      expect(screen.getByText("resolve-123 • review_required • 2 observation(s)")).toBeInTheDocument();
      expect(screen.getByText(/review_required • patient:pt-1001 links pt-1001-A, pt-1001-B/)).toBeInTheDocument();
      expect(screen.getByText(/identifier-stability: patient:pt-1001 links multiple source identifiers/)).toBeInTheDocument();
    });
  });

  it("generates weak labeling and adjudication reports", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Generate labeling report").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Weak labeling and adjudication reports")).toBeInTheDocument();
      expect(screen.getByText("labels-123 • 2 label(s) • 1 require adjudication")).toBeInTheDocument();
      expect(screen.getByText(/adjudication_required • oxygenation_state=normal_spo2/)).toBeInTheDocument();
      expect(screen.getByText(/Adjudication queue:/)).toBeInTheDocument();
    });
  });

  it("shows backend validation errors when run creation fails", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("De-identification or masking")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getAllByLabelText("Skip with reason")[1].click();
    });

    fireEvent.change(screen.getByLabelText("Skip reason for De-identification or masking"), {
      target: { value: "force-error" },
    });

    await act(async () => {
      screen.getByText("Create run").click();
    });

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent("skip reason rejected by backend");
    });
  });

  it("submits reviewer actions for pipeline activities", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Create run").click();
    });

    await waitFor(() => {
      expect(screen.getAllByText("Approve input").length).toBeGreaterThan(0);
    });

    await act(async () => {
      screen.getAllByText("Approve input")[0].click();
    });

    await waitFor(() => {
      expect(screen.getByText("input_verified")).toBeInTheDocument();
    });
  });

  it("shows reject and changes-requested reviewer paths", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Create run").click();
    });

    await waitFor(() => {
      expect(screen.getAllByText("Reject input").length).toBeGreaterThan(0);
    });

    await act(async () => {
      screen.getAllByText("Reject input")[0].click();
    });

    await waitFor(() => {
      expect(screen.getByText("input_rejected")).toBeInTheDocument();
      expect(screen.getByText("Input review: rejected by frontend-reviewer • ok")).toBeInTheDocument();
    });
  });

  it("loads run audit trail on demand", async () => {
    render(<SemanticPreparationPage />);

    await waitFor(() => {
      expect(screen.getByText("MIMIC-IV Demo")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("Create run").click();
    });

    await waitFor(() => {
      expect(screen.getByText("View audit trail")).toBeInTheDocument();
    });

    await act(async () => {
      screen.getByText("View audit trail").click();
    });

    await waitFor(() => {
      expect(screen.getByText("Run audit trail")).toBeInTheDocument();
      expect(screen.getByText("run_created")).toBeInTheDocument();
      expect(screen.getByText("Pipeline run created for dataset mimic-iv-demo.")).toBeInTheDocument();
    });
  });
});
