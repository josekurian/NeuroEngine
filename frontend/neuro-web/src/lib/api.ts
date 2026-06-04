import type { ClinicalServiceKey } from "../config/clinical-services";

const API_BASE = import.meta.env.VITE_GATEWAY_URL ?? "http://localhost:8052";

export interface GatewayCatalogEntry {
  key: ClinicalServiceKey;
  label: string;
  port: number;
  service_url: string;
  route: string;
  description: string;
  deployment_tier: string;
  api_interfaces: string[];
  mcp_servers: string[];
  development_capabilities: string[];
  testing_capabilities: string[];
  monitoring_capabilities: string[];
}

export interface LaneSummary {
  lane: string;
  services: Array<{
    service_key: string;
    service_name: string;
    capabilities: string[];
  }>;
}

export interface RuntimeSample {
  name: string;
  label: string;
  endpoint: string;
  method: string;
  payload: Record<string, unknown>;
}

export interface RuntimeSampleResult {
  service_key: string;
  sample_name: string;
  label: string;
  endpoint: string;
  result: Record<string, unknown>;
}

export interface WearableAdapterManifest {
  key: string;
  vendor: string;
  display_name: string;
  capabilities: Array<{ name: string; description: string }>;
  supported_signals: string[];
}

export interface WearableSample {
  vendor_key: string;
  label: string;
  payload: Record<string, unknown>;
}

export interface WearableSampleRunResult {
  service_key: string;
  vendor_key: string;
  label: string;
  normalized_record_count: number;
  ingest_result: Record<string, unknown>;
}

export interface RuntimePayload {
  catalog: GatewayCatalogEntry;
  health: { status: string; service: string; port: number };
  service_info: Record<string, unknown>;
  workspace: Record<string, unknown>;
  capabilities: Record<string, { lane: string; capabilities: string[]; status: string }>;
  testing_steps: Array<{
    key: string;
    name: string;
    objective: string;
    required_inputs: string[];
    success_criteria: string[];
  }>;
  monitoring_summary: {
    service_key: string;
    metrics?: Array<{ name: string; target: number; status: string }>;
    alerts?: string[];
  } | null;
}

export interface SemanticPreparationDataset {
  id: string;
  name: string;
  domain: string;
  description: string;
  sources?: Array<{
    key: string;
    label: string;
    category: string;
    access_mode: string;
    download_url: string;
    license_type: string;
    format?: string | null;
    notes?: string | null;
  }>;
  tags: string[];
  public_access?: boolean;
  access_notes?: string | null;
  data_modalities?: string[];
  insight_goals?: string[];
  preparation_focus?: string[];
  ai_experiment_areas?: string[];
  recommended_pipeline?: string[];
  available_activities: string[];
}

export interface AgentToolDefinition {
  key: string;
  label: string;
  tool_type: string;
  description: string;
  target: string;
  enabled_by_default: boolean;
  request_schema: Record<string, unknown>;
}

export interface AgentProfile {
  key: string;
  label: string;
  description: string;
  default_model: string;
  instructions: string;
  supported_tools: string[];
  recommended_workflows: string[];
}

export interface AgentCapabilityCatalog {
  agents: AgentProfile[];
  tools: AgentToolDefinition[];
  tuning_capabilities: TuningCapability[];
  hosted_tool_options: string[];
  cloud_expansion_targets: string[];
}

export interface AgentRunResult {
  run_id: string;
  agent_key: string;
  mode: "dry_run" | "execute";
  status: string;
  created_at: string;
  responses_payload: Record<string, unknown>;
  selected_tool_keys: string[];
  execution_notes: string[];
  output_text: string | null;
  raw_response: Record<string, unknown> | null;
}

export interface TuningCapability {
  key: string;
  label: string;
  category: "model" | "prompt" | "retrieval" | "tooling" | "evaluation" | "safety" | "data" | "operations";
  short_description: string;
  recommended_neuroengine_use: string;
  implementation_status: "planned" | "preview_ready" | "requires_external_platform";
  required_inputs: string[];
  safety_gates: string[];
  supported_agents: string[];
}

export interface TuningPlanResult {
  plan_id: string;
  status: string;
  created_at: string;
  dataset_id: string | null;
  target_agent_key: string | null;
  selected_tunings: TuningCapability[];
  ordered_steps: Array<Record<string, unknown>>;
  required_evidence: string[];
  safety_notes: string[];
  responses_payload_preview: Record<string, unknown>;
}

export type TuningRegistryType =
  | "tool-orchestration"
  | "documentation-review"
  | "confidence-calibration"
  | "weak-label"
  | "entity-resolution"
  | "prompt-policy"
  | "rag-retrieval"
  | "eval-driven"
  | "safety-guardrail"
  | "cost-latency";

export type TuningRegistrySourceFlow =
  | "openai-toolbox"
  | "semantic-preparation"
  | "agent-orchestration"
  | "clinical-service"
  | "platform";

export type TuningReviewerStatus =
  | "not_started"
  | "ready_for_review"
  | "approved"
  | "changes_requested"
  | "rejected";

export type TuningPromotionDecision =
  | "not_requested"
  | "blocked"
  | "approved_for_shadow"
  | "promoted"
  | "rolled_back";

export interface TuningEvalSet {
  eval_set_id: string;
  name: string;
  description: string;
  sample_count: number;
  metrics: Record<string, number>;
  required_pass_thresholds: Record<string, number>;
}

export interface TuningRegistryRecordRequest {
  name: string;
  tuning_type: TuningRegistryType;
  owner: string;
  dataset_id: string;
  source_flow: TuningRegistrySourceFlow;
  target: string;
  model_or_tool_config: Record<string, unknown>;
  thresholds: Record<string, number>;
  eval_set: TuningEvalSet;
  reviewer_status: TuningReviewerStatus;
  promotion_decision: TuningPromotionDecision;
  safety_gates: string[];
  evidence: string[];
  notes: string | null;
}

export interface TuningRegistryRecord extends TuningRegistryRecordRequest {
  record_id: string;
  reviewer_id: string | null;
  review_notes: string | null;
  reviewed_at: string | null;
  promotion_decided_by: string | null;
  promotion_notes: string | null;
  promotion_decided_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface TuningRegistrySummary {
  total_records: number;
  by_tuning_type: Record<string, number>;
  by_source_flow: Record<string, number>;
  by_reviewer_status: Record<string, number>;
  by_promotion_decision: Record<string, number>;
  review_queue_count: number;
  promotion_ready_count: number;
  blocked_count: number;
}

export interface OpenAIToolDefinition {
  key: string;
  label: string;
  category: string;
  description: string;
  safety_boundary: string;
  openai_tool: Record<string, unknown>;
  sample_arguments: Record<string, unknown>;
}

export interface OpenAIToolCatalog {
  service: string;
  port: number;
  tools: OpenAIToolDefinition[];
  mcp: Record<string, string>;
  mcp_connectors: RemoteMcpConnector[];
  hosted_openai_tools: string[];
  execution_policy: string[];
}

export interface RemoteMcpConnector {
  key: string;
  label: string;
  category: string;
  server_url: string;
  description: string;
  enabled: boolean;
  require_approval: "always" | "never";
  allowed_tools: string[];
  created_at: string;
  notes: string | null;
}

export interface OpenAIToolSample {
  tool_name: string;
  label: string;
  category: string;
  arguments: Record<string, unknown>;
}

export interface OpenAIToolExecutionResult {
  execution_id: string;
  tool_name: string;
  status: string;
  created_at: string;
  result: Record<string, unknown>;
  safety_notes: string[];
  openai_function_call: Record<string, unknown>;
}

export interface DocumentationArtifact {
  artifact_id: string;
  dataset_id: string;
  title: string;
  artifact_type: "license" | "data_dictionary" | "study_protocol" | "schema" | "readme";
  source_uri: string;
  summary: string;
  text_sample: string;
  vector_store_id: string | null;
  created_at: string;
}

export interface DocumentationReviewResult {
  review_id: string;
  dataset_id: string;
  status: string;
  created_at: string;
  reviewed_artifacts: DocumentationArtifact[];
  findings: Array<Record<string, unknown>>;
  recommended_actions: string[];
  human_review_required: boolean;
  responses_payload_preview: Record<string, unknown> | null;
}

export interface OpenAIToolResponsesRunResult {
  run_id: string;
  mode: "dry_run" | "execute";
  status: string;
  created_at: string;
  responses_payload: Record<string, unknown>;
  selected_tool_keys: string[];
  execution_notes: string[];
  output_text: string | null;
  raw_response: Record<string, unknown> | null;
}

export interface SemanticPreparationActivity {
  key: string;
  label: string;
  required: boolean;
  depends_on: string[];
  input_artifacts: string[];
  output_artifacts: string[];
}

export interface SemanticPreparationRun {
  run_id: string;
  dataset_id: string;
  requested_by: string;
  created_at: string;
  activities: Array<{
    key: string;
    label: string;
    status: string;
    skipped: boolean;
    skip_reason: string | null;
    depends_on?: string[];
    diagnostics?: {
      blockers: string[];
      remediation_hints: string[];
      can_review_input: boolean;
      can_review_output: boolean;
    };
    input_verification?: {
      reviewer_id: string;
      decision: "approved" | "rejected" | "changes_requested";
      notes?: string | null;
    } | null;
    output_verification?: {
      reviewer_id: string;
      decision: "approved" | "rejected" | "changes_requested";
      notes?: string | null;
    } | null;
  }>;
  diagnostics?: {
    bundle_ready: boolean;
    bundle_lock_reason: string;
    policy_violations: string[];
    remediation_hints: string[];
  };
}

export interface SemanticPreparationRunPreview {
  dataset_id: string;
  requested_by: string;
  activities: SemanticPreparationRun["activities"];
  diagnostics?: SemanticPreparationRun["diagnostics"];
}

export interface SemanticIntakeReadiness {
  dataset_id: string;
  source_count: number;
  access_modes: string[];
  expected_formats: string[];
  readiness_status: string;
  required_controls: string[];
  warnings: string[];
  recommended_next_steps: string[];
}

export interface SemanticIntakeJob {
  intake_id: string;
  dataset_id: string;
  source_key: string;
  requested_by: string;
  intended_use: string;
  local_landing_zone: string | null;
  status: "ready_for_review" | "approved" | "changes_requested" | "rejected";
  created_at: string;
  source_url: string;
  expected_format: string | null;
  required_controls: string[];
  warnings: string[];
  expected_artifacts: string[];
  reviewer_id: string | null;
  reviewer_notes: string | null;
}

export interface SemanticQualityFinding {
  severity: string;
  dimension: string;
  message: string;
  recommended_action: string;
}

export interface SemanticProfilingReport {
  profile_id: string;
  dataset_id: string;
  requested_by: string;
  created_at: string;
  modality_summary: string[];
  source_summary: string[];
  sample_record_count: number;
  entity_summary: SemanticEntitySummary | null;
  quality_score: number;
  findings: SemanticQualityFinding[];
  recommended_pipeline: string[];
  human_review_required: boolean;
  next_actions: string[];
}

export interface SemanticMappingCandidate {
  source_system: string;
  source_code: string;
  source_display: string;
  canonical_code: string;
  canonical_display: string;
  confidence: number;
  status: string;
  evidence: string[];
  reviewer_action: string;
}

export interface SemanticClassificationReport {
  classification_id: string;
  dataset_id: string;
  requested_by: string;
  created_at: string;
  mapping_count: number;
  high_confidence_count: number;
  review_required_count: number;
  mappings: SemanticMappingCandidate[];
  ontology_optimization_candidates: Array<{
    alias: string;
    proposed_canonical_code: string;
    proposed_canonical_display: string;
    priority: string;
    rationale: string;
  }>;
  recommended_next_steps: string[];
  human_review_required: boolean;
}

export interface SemanticEntitySummary {
  patient_count: number;
  encounter_count: number;
  observation_count: number;
  code_systems: string[];
  canonical_concepts: string[];
}

export interface SemanticCanonicalBundle {
  run_id: string;
  dataset_id: string;
  entity_summary: SemanticEntitySummary;
  observations: Array<{
    patient_key: string;
    encounter_key: string;
    concept_code: string;
    concept_display: string;
    measurement_name: string;
    normalized_value: number;
    normalized_unit: string;
  }>;
}

export interface SemanticEntityResolutionReport {
  resolution_id: string;
  dataset_id: string;
  requested_by: string;
  created_at: string;
  source_patient_count: number;
  canonical_patient_count: number;
  source_encounter_count: number;
  canonical_encounter_count: number;
  resolved_observation_count: number;
  linkage_groups: Array<{
    entity_type: string;
    canonical_id: string;
    source_ids: string[];
    confidence: number;
    status: string;
    evidence: string[];
    reviewer_action: string;
  }>;
  harmonization_findings: SemanticQualityFinding[];
  canonical_preview: SemanticCanonicalBundle["observations"];
  bundle_readiness_status: string;
  recommended_next_steps: string[];
  human_review_required: boolean;
}

export interface SemanticLabelingReport {
  labeling_id: string;
  dataset_id: string;
  requested_by: string;
  created_at: string;
  label_count: number;
  auto_labeled_count: number;
  adjudication_required_count: number;
  labels: Array<{
    label_id: string;
    patient_key: string;
    encounter_key: string;
    label_name: string;
    label_value: string;
    confidence: number;
    status: string;
    evidence: string[];
    reviewer_action: string;
  }>;
  adjudication_queue: Array<{
    label_id: string;
    priority: string;
    reason: string;
    recommended_action: string;
  }>;
  label_set_version: string;
  recommended_next_steps: string[];
  human_review_required: boolean;
}

export interface SemanticRunAuditEvent {
  event_id: string;
  run_id: string;
  activity_key: string | null;
  activity_label: string | null;
  event_type: string;
  actor_id: string;
  occurred_at: string;
  decision: "approved" | "rejected" | "changes_requested" | null;
  notes: string | null;
  summary: string;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    let detail = `Request failed: ${response.status}`;
    try {
      const payload = await response.json();
      if (typeof payload.detail === "string") {
        detail = payload.detail;
      }
    } catch {
      detail = response.statusText || detail;
    }
    throw new Error(detail);
  }
  return response.json() as Promise<T>;
}

export function fetchCatalog(): Promise<GatewayCatalogEntry[]> {
  return request("/api/catalog");
}

export function fetchInterfaces(): Promise<{ gateway_port: number; interfaces: Record<string, string> }> {
  return request("/api/interfaces");
}

export function fetchLaneSummary(lane: "development" | "testing" | "monitoring"): Promise<LaneSummary> {
  return request(`/api/lanes/${lane}`);
}

export function fetchRuntime(serviceKey: ClinicalServiceKey): Promise<RuntimePayload> {
  return request(`/api/runtime/${serviceKey}`);
}

export function fetchRuntimeSamples(serviceKey: ClinicalServiceKey): Promise<RuntimeSample[]> {
  return request(`/api/runtime/${serviceKey}/samples`);
}

export function runRuntimeSample(
  serviceKey: ClinicalServiceKey,
  sampleName: string,
): Promise<RuntimeSampleResult> {
  return request(`/api/runtime/${serviceKey}/samples/${sampleName}/run`, { method: "POST" });
}

export function fetchWearableAdapters(): Promise<{ server: string; adapters: WearableAdapterManifest[] }> {
  return request("/api/wearables/adapters");
}

export function fetchWearableSamples(): Promise<WearableSample[]> {
  return request("/api/wearables/samples");
}

export function runWearableSampleIngest(
  vendorKey: string,
  serviceKey: ClinicalServiceKey,
): Promise<WearableSampleRunResult> {
  return request(`/api/wearables/samples/${vendorKey}/ingest/${serviceKey}`, { method: "POST" });
}

export function fetchSemanticPreparationDatasets(): Promise<SemanticPreparationDataset[]> {
  return request("/api/data-preparation/datasets");
}

export function fetchAgentCapabilityCatalog(): Promise<AgentCapabilityCatalog> {
  return request("/api/ai-agents/catalog");
}

export function fetchTuningCapabilities(): Promise<TuningCapability[]> {
  return request("/api/ai-tunings/catalog");
}

export function previewTuningPlan(
  tuningKeys: string[],
  objective: string,
  datasetId?: string,
  targetAgentKey?: string,
): Promise<TuningPlanResult> {
  return request("/api/ai-tunings/plans/preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      tuning_keys: tuningKeys,
      objective,
      dataset_id: datasetId ?? null,
      target_agent_key: targetAgentKey ?? null,
      mode: "dry_run",
      requested_by: "frontend-operator",
    }),
  });
}

export function fetchTuningRegistryRecords(): Promise<TuningRegistryRecord[]> {
  return request("/api/ai-tunings/registry");
}

export function fetchTuningRegistrySummary(): Promise<TuningRegistrySummary> {
  return request("/api/ai-tunings/registry/summary");
}

export function updateTuningRegistryRecord(
  recordId: string,
  record: TuningRegistryRecordRequest,
): Promise<TuningRegistryRecord> {
  return request(`/api/ai-tunings/registry/${recordId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(record),
  });
}

export function createTuningRegistryRecord(record: TuningRegistryRecordRequest): Promise<TuningRegistryRecord> {
  return request("/api/ai-tunings/registry", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(record),
  });
}

export function reviewTuningRegistryRecord(
  recordId: string,
  reviewerStatus: TuningReviewerStatus,
): Promise<TuningRegistryRecord> {
  return request(`/api/ai-tunings/registry/${recordId}/review`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      reviewer_id: "frontend-reviewer",
      reviewer_status: reviewerStatus,
      notes: `Reviewer status set to ${reviewerStatus} from frontend`,
    }),
  });
}

export function promoteTuningRegistryRecord(
  recordId: string,
  promotionDecision: TuningPromotionDecision,
): Promise<TuningRegistryRecord> {
  return request(`/api/ai-tunings/registry/${recordId}/promotion`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      decided_by: "frontend-release-owner",
      promotion_decision: promotionDecision,
      notes: `Promotion decision set to ${promotionDecision} from frontend`,
    }),
  });
}

export function previewAgentRun(agentKey: string, objective: string, datasetId?: string): Promise<AgentRunResult> {
  return request("/api/ai-agents/runs/preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      agent_key: agentKey,
      objective,
      dataset_id: datasetId ?? null,
      mode: "dry_run",
      include_web_search: agentKey === "research-assistant",
      include_file_search: false,
      include_remote_mcp: false,
      background: false,
    }),
  });
}

export function fetchOpenAIToolCatalog(): Promise<OpenAIToolCatalog> {
  return request("/api/openai-toolbox/catalog");
}

export function fetchOpenAIToolSamples(): Promise<OpenAIToolSample[]> {
  return request("/api/openai-toolbox/samples");
}

export function fetchOpenAIToolMcpConnectors(): Promise<RemoteMcpConnector[]> {
  return request("/api/openai-toolbox/mcp/connectors");
}

export function fetchOpenAIToolDocumentationArtifacts(): Promise<DocumentationArtifact[]> {
  return request("/api/openai-toolbox/documentation/artifacts");
}

export function previewOpenAIToolDocumentationReview(
  datasetId: string,
  artifactIds: string[] = [],
): Promise<DocumentationReviewResult> {
  return request("/api/openai-toolbox/documentation/reviews/preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      dataset_id: datasetId,
      artifact_ids: artifactIds,
      review_focus: ["license", "schema", "protocol", "quality"],
      include_file_search_payload: true,
      requested_by: "frontend-operator",
    }),
  });
}

export function executeOpenAITool(
  toolName: string,
  args: Record<string, unknown>,
  dryRun = false,
): Promise<OpenAIToolExecutionResult> {
  return request("/api/openai-toolbox/execute", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      tool_name: toolName,
      arguments: args,
      dry_run: dryRun,
      requested_by: "frontend-operator",
    }),
  });
}

export function previewOpenAIToolResponsesRun(
  objective: string,
  selectedTools: string[],
  connectorKeys: string[] = [],
): Promise<OpenAIToolResponsesRunResult> {
  return request("/api/openai-toolbox/responses/preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      objective,
      selected_tools: selectedTools,
      mode: "dry_run",
      include_web_search: false,
      include_file_search: false,
      include_remote_mcp: connectorKeys.length > 0,
      remote_mcp_connector_keys: connectorKeys,
      background: false,
    }),
  });
}

export function fetchSemanticPreparationActivities(): Promise<SemanticPreparationActivity[]> {
  return request("/api/data-preparation/activities");
}

export function fetchSemanticPreparationRuns(): Promise<SemanticPreparationRun[]> {
  return request("/api/data-preparation/runs");
}

export function fetchSemanticIntakeJobs(): Promise<SemanticIntakeJob[]> {
  return request("/api/data-preparation/intake/jobs");
}

export function fetchSemanticProfilingReports(): Promise<SemanticProfilingReport[]> {
  return request("/api/data-preparation/profiling/reports");
}

export function fetchSemanticClassificationReports(): Promise<SemanticClassificationReport[]> {
  return request("/api/data-preparation/classification/reports");
}

export function fetchSemanticEntityResolutionReports(): Promise<SemanticEntityResolutionReport[]> {
  return request("/api/data-preparation/entity-resolution/reports");
}

export function fetchSemanticLabelingReports(): Promise<SemanticLabelingReport[]> {
  return request("/api/data-preparation/labeling/reports");
}

export function fetchSemanticIntakeReadiness(datasetId: string): Promise<SemanticIntakeReadiness> {
  return request(`/api/data-preparation/datasets/${datasetId}/intake-readiness`);
}

export function createSemanticIntakeJob(datasetId: string, sourceKey?: string): Promise<SemanticIntakeJob> {
  return request("/api/data-preparation/intake/jobs", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      dataset_id: datasetId,
      source_key: sourceKey ?? null,
      requested_by: "platform-operator",
      intended_use: "public healthcare AI experimentation",
      local_landing_zone: `local://neuroengine/public-healthcare/${datasetId}`,
    }),
  });
}

export function reviewSemanticIntakeJob(
  intakeId: string,
  decision: "approved" | "rejected" | "changes_requested",
): Promise<SemanticIntakeJob> {
  return request(`/api/data-preparation/intake/jobs/${intakeId}/review`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      reviewer_id: "frontend-reviewer",
      decision,
      notes: `Intake ${decision} from frontend`,
    }),
  });
}

export function createSemanticProfilingReport(datasetId: string): Promise<SemanticProfilingReport> {
  return request("/api/data-preparation/profiling/reports", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      dataset_id: datasetId,
      requested_by: "platform-operator",
      include_sample_records: true,
    }),
  });
}

export function createSemanticClassificationReport(datasetId: string): Promise<SemanticClassificationReport> {
  return request("/api/data-preparation/classification/reports", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      dataset_id: datasetId,
      requested_by: "platform-operator",
      confidence_threshold: 0.9,
    }),
  });
}

export function createSemanticEntityResolutionReport(datasetId: string): Promise<SemanticEntityResolutionReport> {
  return request("/api/data-preparation/entity-resolution/reports", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      dataset_id: datasetId,
      requested_by: "platform-operator",
    }),
  });
}

export function createSemanticLabelingReport(datasetId: string): Promise<SemanticLabelingReport> {
  return request("/api/data-preparation/labeling/reports", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      dataset_id: datasetId,
      requested_by: "platform-operator",
      confidence_threshold: 0.9,
    }),
  });
}

export function createSemanticPreparationRun(
  datasetId: string,
  selectedActivities: string[] | null = null,
  skippedActivities: Record<string, string> = {},
): Promise<SemanticPreparationRun> {
  return request("/api/data-preparation/runs", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      dataset_id: datasetId,
      selected_activities: selectedActivities,
      skipped_activities: skippedActivities,
    }),
  });
}

export function previewSemanticPreparationRun(
  datasetId: string,
  selectedActivities: string[] | null = null,
  skippedActivities: Record<string, string> = {},
): Promise<SemanticPreparationRunPreview> {
  return request("/api/data-preparation/runs/preview", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      dataset_id: datasetId,
      selected_activities: selectedActivities,
      skipped_activities: skippedActivities,
    }),
  });
}

export function fetchSemanticEntitySummary(datasetId: string): Promise<SemanticEntitySummary> {
  return request(`/api/data-preparation/datasets/${datasetId}/entity-summary`);
}

export function fetchSemanticCanonicalBundle(runId: string): Promise<SemanticCanonicalBundle> {
  return request(`/api/data-preparation/runs/${runId}/canonical-bundle`);
}

export function fetchSemanticRunAudit(runId: string): Promise<SemanticRunAuditEvent[]> {
  return request(`/api/data-preparation/runs/${runId}/audit`);
}

export function verifySemanticPreparationInput(
  runId: string,
  activityKey: string,
  decision: "approved" | "rejected" | "changes_requested",
): Promise<SemanticPreparationRun> {
  return request(`/api/data-preparation/runs/${runId}/activities/${activityKey}/verify-input`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      reviewer_id: "frontend-reviewer",
      decision,
      notes: `Input ${decision} from frontend`,
    }),
  });
}

export function verifySemanticPreparationOutput(
  runId: string,
  activityKey: string,
  decision: "approved" | "rejected" | "changes_requested",
): Promise<SemanticPreparationRun> {
  return request(`/api/data-preparation/runs/${runId}/activities/${activityKey}/verify-output`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      reviewer_id: "frontend-reviewer",
      decision,
      notes: `Output ${decision} from frontend`,
    }),
  });
}
