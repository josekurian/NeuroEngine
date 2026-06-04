# NeuroEngine API Gateway OpenAPI Guide

## Purpose

The gateway documentation at `http://localhost:8052/docs` is generated from the FastAPI OpenAPI schema. The schema now includes endpoint groups, summaries, descriptions, local server URLs, practical request examples, and practical response examples for the API surfaces used by the NeuroEngine frontend.

## Main API groups

- Health: gateway runtime status.
- Authentication: local administrator sign-in aliases.
- Catalog: service catalog, capability lanes, gateway route contracts, and service workspace URLs.
- Runtime Samples: seeded clinical AI service examples.
- Wearables: adapter discovery, wearable fixture listing, and sample ingestion.
- Data Preparation: dataset registry, pipeline activities, run creation, run preview, entity summaries, audit trail, and canonical bundles.
- Data Intake: intake readiness, intake job creation, and intake human review.
- Data Profiling: dataset profiling and quality reports.
- Semantic Classification: canonical mapping reports and ontology optimization candidates.
- Entity Resolution: linkage, harmonization, canonical preview, and bundle-readiness reports.
- Human Review: input and output verification gates for pipeline activities.
- AI Agent Orchestration: agent catalog, Responses API dry-run payload previews, run history, hosted tool options, and cloud expansion targets.

## Recommended testing flow in Swagger UI

1. `GET /health`
2. `POST /api/auth/admin/sign-in`
3. `GET /api/data-preparation/datasets`
4. `GET /api/data-preparation/datasets/{dataset_id}/intake-readiness`
5. `POST /api/data-preparation/intake/jobs`
6. `POST /api/data-preparation/intake/jobs/{intake_id}/review`
7. `POST /api/data-preparation/profiling/reports`
8. `POST /api/data-preparation/classification/reports`
9. `POST /api/data-preparation/entity-resolution/reports`
10. `POST /api/data-preparation/runs/preview`
11. `POST /api/data-preparation/runs`
12. `POST /api/data-preparation/runs/{run_id}/activities/{activity_key}/verify-input`
13. `POST /api/data-preparation/runs/{run_id}/activities/{activity_key}/verify-output`
14. `GET /api/data-preparation/runs/{run_id}/audit`
15. `GET /api/data-preparation/runs/{run_id}/canonical-bundle`
16. `GET /api/ai-agents/catalog`
17. `POST /api/ai-agents/runs/preview`
18. `POST /api/ai-agents/runs`
19. `GET /api/ai-agents/runs`

## Sample request families now embedded in OpenAPI

- Administrator sign-in examples using the seeded local admin account.
- Dataset run examples for full runs and skipped optional activities.
- Intake examples for Synthea and openFDA.
- Profiling examples for CMS Synthetic RIF and MIMIC-IV Demo.
- Classification examples for CMS Synthetic RIF and strict MIMIC-IV mapping review.
- Entity resolution examples for claims and critical-care datasets.
- Human review examples for approve, reject, and changes-requested decisions.
- AI agent orchestration examples for data preparation, research documentation review, remote MCP connector preview, dry-run storage, and execute-mode readiness checks.

## AI agent documentation coverage

The Swagger UI includes examples for these agent workflows:

- Data Preparation Orchestrator: plans governed profiling, semantic classification, entity resolution, and bundle-readiness steps.
- Research Assistant: reviews dataset documentation, license notes, data dictionaries, and study protocols using file-search style inputs.
- Reviewer Copilot: prepares human-in-the-loop review prompts for activity input and output gates.
- Insight Generation Agent: drafts governed insight hypotheses from approved preparation outputs.
- Remote MCP Preview: documents how future FHIR, DICOM, Snowflake, Databricks, cloud storage, and public data portal connectors can be represented without embedding credentials in examples.

All password and credential examples must remain masked. Use placeholder server URLs and never publish live API keys, bearer tokens, patient identifiers, or private connector secrets in `/docs`.

## Operational note

The Swagger UI is generated from the running gateway process. After changing OpenAPI details, restart the gateway on `http://localhost:8052` so `/docs` and `/openapi.json` show the latest documentation.
