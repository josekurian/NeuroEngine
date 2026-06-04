from neuro_engine_clinical.app_factory import create_clinical_service_app
from neuro_engine_clinical.models import ClinicalServiceDefinition

app = create_clinical_service_app(
    ClinicalServiceDefinition(
        key="pediatric-biomarkers",
        name="Pediatric Biomarker Service",
        port=8056,
        route_prefix="/services/pediatric-biomarkers",
        description="Pediatric anomaly detection and longitudinal biomarker tracking.",
        deployment_tier="hybrid",
        primary_modalities=["sleep", "wearables", "ehr", "behavioral"],
        primary_agents=["Pediatric Monitoring Agent", "Clinical Documentation Agent"],
        mcp_servers=["wearable-mcp", "sleep-mcp", "ehr-mcp", "compliance-mcp"],
        tabs=["overview", "development", "testing", "monitoring", "agents", "mcp", "api", "workflows", "datasets", "governance"],
        api_interfaces=["rest", "graphql", "websocket", "mcp"],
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
        monitoring_focus=["cohort drift", "alert precision", "sleep pattern deviation quality"],
    )
)
