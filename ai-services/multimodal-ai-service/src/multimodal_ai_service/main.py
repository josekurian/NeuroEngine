from neuro_engine_clinical.app_factory import create_clinical_service_app
from neuro_engine_clinical.models import ClinicalServiceDefinition

app = create_clinical_service_app(
    ClinicalServiceDefinition(
        key="multimodal-intelligence",
        name="Multimodal Intelligence Service",
        port=8060,
        route_prefix="/services/multimodal-intelligence",
        description="Cross-modality fusion across EEG, imaging, speech, motion, and wearables.",
        deployment_tier="hybrid",
        primary_modalities=["eeg", "imaging", "speech", "motion", "wearables"],
        primary_agents=["Neurology Research Agent", "Seizure Analysis Agent"],
        mcp_servers=["eeg-mcp", "imaging-mcp", "voice-mcp", "wearable-mcp", "ai-gateway-mcp"],
        tabs=["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets", "governance"],
        api_interfaces=["rest", "graphql", "grpc", "websocket", "mcp"],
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
        monitoring_focus=["fusion pipeline latency", "multimodal ingestion health", "cross-signal validation quality"],
    )
)
