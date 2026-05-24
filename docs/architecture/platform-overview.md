# NeuroEngine Platform Overview

## Mission

NeuroEngine is an enterprise neurological AI platform optimized for multimodal healthcare intelligence, longitudinal neurological modeling, and clinically governable AI workflows.

## Architectural stance

- OCI and Azure hybrid deployment
- Kubernetes-native service topology
- API gateway and service mesh at the edge
- Agent runtime and workflow orchestration in the middle tier
- Pluggable AI services behind a shared abstraction layer
- Event-driven multimodal ingestion and continuous processing
- Policy, audit, and observability embedded into the platform core

## Core layers

### Experience layer

- `frontend/neuro-web` for researcher and clinician workflows
- `frontend/neuro-mobile` for patient and caregiver experiences
- `frontend/clinician-console` for tele-neurology and care operations
- `frontend/shared-ui` for design system assets

### Gateway layer

- Kong for north-south routing and governance
- Envoy and Istio for traffic shaping and service-to-service policy
- GraphQL aggregation for frontend-specific composition

### Middleware core

- Service registry for platform capability discovery
- AI abstraction for provider-agnostic model access
- Event router for streaming and event distribution
- Memory layer for longitudinal context and retrieval
- Governance engine for policy, risk, audit, and usage controls
- Multimodal fabric for normalized access to EEG, wearables, imaging, speech, motion, and EHR sources

### Intelligence layer

- Domain AI microservices for wellness, seizure intelligence, pediatric biomarkers, sleep, fatigue, and phenotyping
- Workspace and task agents for research, clinical assistance, monitoring, and coordination
- MCP servers as integration backbone for tools and external systems

## Strategic moat

The durable platform advantage is not the UI surface. It is the combination of longitudinal neurological data, validated biomarkers, clinically useful multimodal pipelines, enterprise healthcare integrations, and governance-aware agent ecosystems.
