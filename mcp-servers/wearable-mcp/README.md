# Wearable MCP

This package scaffolds wearable connectivity adapters on top of the normalized multimodal fabric.

## Included adapter interfaces

- Apple HealthKit
- Android Health Connect
- Garmin Health
- WHOOP

## Architecture

- Normalized schema and ingest pipeline:
  `middleware/multimodal-fabric/src/neuro_engine_fabric/wearables.py`
- Adapter manifests and payload normalizers:
  `mcp-servers/wearable-mcp/src/wearable_mcp/adapters.py`
- Service facade for normalization and ingest:
  `mcp-servers/wearable-mcp/src/wearable_mcp/service.py`

## Current scope

- Adapter manifests and capability declarations
- Vendor payload normalization into a shared wearable contract
- In-memory ingest pipeline receipt and event emission
- Sample payload fixtures for manual experimentation and test replay

## Add a new vendor

1. Add a new `WearableVendor` enum value.
2. Implement a new adapter class extending `WearableAdapter`.
3. Map vendor payload fields into `NormalizedWearableRecord`.
4. Register the adapter in `ADAPTER_REGISTRY`.
5. Add one or more sample fixtures under `tests/fixtures/wearables/`.
6. Add adapter tests in `tests/test_wearable_mcp.py`.
