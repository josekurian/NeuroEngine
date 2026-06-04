from neuro_engine_clinical.app_factory import create_clinical_service_app
from neuro_engine_clinical.models import ClinicalServiceDefinition

app = create_clinical_service_app(
    ClinicalServiceDefinition(
        key="neuro-phenotyping",
        name="Neuro Phenotyping Service",
        port=8059,
        route_prefix="/services/neuro-phenotyping",
        description="Longitudinal baseline modeling, progression trends, and phenotype assembly.",
        deployment_tier="hybrid",
        primary_modalities=["ehr", "behavioral", "wearables", "sleep"],
        primary_agents=["Neurology Research Agent", "Care Coordination Agent"],
        mcp_servers=["ehr-mcp", "research-mcp", "ai-gateway-mcp", "compliance-mcp"],
        tabs=["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets", "governance"],
        api_interfaces=["rest", "graphql", "grpc", "mcp"],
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
        monitoring_focus=["feature freshness", "baseline drift", "progression model consistency"],
    )
)
