# Event Router

This component is the streaming ingress and event distribution backbone for NeuroEngine.

Planned responsibilities:

- Normalize multimodal events from EEG, wearables, sleep, imaging, motion, and EHR systems
- Publish domain events into Kafka topics
- Fan out to workflow engines, AI services, audit sinks, and real-time monitoring pipelines
- Enforce event contracts, schema evolution, and provenance tagging

Recommended next implementation steps:

1. Define canonical event schemas under `middleware/event-router/src/event_router/contracts`.
2. Add a producer interface for inbound MCP servers and device connectors.
3. Add a consumer layer for workflow triggers and governance hooks.
