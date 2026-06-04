# NeuroEngine

NeuroEngine is a modular, healthcare-grade, multimodal AI platform for neurological AI experimentation, seizure prediction augmentation, pediatric digital biomarkers, neuro-wellness copilots, remote neurological monitoring, AI sleep analytics, and continuous neurological phenotyping.

This repository is structured as an enterprise platform starter for OCI and Azure hybrid deployment, Kubernetes-native microservices, agentic AI orchestration, MCP server integrations, and multimodal AI pipelines.

## Platform pillars

- Modular AI capabilities deployed as independently evolvable services
- HIPAA/FHIR-first security, interoperability, and auditability
- Agent-native workflow orchestration with MCP-based tool integrations
- Streaming-first neurological event processing
- Multimodal data fabric spanning EEG, wearables, imaging, speech, motion, and EHR data
- Provider abstraction across OpenAI, Azure OpenAI, and future frontier model endpoints

## Repository layout

- `frontend/` experience surfaces for clinicians, patients, copilots, and administrators
- `gateway/` API gateway, service mesh, and GraphQL aggregation
- `middleware/` platform core including registry, AI abstraction, eventing, memory, governance, and data fabric
- `ai-services/` pluggable neurological intelligence services
- `agents/` persistent workspace agents and task-oriented clinical/monitoring agents
- `workflows/` orchestration assets for Temporal, n8n, Airflow, and Kafka Streams
- `mcp-servers/` MCP integration servers for healthcare and device ecosystems
- `data-platform/` foundational stateful services and storage patterns
- `infra/` Terraform, Kubernetes, Helm, OCI, and Azure deployment assets
- `observability/` metrics, logs, traces, and dashboards
- `security/` identity, secrets, policy, and audit controls
- `sdk/` client SDKs
- `docs/` architecture, API, compliance, and deployment guidance

## Starter components included

- Shared Python workspace for backend services
- AI provider abstraction with OpenAI and Azure OpenAI adapters
- Service registry FastAPI starter for platform service discovery
- Local development stack for PostgreSQL, Redis, Kafka, and Temporal
- Initial Kubernetes namespace topology
- Architecture and compliance documentation for enterprise platform direction
- Frontend clinical service workspace definitions with separate menus, pages, and tabs for development, testing, and monitoring
- Enterprise hospital expansion documentation covering API, MCP, agent teams, and governance boundaries
- React clinical workspace shell with a left-side service menu
- FastAPI API gateway and seven container-ready clinical AI service starters

## Clinical AI service list

| Service | Purpose | Frontend route | Port |
| --- | --- | --- | --- |
| Neuro-Wellness AI | Recovery, stress, and behavioral guidance | `/services/neuro-wellness` | `8054` |
| Seizure Intelligence | EEG anomaly detection and seizure-risk workflows | `/services/seizure-intelligence` | `8055` |
| Pediatric Biomarkers | Pediatric monitoring and anomaly tracking | `/services/pediatric-biomarkers` | `8056` |
| Sleep Analytics | Sleep staging and circadian forecasting | `/services/sleep-analytics` | `8057` |
| Fatigue AI | Burnout and fatigue scoring | `/services/fatigue-ai` | `8058` |
| Neuro Phenotyping | Longitudinal phenotype and baseline modeling | `/services/neuro-phenotyping` | `8059` |
| Multimodal Intelligence | Cross-modality fusion across EEG, imaging, speech, and wearables | `/services/multimodal-intelligence` | `8060` |

## Local port plan

- `8051` neuro web frontend
- `8052` API gateway
- `8053` service registry
- `8054` neuro-wellness service
- `8055` seizure intelligence service
- `8056` pediatric biomarker service
- `8057` sleep analytics service
- `8058` fatigue AI service
- `8059` neuro phenotyping service
- `8060` multimodal intelligence service
- `8061` PostgreSQL
- `8062` Redis
- `8063` Kafka
- `8064` Temporal
- `8066` semantic preparation service
- `8067` agent orchestration service
- `8068` OpenAI ToolBox gateway

## Quick start

1. Create a virtual environment and install backend dependencies.
2. Copy `.env.example` to `.env` and fill in secrets.
3. Start local infrastructure with `docker compose up -d`.
4. Run the service registry with `uvicorn service_registry.main:app --reload --app-dir middleware/service-registry/src --port 8053`.
5. Run the gateway with `uvicorn neuro_gateway.main:app --reload --app-dir gateway/api-gateway/src --port 8052`.
6. Run the frontend with `npm run dev` from `frontend/neuro-web`.

## Initial priorities

- Implement FHIR-aware identity and gateway controls
- Expand the model abstraction into a policy-governed AI gateway
- Define event contracts for EEG, wearable, sleep, and clinical document ingestion
- Stand up the first clinical workflows for seizure escalation and pediatric sleep analytics
- Add validation, test coverage, and deployment automation per service

## Documentation rule

- Strategic platform documentation should be maintained in Markdown and exported as `.docx` artifacts for business and hospital stakeholder sharing
- The current consolidated Word deliverable is `docs/architecture/NeuroEngine-Architecture-Package.docx`
