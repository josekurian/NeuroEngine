# AI Clinical Services

## Current service list

| Service | Route | Tier | Development | Testing | Monitoring |
| --- | --- | --- | --- | --- | --- |
| Neuro-Wellness AI | `/services/neuro-wellness` | hybrid | Prompt/policy iteration, personalization, deployment toggles | Patient journey replay, safety validation, regression baselines | Engagement telemetry, policy exceptions, tenant usage |
| Seizure Intelligence | `/services/seizure-intelligence` | clinical | Feature engineering, threshold management, escalation logic | EEG replay, sensitivity regression, clinician-gated promotion | Event throughput, drift alerts, escalation monitoring |
| Pediatric Biomarkers | `/services/pediatric-biomarkers` | hybrid | Age-aware pipelines, trend scoring, clinician templates | Fairness validation, longitudinal replay, signoff checks | Data sparsity alerts, drift tracking, review queue health |
| Sleep Analytics | `/services/sleep-analytics` | hybrid | Stage iteration, device routing, circadian tuning | Study replay, cross-device regression, protocol validation | Ingest health, latency/confidence, tenant alerts |
| Fatigue AI | `/services/fatigue-ai` | research | Voice/wearable fusion, calibration, experimentation | Fairness validation, messaging checks, benchmark replay | High-risk alerts, confidence drift, engagement telemetry |
| Neuro Phenotyping | `/services/neuro-phenotyping` | hybrid | Baseline modeling, segmentation, promotion controls | Multi-visit replay, progression regression, stability validation | Distribution drift, sparse records, model stability |
| Multimodal Intelligence | `/services/multimodal-intelligence` | hybrid | Fusion pipeline iteration, embeddings, provider-agnostic inference | Benchmark replay, compatibility checks, resilience validation | Modality availability, latency/errors, downstream health |

## Backend shape

- Every service exposes `/health`, `/service-info`, `/workspace`, `/capabilities`, and lane-specific endpoints for `development`, `testing`, and `monitoring`.
- The API gateway exposes the service catalog, interface inventory, gateway route mappings, and lane summaries.
- Docker Compose can run each service as an independent container for local development and integration.
