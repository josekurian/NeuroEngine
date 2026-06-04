from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime
from enum import Enum

from pydantic import BaseModel, Field


class WearableVendor(str, Enum):
    APPLE_HEALTHKIT = "apple-healthkit"
    HEALTH_CONNECT = "health-connect"
    GARMIN = "garmin"
    WHOOP = "whoop"


class WearableSignalType(str, Enum):
    SLEEP_SESSION = "sleep.session.v1"
    HEART_RATE = "heart_rate.stream.v1"
    HRV = "hrv.window.v1"
    RECOVERY_SCORE = "recovery.score.v1"
    ACTIVITY_WORKOUT = "activity.workout.v1"
    SPO2 = "spo2.measurement.v1"
    TEMPERATURE = "temperature.measurement.v1"
    RESPIRATION = "respiration.rate.v1"


class WearableProvenance(BaseModel):
    source_record_id: str
    source_device_id: str
    source_payload_version: str = "v1"
    ingestion_batch_id: str


class NormalizedWearableRecord(BaseModel):
    patient_id: str
    tenant_id: str
    facility_id: str
    device_vendor: WearableVendor
    device_model: str
    source_type: str
    signal_type: WearableSignalType
    recorded_at: datetime
    received_at: datetime
    timezone: str
    value: float
    unit: str
    quality_score: float = Field(..., ge=0, le=1)
    consent_scope: list[str] = Field(default_factory=list)
    tags: dict[str, str] = Field(default_factory=dict)
    provenance: WearableProvenance


class WearableIngestBatch(BaseModel):
    adapter_key: str
    patient_id: str
    tenant_id: str
    facility_id: str
    records: list[NormalizedWearableRecord]


class WearableStreamWindow(BaseModel):
    signal_type: WearableSignalType
    record_count: int
    latest_recorded_at: datetime | None
    average_quality_score: float


class WearableIngestReceipt(BaseModel):
    adapter_key: str
    patient_id: str
    tenant_id: str
    facility_id: str
    total_records: int
    signal_windows: list[WearableStreamWindow]
    accepted_at: datetime


class WearableEventEnvelope(BaseModel):
    topic: str
    key: str
    record: NormalizedWearableRecord


class WearableIngestionPipeline:
    """In-memory ingest pipeline contract for normalized wearable records."""

    def __init__(self) -> None:
        self._records: list[NormalizedWearableRecord] = []

    def ingest(self, batch: WearableIngestBatch) -> WearableIngestReceipt:
        self._records.extend(batch.records)
        grouped: dict[WearableSignalType, list[NormalizedWearableRecord]] = defaultdict(list)
        for record in batch.records:
            grouped[record.signal_type].append(record)

        windows = [
            WearableStreamWindow(
                signal_type=signal_type,
                record_count=len(records),
                latest_recorded_at=max(record.recorded_at for record in records),
                average_quality_score=round(sum(record.quality_score for record in records) / len(records), 3),
            )
            for signal_type, records in grouped.items()
        ]
        return WearableIngestReceipt(
            adapter_key=batch.adapter_key,
            patient_id=batch.patient_id,
            tenant_id=batch.tenant_id,
            facility_id=batch.facility_id,
            total_records=len(batch.records),
            signal_windows=sorted(windows, key=lambda item: item.signal_type.value),
            accepted_at=datetime.now(UTC),
        )

    def list_records(self, patient_id: str | None = None) -> list[NormalizedWearableRecord]:
        if patient_id is None:
            return list(self._records)
        return [record for record in self._records if record.patient_id == patient_id]

    def emit_events(self, batch: WearableIngestBatch) -> list[WearableEventEnvelope]:
        return [
            WearableEventEnvelope(
                topic=f"wearables.{record.signal_type.value}",
                key=f"{record.device_vendor.value}:{record.provenance.source_record_id}",
                record=record,
            )
            for record in batch.records
        ]
