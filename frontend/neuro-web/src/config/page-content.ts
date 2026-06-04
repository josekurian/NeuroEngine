import type { ClinicalServiceKey, WorkspaceTab } from "./clinical-services";

export interface WorkspaceSection {
  title: string;
  summary: string;
  bullets: string[];
}

export type ServiceTabContent = Record<WorkspaceTab, WorkspaceSection>;

export const serviceTabContent: Record<ClinicalServiceKey, ServiceTabContent> = {
  "neuro-wellness": {
    overview: {
      title: "Behavioral and recovery copilot",
      summary: "Supports wellness teams with stress, sleep, recovery, and engagement guidance.",
      bullets: [
        "Combines wearable signals, patient journaling, and care-plan context.",
        "Separates coaching outputs from clinically regulated intervention pathways.",
        "Supports patient, care-manager, and wellness program views.",
      ],
    },
    development: {
      title: "Development lane",
      summary: "Prompt templates, personalized recommendation logic, and provider model routing.",
      bullets: [
        "Prototype recommendation strategies without changing regulated workflows.",
        "Track prompt versions and feature flags per hospital deployment.",
        "Support sandbox and hybrid deployment modes for care teams.",
      ],
    },
    testing: {
      title: "Testing lane",
      summary: "Replay recovery cohorts and verify safe guidance boundaries before release.",
      bullets: [
        "Evaluate hallucination controls and escalation thresholds.",
        "Run synthetic patient journey scenarios.",
        "Validate wellness-content guardrails against policy packs.",
      ],
    },
    monitoring: {
      title: "Monitoring lane",
      summary: "Tracks coaching activity, opt-in rates, latency, and safety exceptions.",
      bullets: [
        "Monitor drift in adherence and recovery recommendations.",
        "Watch quota use by tenant, facility, and program.",
        "Alert on policy denials and clinical escalation spikes.",
      ],
    },
    agents: {
      title: "Assigned agents",
      summary: "Wellness and care coordination agents collaborate inside this workspace.",
      bullets: [
        "Neuro-Wellness Coach drafts patient-facing guidance.",
        "Care Coordination Agent handles follow-up and escalation handoffs.",
        "Agent permissions stay bounded to approved care-program scopes.",
      ],
    },
    mcp: {
      title: "MCP integrations",
      summary: "Tool access is provided through wearable, AI gateway, and compliance servers.",
      bullets: [
        "Wearable device connectors enrich recovery data.",
        "AI gateway standardizes prompt and model execution.",
        "Compliance tooling logs approvals and policy exceptions.",
      ],
    },
    api: {
      title: "API surface",
      summary: "Hybrid APIs expose recommendations, cohorts, and activity telemetry.",
      bullets: [
        "REST endpoints for sessions, recommendations, and feedback.",
        "GraphQL aggregation for workspace dashboards.",
        "WebSocket streams for live engagement telemetry.",
      ],
    },
    workflows: {
      title: "Operational workflows",
      summary: "Automations coordinate follow-up nudges, review queues, and alerts.",
      bullets: [
        "Nightly program adherence scoring.",
        "Escalation workflows for worsening recovery signals.",
        "Periodic prompt and policy pack promotion flows.",
      ],
    },
    datasets: {
      title: "Datasets",
      summary: "This service does not expose a dedicated dataset tab in the current workspace.",
      bullets: [
        "Use the API and workflow tabs for data-operational details.",
        "Research cohort controls can be added later if this service expands.",
        "Current focus is delivery, evaluation, and oversight.",
      ],
    },
    governance: {
      title: "Governance controls",
      summary: "Policy boundaries prevent coaching outputs from being mistaken as diagnosis.",
      bullets: [
        "Approval gates separate wellness and clinical policy packs.",
        "All patient-facing outputs require traceable prompt provenance.",
        "Facility-level policy overlays manage local rules and disclosures.",
      ],
    },
  },
  "seizure-intelligence": {
    overview: {
      title: "Seizure-risk and EEG support",
      summary: "Supports clinicians with EEG correlation, event review, and escalation guidance.",
      bullets: [
        "Built for remote monitoring and neurodiagnostics workflows.",
        "Combines waveform events with longitudinal patient context.",
        "Supports high-sensitivity review mode with clinician oversight.",
      ],
    },
    development: {
      title: "Development lane",
      summary: "Manages feature extraction, multimodal fusion, and escalation rules.",
      bullets: [
        "Tune event windows and risk score thresholds.",
        "Version inference pipelines by modality and tenant.",
        "Preserve reproducibility for clinician-reviewed changes.",
      ],
    },
    testing: {
      title: "Testing lane",
      summary: "Replays EEG cohorts and validates false-positive and false-negative tradeoffs.",
      bullets: [
        "Compare sensitivity by patient segment and device type.",
        "Test escalation timing against retrospective cases.",
        "Block promotion when clinical review thresholds are missed.",
      ],
    },
    monitoring: {
      title: "Monitoring lane",
      summary: "Tracks event throughput, model confidence drift, and incident rates.",
      bullets: [
        "Alert on degraded EEG ingest or delayed escalation.",
        "Watch confidence distribution and cohort shift.",
        "Surface runtime and policy exceptions in real time.",
      ],
    },
    agents: {
      title: "Assigned agents",
      summary: "Analysis and tele-neurology agents coordinate the service workflow.",
      bullets: [
        "Seizure Analysis Agent summarizes events.",
        "Tele-neurology Agent prepares downstream clinician actions.",
        "Agent actions remain bounded by review and approval rules.",
      ],
    },
    mcp: {
      title: "MCP integrations",
      summary: "EEG, EHR, gateway, and compliance servers provide the operational toolchain.",
      bullets: [
        "EEG tools provide study and event access.",
        "EHR tools add patient context and follow-up status.",
        "Compliance tools preserve traceability for clinical review.",
      ],
    },
    api: {
      title: "API surface",
      summary: "Supports streaming and synchronous clinical event operations.",
      bullets: [
        "REST endpoints for studies, episodes, and escalation decisions.",
        "gRPC interfaces for low-latency event scoring.",
        "WebSocket channels for live monitoring dashboards.",
      ],
    },
    workflows: {
      title: "Operational workflows",
      summary: "Automations manage event replay, review assignment, and escalation routing.",
      bullets: [
        "Temporal flow for event triage and clinician handoff.",
        "Streaming workflow for continuous EEG scoring.",
        "Audit workflow for promoted threshold changes.",
      ],
    },
    datasets: {
      title: "Validation datasets",
      summary: "Curated EEG and episode replay cohorts back development and testing.",
      bullets: [
        "Track waveform provenance and labeling quality.",
        "Segment cohorts by modality, device, and population.",
        "Retain benchmark snapshots for regression comparison.",
      ],
    },
    governance: {
      title: "Governance controls",
      summary: "Clinical-review rules and audit trails are mandatory for this service.",
      bullets: [
        "Threshold changes require dual approval.",
        "Every risk score includes model and feature provenance.",
        "Deployment policy differs between research and clinical tenants.",
      ],
    },
  },
  "pediatric-biomarkers": {
    overview: {
      title: "Longitudinal pediatric signal tracking",
      summary: "Identifies developmental anomalies and trends from pediatric multimodal signals.",
      bullets: [
        "Designed for pediatric neurology and sleep-lab programs.",
        "Supports longitudinal baselines and growth-stage comparisons.",
        "Separates research exploration from clinical use pathways.",
      ],
    },
    development: {
      title: "Development lane",
      summary: "Builds age-aware feature models and longitudinal biomarker heuristics.",
      bullets: [
        "Version biomarker pipelines by age band and signal source.",
        "Protect feature release behind pediatric policy review.",
        "Support clinician-authored observation templates.",
      ],
    },
    testing: {
      title: "Testing lane",
      summary: "Validates cohort fairness, developmental accuracy, and intervention safety.",
      bullets: [
        "Replay longitudinal pediatric cohorts.",
        "Evaluate variance across age, sex, and condition categories.",
        "Require manual signoff on clinically visible changes.",
      ],
    },
    monitoring: {
      title: "Monitoring lane",
      summary: "Watches cohort drift, false alarms, and incomplete longitudinal records.",
      bullets: [
        "Track missing-signal and sparse-follow-up risk.",
        "Watch cohort imbalance that impacts accuracy.",
        "Alert on unusual developmental trend outputs.",
      ],
    },
    agents: {
      title: "Assigned agents",
      summary: "Monitoring and documentation agents support pediatric workflows.",
      bullets: [
        "Pediatric Monitoring Agent tracks longitudinal cases.",
        "Clinical Documentation Agent drafts review notes.",
        "All output remains traceable to source evidence.",
      ],
    },
    mcp: {
      title: "MCP integrations",
      summary: "Wearable, sleep, EHR, and compliance tools provide service context.",
      bullets: [
        "Sleep and wearable tools add longitudinal physiology.",
        "EHR tools supply growth-stage and visit context.",
        "Compliance servers manage pediatric data-handling policy.",
      ],
    },
    api: {
      title: "API surface",
      summary: "Provides cohort, biomarker, and pediatric review operations.",
      bullets: [
        "REST APIs for assessments and case summaries.",
        "GraphQL views for longitudinal dashboards.",
        "WebSocket notifications for monitoring exceptions.",
      ],
    },
    workflows: {
      title: "Operational workflows",
      summary: "Automations coordinate intake, review, and longitudinal observation cycles.",
      bullets: [
        "Case intake workflow with age-specific validation.",
        "Quarterly longitudinal comparison workflow.",
        "Review escalation when anomalies exceed tolerance bands.",
      ],
    },
    datasets: {
      title: "Validation datasets",
      summary: "Longitudinal pediatric cohorts back tuning and release gating.",
      bullets: [
        "Maintain provenance by acquisition source and program.",
        "Track label quality and review confidence.",
        "Compare benchmark cohorts across time windows.",
      ],
    },
    governance: {
      title: "Governance controls",
      summary: "Additional pediatric and caregiver policy boundaries apply.",
      bullets: [
        "Age-specific consent and disclosure rules are explicit.",
        "Research and clinical visibility are partitioned.",
        "Escalations are routed through approved pediatric pathways.",
      ],
    },
  },
  "sleep-analytics": {
    overview: {
      title: "Sleep staging and recovery analytics",
      summary: "Generates sleep-stage, circadian, and recovery insight across research and clinical programs.",
      bullets: [
        "Supports sleep medicine and remote monitoring teams.",
        "Combines device feeds with longitudinal outcomes.",
        "Designed for cohort replay and routine operations.",
      ],
    },
    development: {
      title: "Development lane",
      summary: "Manages stage classification, circadian features, and recovery heuristics.",
      bullets: [
        "Tune staging logic per device and protocol.",
        "Promote sleep feature changes through controlled releases.",
        "Route workloads to research or hybrid service tiers.",
      ],
    },
    testing: {
      title: "Testing lane",
      summary: "Validates sleep-stage accuracy, cohort recall, and drift resilience.",
      bullets: [
        "Replay annotated sleep studies.",
        "Compare output consistency across sensor vendors.",
        "Block releases when benchmark deltas exceed safe bounds.",
      ],
    },
    monitoring: {
      title: "Monitoring lane",
      summary: "Tracks study throughput, classification drift, and scoring latency.",
      bullets: [
        "Watch delayed ingest from sleep devices.",
        "Alert on abrupt confidence or stage distribution change.",
        "Track tenant-level platform utilization.",
      ],
    },
    agents: {
      title: "Assigned agents",
      summary: "Sleep Intelligence and wellness agents coordinate this workspace.",
      bullets: [
        "Sleep Intelligence Agent reviews study outputs.",
        "Neuro-Wellness Coach consumes recovery summaries where allowed.",
        "Cross-agent access is policy-scoped.",
      ],
    },
    mcp: {
      title: "MCP integrations",
      summary: "Sleep, wearable, and AI gateway servers power this service.",
      bullets: [
        "Sleep tools provide study ingest and annotation access.",
        "Wearable tools contribute recovery context.",
        "Gateway tools standardize model execution and observability.",
      ],
    },
    api: {
      title: "API surface",
      summary: "Exposes scoring, study, and summary interfaces.",
      bullets: [
        "REST APIs for studies and sleep summaries.",
        "GraphQL aggregation for workspace dashboards.",
        "WebSocket streams for near-real-time study updates.",
      ],
    },
    workflows: {
      title: "Operational workflows",
      summary: "Automates scoring, anomaly review, and report delivery paths.",
      bullets: [
        "Overnight scoring workflow.",
        "Exception workflow for ambiguous studies.",
        "Scheduled quality review for benchmark drift.",
      ],
    },
    datasets: {
      title: "Validation datasets",
      summary: "Sleep study cohorts support device- and protocol-specific evaluation.",
      bullets: [
        "Segment validation sets by sensor type and program.",
        "Retain gold-standard annotations for regression.",
        "Track provenance through acquisition and labeling steps.",
      ],
    },
    governance: {
      title: "Governance controls",
      summary: "Study scoring remains governed by tenant, protocol, and disclosure rules.",
      bullets: [
        "Protocol-specific release gates control promotion.",
        "Output visibility differs for research and clinical tenants.",
        "Audit trails capture score provenance and overrides.",
      ],
    },
  },
  "fatigue-ai": {
    overview: {
      title: "Fatigue and burnout risk scoring",
      summary: "Scores fatigue risk from multimodal recovery, speech, and behavior patterns.",
      bullets: [
        "Targets occupational health and wellness teams.",
        "Designed for early risk detection and trend tracking.",
        "Defaults to research mode with optional governed expansion.",
      ],
    },
    development: {
      title: "Development lane",
      summary: "Builds recovery and burnout signals from speech and wearable data.",
      bullets: [
        "Prototype multimodal fatigue features rapidly.",
        "Tune voice and wearable fusion logic independently.",
        "Release via feature flags before broad rollout.",
      ],
    },
    testing: {
      title: "Testing lane",
      summary: "Measures false-alert tolerance, fairness, and policy-safe messaging.",
      bullets: [
        "Evaluate performance across workforce segments.",
        "Check patient-safe and employee-safe messaging boundaries.",
        "Use benchmark replays before expanding deployment tiers.",
      ],
    },
    monitoring: {
      title: "Monitoring lane",
      summary: "Tracks trend drift, quota use, and risk-notification behavior.",
      bullets: [
        "Watch confidence drift by modality mix.",
        "Alert on unusual concentration of high-risk outputs.",
        "Track program engagement and suppression rates.",
      ],
    },
    agents: {
      title: "Assigned agents",
      summary: "Burnout risk and wellness agents coordinate recommendations and follow-up.",
      bullets: [
        "Burnout Risk Agent drafts trend summaries.",
        "Neuro-Wellness Coach handles allowed wellness guidance.",
        "Human review is required for sensitive scenarios.",
      ],
    },
    mcp: {
      title: "MCP integrations",
      summary: "Voice, wearable, gateway, and compliance servers form the core toolchain.",
      bullets: [
        "Voice tools extract signal features.",
        "Wearable tools contribute recovery context.",
        "Compliance tools enforce workplace and patient policy splits.",
      ],
    },
    api: {
      title: "API surface",
      summary: "Interfaces expose fatigue sessions, scorecards, and analytics feeds.",
      bullets: [
        "REST endpoints for fatigue assessments and summaries.",
        "GraphQL workspace views for cohort snapshots.",
        "MCP routes for governed agent actions.",
      ],
    },
    workflows: {
      title: "Operational workflows",
      summary: "Automations manage ingestion, review, and trend notification cycles.",
      bullets: [
        "Scheduled fatigue trend evaluation.",
        "Exception workflow for elevated-risk review.",
        "Policy review workflow for prompt and threshold changes.",
      ],
    },
    datasets: {
      title: "Datasets",
      summary: "This workspace does not currently surface a dedicated dataset tab.",
      bullets: [
        "Cohort and benchmark operations are handled through testing workflows.",
        "Dataset controls can be added if this service matures into clinical use.",
        "Current operating emphasis is experimentation with governance.",
      ],
    },
    governance: {
      title: "Governance controls",
      summary: "Research-first controls protect against over-claiming or misuse.",
      bullets: [
        "Sensitive risk messaging stays behind review gates.",
        "Employment and patient contexts are separated.",
        "Every threshold and prompt revision is auditable.",
      ],
    },
  },
  "neuro-phenotyping": {
    overview: {
      title: "Longitudinal digital phenotyping",
      summary: "Builds digital baselines and progression trends for clinical research and specialty programs.",
      bullets: [
        "Supports population health and longitudinal specialty care.",
        "Combines EHR, wearable, and program-level context.",
        "Built for cross-visit trend interpretation.",
      ],
    },
    development: {
      title: "Development lane",
      summary: "Creates baseline models, progression features, and phenotype segmentation logic.",
      bullets: [
        "Version phenotype models by cohort and program.",
        "Support research-oriented exploration with governed promotion.",
        "Track feature provenance from longitudinal sources.",
      ],
    },
    testing: {
      title: "Testing lane",
      summary: "Validates stability, cohort shift tolerance, and longitudinal accuracy.",
      bullets: [
        "Replay multi-visit cohorts.",
        "Compare progression outputs to reviewed outcomes.",
        "Require regression parity before promotion.",
      ],
    },
    monitoring: {
      title: "Monitoring lane",
      summary: "Tracks drift, missing visits, and longitudinal model stability.",
      bullets: [
        "Watch phenotype distribution changes across populations.",
        "Alert on deteriorating baseline confidence.",
        "Track delayed data arrival that affects phenotype quality.",
      ],
    },
    agents: {
      title: "Assigned agents",
      summary: "Research and care coordination agents support phenotype operations.",
      bullets: [
        "Neurology Research Agent synthesizes cohort insights.",
        "Care Coordination Agent surfaces longitudinal follow-up needs.",
        "Cross-program access remains tenant-scoped.",
      ],
    },
    mcp: {
      title: "MCP integrations",
      summary: "EHR, research, gateway, and compliance servers provide the workspace backbone.",
      bullets: [
        "Research tools support cohort assembly and annotation.",
        "EHR tools contribute longitudinal patient events.",
        "Compliance tools capture study and governance controls.",
      ],
    },
    api: {
      title: "API surface",
      summary: "Interfaces expose phenotypes, progression summaries, and research snapshots.",
      bullets: [
        "REST APIs for profiles and cohort summaries.",
        "gRPC for low-latency phenotype scoring.",
        "GraphQL for workspace aggregation and dashboards.",
      ],
    },
    workflows: {
      title: "Operational workflows",
      summary: "Automations coordinate cohort refreshes, scoring, and review routing.",
      bullets: [
        "Scheduled phenotype refresh workflows.",
        "Research export workflows with approval gates.",
        "Alert routing for clinically significant progression changes.",
      ],
    },
    datasets: {
      title: "Validation datasets",
      summary: "Longitudinal cohorts back baseline and progression model quality controls.",
      bullets: [
        "Track provenance by site, visit, and modality.",
        "Retain gold benchmark cohorts for regression testing.",
        "Segment cohorts by program, diagnosis, and care pathway.",
      ],
    },
    governance: {
      title: "Governance controls",
      summary: "Longitudinal access and release decisions are tightly controlled.",
      bullets: [
        "Cross-program data use requires explicit policy alignment.",
        "Model changes need cohort-level benchmark evidence.",
        "Tenant overlays govern export and agent permissions.",
      ],
    },
  },
  "multimodal-intelligence": {
    overview: {
      title: "Cross-modality fusion services",
      summary: "Provides shared multimodal fusion across EEG, imaging, speech, motion, and wearable signals.",
      bullets: [
        "Acts as a platform service for higher-order clinical AI capabilities.",
        "Supports research and hybrid deployment tiers.",
        "Feeds shared inference patterns into downstream services.",
      ],
    },
    development: {
      title: "Development lane",
      summary: "Builds reusable fusion patterns, embeddings, and orchestration logic.",
      bullets: [
        "Test modality-combination strategies independently.",
        "Maintain provider-agnostic inference contracts.",
        "Promote shared features with downstream compatibility checks.",
      ],
    },
    testing: {
      title: "Testing lane",
      summary: "Measures fusion quality, latency, and downstream service impact.",
      bullets: [
        "Replay representative multimodal benchmark packs.",
        "Track regression against service-specific consumers.",
        "Block release when downstream quality degrades.",
      ],
    },
    monitoring: {
      title: "Monitoring lane",
      summary: "Tracks modality availability, fusion latency, and consumer service health.",
      bullets: [
        "Watch missing-modality rates and degraded combinations.",
        "Alert on spike in fusion latency or error rates.",
        "Track downstream dependency health for core services.",
      ],
    },
    agents: {
      title: "Assigned agents",
      summary: "Research and seizure analysis agents are primary consumers and collaborators.",
      bullets: [
        "Neurology Research Agent explores new multimodal strategies.",
        "Seizure Analysis Agent consumes fused inference outputs.",
        "Platform governance restricts broad tool access.",
      ],
    },
    mcp: {
      title: "MCP integrations",
      summary: "EEG, imaging, voice, wearable, and gateway servers enable multimodal fusion.",
      bullets: [
        "Each modality server contributes normalized access paths.",
        "Gateway tools unify provider and prompt execution.",
        "Cross-modality provenance is retained end to end.",
      ],
    },
    api: {
      title: "API surface",
      summary: "Provides shared fusion APIs for platform and clinical consumers.",
      bullets: [
        "REST endpoints for batch multimodal analysis.",
        "gRPC endpoints for high-throughput inference.",
        "WebSocket and MCP paths for evented and agent-based use.",
      ],
    },
    workflows: {
      title: "Operational workflows",
      summary: "Automations coordinate ingestion, embedding generation, and downstream publish flows.",
      bullets: [
        "Streaming fusion pipeline for active signals.",
        "Scheduled benchmark generation for new model releases.",
        "Publish-subscribe workflow for downstream consumers.",
      ],
    },
    datasets: {
      title: "Validation datasets",
      summary: "Benchmark packs preserve modality coverage and downstream compatibility testing.",
      bullets: [
        "Track modality composition and provenance explicitly.",
        "Maintain downstream-service regression bundles.",
        "Benchmark across missing-data and noisy-signal scenarios.",
      ],
    },
    governance: {
      title: "Governance controls",
      summary: "Shared platform controls prevent unsafe changes from cascading downstream.",
      bullets: [
        "Compatibility evidence is required before release.",
        "Tenant policy overlays can disable specific modality combinations.",
        "Traceability is mandatory for every fusion inference.",
      ],
    },
  },
};
