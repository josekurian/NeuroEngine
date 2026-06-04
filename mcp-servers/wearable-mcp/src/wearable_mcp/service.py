from __future__ import annotations

from neuro_engine_fabric.wearables import WearableIngestBatch, WearableIngestionPipeline
from wearable_mcp.adapters import ADAPTER_REGISTRY
from wearable_mcp.models import AdapterNormalizationResult, WearableConnectionProfile


class WearableMCPService:
    def __init__(self, pipeline: WearableIngestionPipeline | None = None) -> None:
        self.pipeline = pipeline or WearableIngestionPipeline()

    def list_adapters(self) -> list[dict[str, object]]:
        return [adapter.manifest.model_dump() for adapter in ADAPTER_REGISTRY.values()]

    def normalize(
        self,
        vendor_key: str,
        payload: dict[str, object],
        profile: WearableConnectionProfile,
    ) -> AdapterNormalizationResult:
        adapter = ADAPTER_REGISTRY[vendor_key]
        return adapter.normalize_payload(payload, profile)

    def ingest(
        self,
        vendor_key: str,
        payload: dict[str, object],
        profile: WearableConnectionProfile,
    ) -> dict[str, object]:
        normalized = self.normalize(vendor_key, payload, profile)
        batch = WearableIngestBatch(
            adapter_key=normalized.adapter_key,
            patient_id=profile.patient_id,
            tenant_id=profile.tenant_id,
            facility_id=profile.facility_id,
            records=normalized.records,
        )
        receipt = self.pipeline.ingest(batch)
        events = self.pipeline.emit_events(batch)
        return {
            "normalized": normalized.model_dump(),
            "receipt": receipt.model_dump(),
            "events": [event.model_dump() for event in events],
        }
