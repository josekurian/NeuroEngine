import os

from pydantic import BaseModel


class GatewayServiceCatalogEntry(BaseModel):
    key: str
    label: str
    port: int
    service_url: str
    route: str
    description: str
    deployment_tier: str
    api_interfaces: list[str]
    mcp_servers: list[str]
    development_capabilities: list[str]
    testing_capabilities: list[str]
    monitoring_capabilities: list[str]


SERVICE_CATALOG: list[GatewayServiceCatalogEntry] = [
    GatewayServiceCatalogEntry(
        key="neuro-wellness",
        label="Neuro-Wellness AI",
        port=8054,
        service_url=os.getenv("NEURO_WELLNESS_URL", "http://localhost:8054"),
        route="/api/services/neuro-wellness",
        description="Stress, sleep, recovery, and behavioral guidance copilot surfaces.",
        deployment_tier="hybrid",
        api_interfaces=["rest", "graphql", "websocket", "mcp"],
        mcp_servers=["wearable-mcp", "ai-gateway-mcp", "compliance-mcp"],
        development_capabilities=[
            "Prompt and policy pack iteration",
            "Personalization and care-plan orchestration",
            "Research and clinical deployment toggles",
        ],
        testing_capabilities=[
            "Synthetic patient journey replay",
            "Content safety and escalation validation",
            "Recommendation regression baselines",
        ],
        monitoring_capabilities=[
            "Engagement telemetry",
            "Policy exception tracking",
            "Tenant and facility usage monitoring",
        ],
    ),
    GatewayServiceCatalogEntry(
        key="seizure-intelligence",
        label="Seizure Intelligence",
        port=8055,
        service_url=os.getenv("SEIZURE_INTELLIGENCE_URL", "http://localhost:8055"),
        route="/api/services/seizure-intelligence",
        description="EEG correlation, seizure-risk augmentation, and escalation support.",
        deployment_tier="clinical",
        api_interfaces=["rest", "graphql", "grpc", "websocket", "mcp"],
        mcp_servers=["eeg-mcp", "ehr-mcp", "ai-gateway-mcp", "compliance-mcp"],
        development_capabilities=[
            "Waveform feature engineering",
            "Risk score threshold management",
            "Multimodal escalation logic",
        ],
        testing_capabilities=[
            "Retrospective EEG cohort replay",
            "Sensitivity and specificity regression",
            "Clinical-review release gating",
        ],
        monitoring_capabilities=[
            "Event throughput",
            "Confidence drift and incident alerts",
            "Live escalation channel monitoring",
        ],
    ),
    GatewayServiceCatalogEntry(
        key="pediatric-biomarkers",
        label="Pediatric Biomarkers",
        port=8056,
        service_url=os.getenv("PEDIATRIC_BIOMARKER_URL", "http://localhost:8056"),
        route="/api/services/pediatric-biomarkers",
        description="Developmental anomaly detection and longitudinal pediatric signal tracking.",
        deployment_tier="hybrid",
        api_interfaces=["rest", "graphql", "websocket", "mcp"],
        mcp_servers=["wearable-mcp", "sleep-mcp", "ehr-mcp", "compliance-mcp"],
        development_capabilities=[
            "Age-aware biomarker feature pipelines",
            "Longitudinal trend scoring",
            "Clinician observation template integration",
        ],
        testing_capabilities=[
            "Pediatric cohort fairness validation",
            "Longitudinal progression replay",
            "Clinical signoff release checks",
        ],
        monitoring_capabilities=[
            "Data sparsity alerts",
            "Longitudinal drift tracking",
            "Anomaly review queue health",
        ],
    ),
    GatewayServiceCatalogEntry(
        key="sleep-analytics",
        label="Sleep Analytics",
        port=8057,
        service_url=os.getenv("SLEEP_ANALYTICS_URL", "http://localhost:8057"),
        route="/api/services/sleep-analytics",
        description="Sleep staging, circadian forecasting, and recovery analytics.",
        deployment_tier="hybrid",
        api_interfaces=["rest", "graphql", "websocket", "mcp"],
        mcp_servers=["sleep-mcp", "wearable-mcp", "ai-gateway-mcp"],
        development_capabilities=[
            "Sleep-stage classifier iteration",
            "Device-specific feature routing",
            "Circadian and recovery model tuning",
        ],
        testing_capabilities=[
            "Annotated sleep study replay",
            "Cross-device accuracy regression",
            "Protocol-specific release validation",
        ],
        monitoring_capabilities=[
            "Sleep study ingest health",
            "Latency and confidence monitoring",
            "Tenant-level usage alerts",
        ],
    ),
    GatewayServiceCatalogEntry(
        key="fatigue-ai",
        label="Fatigue AI",
        port=8058,
        service_url=os.getenv("FATIGUE_AI_URL", "http://localhost:8058"),
        route="/api/services/fatigue-ai",
        description="Burnout and fatigue risk scoring from multimodal behavior and recovery inputs.",
        deployment_tier="research",
        api_interfaces=["rest", "graphql", "mcp"],
        mcp_servers=["voice-mcp", "wearable-mcp", "ai-gateway-mcp", "compliance-mcp"],
        development_capabilities=[
            "Voice and wearable feature fusion",
            "Burnout risk score calibration",
            "Research-first experimentation workflows",
        ],
        testing_capabilities=[
            "Fairness and false-alert validation",
            "Sensitive messaging policy checks",
            "Benchmark replay before governed rollout",
        ],
        monitoring_capabilities=[
            "High-risk signal concentration alerts",
            "Confidence drift tracking",
            "Engagement telemetry",
        ],
    ),
    GatewayServiceCatalogEntry(
        key="neuro-phenotyping",
        label="Neuro Phenotyping",
        port=8059,
        service_url=os.getenv("NEURO_PHENOTYPING_URL", "http://localhost:8059"),
        route="/api/services/neuro-phenotyping",
        description="Longitudinal baseline modeling, progression trends, and digital phenotypes.",
        deployment_tier="hybrid",
        api_interfaces=["rest", "graphql", "grpc", "mcp"],
        mcp_servers=["ehr-mcp", "research-mcp", "ai-gateway-mcp", "compliance-mcp"],
        development_capabilities=[
            "Baseline and progression model design",
            "Cohort and phenotype segmentation",
            "Research-to-clinical promotion controls",
        ],
        testing_capabilities=[
            "Multi-visit cohort replay",
            "Progression accuracy regression",
            "Cohort shift and stability validation",
        ],
        monitoring_capabilities=[
            "Phenotype distribution drift",
            "Sparse record alerts",
            "Longitudinal model stability monitoring",
        ],
    ),
    GatewayServiceCatalogEntry(
        key="multimodal-intelligence",
        label="Multimodal Intelligence",
        port=8060,
        service_url=os.getenv("MULTIMODAL_INTELLIGENCE_URL", "http://localhost:8060"),
        route="/api/services/multimodal-intelligence",
        description="Cross-modality fusion services for EEG, imaging, speech, motion, and wearables.",
        deployment_tier="hybrid",
        api_interfaces=["rest", "graphql", "grpc", "websocket", "mcp"],
        mcp_servers=["eeg-mcp", "imaging-mcp", "voice-mcp", "wearable-mcp", "ai-gateway-mcp"],
        development_capabilities=[
            "Shared fusion pipeline iteration",
            "Embedding and feature orchestration",
            "Provider-agnostic multimodal inference",
        ],
        testing_capabilities=[
            "Fusion benchmark pack replay",
            "Downstream consumer compatibility checks",
            "Missing-modality resilience validation",
        ],
        monitoring_capabilities=[
            "Modality availability tracking",
            "Fusion latency and error monitoring",
            "Downstream consumer health monitoring",
        ],
    ),
]
