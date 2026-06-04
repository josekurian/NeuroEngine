export type ClinicalServiceKey =
  | "neuro-wellness"
  | "seizure-intelligence"
  | "pediatric-biomarkers"
  | "sleep-analytics"
  | "fatigue-ai"
  | "neuro-phenotyping"
  | "multimodal-intelligence";

export type WorkspaceTab =
  | "overview"
  | "development"
  | "testing"
  | "monitoring"
  | "agents"
  | "mcp"
  | "api"
  | "workflows"
  | "datasets"
  | "governance";

export interface ClinicalServiceWorkspace {
  key: ClinicalServiceKey;
  label: string;
  route: string;
  menuGroup: "clinical-ai-services";
  port: number;
  backendServiceName: string;
  description: string;
  intendedUsers: string[];
  tabs: WorkspaceTab[];
  primaryAgents: string[];
  mcpServers: string[];
  apiSurfaces: string[];
  deploymentTier: "research" | "clinical" | "hybrid";
}

export const clinicalServiceWorkspaces: ClinicalServiceWorkspace[] = [
  {
    key: "neuro-wellness",
    label: "Neuro-Wellness AI",
    route: "/services/neuro-wellness",
    menuGroup: "clinical-ai-services",
    port: 8054,
    backendServiceName: "neuro-wellness-service",
    description: "Stress, sleep, recovery, and behavioral guidance copilot surfaces.",
    intendedUsers: ["wellness-team", "care-managers", "patients"],
    tabs: ["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "governance"],
    primaryAgents: ["Neuro-Wellness Coach", "Care Coordination Agent"],
    mcpServers: ["wearable-mcp", "ai-gateway-mcp", "compliance-mcp"],
    apiSurfaces: ["graphql", "rest", "websocket", "mcp"],
    deploymentTier: "hybrid",
  },
  {
    key: "seizure-intelligence",
    label: "Seizure Intelligence",
    route: "/services/seizure-intelligence",
    menuGroup: "clinical-ai-services",
    port: 8055,
    backendServiceName: "seizure-intelligence-service",
    description: "EEG correlation, seizure-risk augmentation, and escalation support.",
    intendedUsers: ["epileptologists", "neurodiagnostics", "remote-monitoring"],
    tabs: ["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets", "governance"],
    primaryAgents: ["Seizure Analysis Agent", "Tele-neurology Agent"],
    mcpServers: ["eeg-mcp", "ehr-mcp", "ai-gateway-mcp", "compliance-mcp"],
    apiSurfaces: ["graphql", "rest", "grpc", "websocket", "mcp"],
    deploymentTier: "clinical",
  },
  {
    key: "pediatric-biomarkers",
    label: "Pediatric Biomarkers",
    route: "/services/pediatric-biomarkers",
    menuGroup: "clinical-ai-services",
    port: 8056,
    backendServiceName: "pediatric-biomarker-service",
    description: "Developmental anomaly detection and longitudinal pediatric signal tracking.",
    intendedUsers: ["pediatric-neurology", "sleep-labs", "researchers"],
    tabs: ["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets", "governance"],
    primaryAgents: ["Pediatric Monitoring Agent", "Clinical Documentation Agent"],
    mcpServers: ["wearable-mcp", "sleep-mcp", "ehr-mcp", "compliance-mcp"],
    apiSurfaces: ["graphql", "rest", "mcp", "websocket"],
    deploymentTier: "hybrid",
  },
  {
    key: "sleep-analytics",
    label: "Sleep Analytics",
    route: "/services/sleep-analytics",
    menuGroup: "clinical-ai-services",
    port: 8057,
    backendServiceName: "sleep-analytics-service",
    description: "Sleep staging, circadian forecasting, and recovery analytics.",
    intendedUsers: ["sleep-medicine", "researchers", "remote-monitoring"],
    tabs: ["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets"],
    primaryAgents: ["Sleep Intelligence Agent", "Neuro-Wellness Coach"],
    mcpServers: ["sleep-mcp", "wearable-mcp", "ai-gateway-mcp"],
    apiSurfaces: ["graphql", "rest", "websocket", "mcp"],
    deploymentTier: "hybrid",
  },
  {
    key: "fatigue-ai",
    label: "Fatigue AI",
    route: "/services/fatigue-ai",
    menuGroup: "clinical-ai-services",
    port: 8058,
    backendServiceName: "fatigue-ai-service",
    description: "Burnout and fatigue risk scoring from multimodal behavior and recovery inputs.",
    intendedUsers: ["occupational-health", "wellness-team", "researchers"],
    tabs: ["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "governance"],
    primaryAgents: ["Burnout Risk Agent", "Neuro-Wellness Coach"],
    mcpServers: ["voice-mcp", "wearable-mcp", "ai-gateway-mcp", "compliance-mcp"],
    apiSurfaces: ["graphql", "rest", "mcp"],
    deploymentTier: "research",
  },
  {
    key: "neuro-phenotyping",
    label: "Neuro Phenotyping",
    route: "/services/neuro-phenotyping",
    menuGroup: "clinical-ai-services",
    port: 8059,
    backendServiceName: "neuro-phenotyping-service",
    description: "Longitudinal baseline modeling, progression trends, and digital phenotypes.",
    intendedUsers: ["clinical-research", "population-health", "specialty-programs"],
    tabs: ["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets", "governance"],
    primaryAgents: ["Neurology Research Agent", "Care Coordination Agent"],
    mcpServers: ["ehr-mcp", "research-mcp", "ai-gateway-mcp", "compliance-mcp"],
    apiSurfaces: ["graphql", "rest", "grpc", "mcp"],
    deploymentTier: "hybrid",
  },
  {
    key: "multimodal-intelligence",
    label: "Multimodal Intelligence",
    route: "/services/multimodal-intelligence",
    menuGroup: "clinical-ai-services",
    port: 8060,
    backendServiceName: "multimodal-ai-service",
    description: "Cross-modality fusion services for EEG, imaging, speech, motion, and wearables.",
    intendedUsers: ["platform-ai", "clinical-research", "data-science"],
    tabs: ["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets", "governance"],
    primaryAgents: ["Neurology Research Agent", "Seizure Analysis Agent"],
    mcpServers: ["eeg-mcp", "imaging-mcp", "voice-mcp", "wearable-mcp", "ai-gateway-mcp"],
    apiSurfaces: ["graphql", "rest", "grpc", "mcp", "websocket"],
    deploymentTier: "hybrid",
  },
];
