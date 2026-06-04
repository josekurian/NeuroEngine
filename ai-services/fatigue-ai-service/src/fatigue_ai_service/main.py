from neuro_engine_clinical.app_factory import create_clinical_service_app
from neuro_engine_clinical.models import ClinicalServiceDefinition

app = create_clinical_service_app(
    ClinicalServiceDefinition(
        key="fatigue-ai",
        name="Fatigue AI Service",
        port=8058,
        route_prefix="/services/fatigue-ai",
        description="Fatigue risk, burnout indicators, and adaptive intervention planning.",
        deployment_tier="research",
        primary_modalities=["speech", "wearables", "workflow", "sleep"],
        primary_agents=["Burnout Risk Agent", "Neuro-Wellness Coach"],
        mcp_servers=["voice-mcp", "wearable-mcp", "ai-gateway-mcp", "compliance-mcp"],
        tabs=["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "governance"],
        api_interfaces=["rest", "graphql", "mcp"],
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
        monitoring_focus=["speech signal quality", "burnout risk scoring precision", "intervention feedback loop health"],
    )
)
