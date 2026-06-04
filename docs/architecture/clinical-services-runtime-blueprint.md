# Clinical Services Runtime Blueprint

## Frontend workspace model

The `neuro-web` frontend exposes every AI clinical service as an independent workspace under `/services/*`.

Each workspace includes:

- A dedicated left-nav menu entry
- A service-specific route
- Tabs for development, testing, and monitoring
- Additional operational tabs for agents, MCP, API, workflows, datasets, and governance where appropriate

## Service list and port plan

| Service | Frontend route | Backend container | Host port |
| --- | --- | --- | --- |
| Neuro-Wellness AI | `/services/neuro-wellness` | `neuro-wellness-service` | `8054` |
| Seizure Intelligence | `/services/seizure-intelligence` | `seizure-intelligence-service` | `8055` |
| Pediatric Biomarkers | `/services/pediatric-biomarkers` | `pediatric-biomarker-service` | `8056` |
| Sleep Analytics | `/services/sleep-analytics` | `sleep-analytics-service` | `8057` |
| Fatigue AI | `/services/fatigue-ai` | `fatigue-ai-service` | `8058` |
| Neuro Phenotyping | `/services/neuro-phenotyping` | `neuro-phenotyping-service` | `8059` |
| Multimodal Intelligence | `/services/multimodal-intelligence` | `multimodal-ai-service` | `8060` |

## Shared local port map

- `8051` neuro web frontend
- `8052` API gateway
- `8053` service registry
- `8054` to `8060` clinical AI services
- `8061` PostgreSQL
- `8062` Redis
- `8063` Kafka
- `8064` Temporal

## Backend interface model

### API Gateway

- Port `8052`
- Exposes service catalog, interface metadata, and service discovery entrypoints
- Intended as the hospital-facing control layer for auth, tenancy, audit, and traffic governance

### Service Registry

- Port `8053`
- Holds discoverable platform services and MCP endpoints

### Clinical service containers

Each clinical service is a separate FastAPI application with:

- `/health`
- `/service-info`
- `/workspace`

This keeps development, testing, and operational rollout isolated by service boundary.

## Development stance

- Frontend routes and tabs can evolve independently per service
- Backend service logic can be expanded without changing unrelated services
- Gateway policy and hospital integration controls stay centralized while service behavior remains modular
