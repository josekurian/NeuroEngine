from __future__ import annotations

from collections import defaultdict

from pydantic import BaseModel

from neuro_engine_fabric.wearables import NormalizedWearableRecord, WearableSignalType


class WearableIngestSummary(BaseModel):
    service_key: str
    patient_id: str
    total_records: int
    signal_counts: dict[str, int]
    insights: list[str]


class WearableConsumerStore:
    def __init__(self, service_key: str) -> None:
        self.service_key = service_key
        self._records: list[NormalizedWearableRecord] = []

    def ingest(self, records: list[NormalizedWearableRecord]) -> WearableIngestSummary:
        self._records.extend(records)
        counts: dict[str, int] = defaultdict(int)
        for record in records:
            counts[record.signal_type.value] += 1

        insights: list[str] = []
        if any(record.signal_type == WearableSignalType.SLEEP_SESSION and record.value < 6 for record in records):
            insights.append("Low sleep duration detected from wearable ingest.")
        if any(record.signal_type == WearableSignalType.RECOVERY_SCORE and record.value < 60 for record in records):
            insights.append("Recovery score below target threshold.")
        if any(record.signal_type == WearableSignalType.HRV and record.value < 35 for record in records):
            insights.append("Reduced HRV window detected.")
        if any(record.signal_type == WearableSignalType.SPO2 and record.value < 94 for record in records):
            insights.append("SpO2 variability should be reviewed.")

        patient_id = records[0].patient_id if records else "unknown"
        return WearableIngestSummary(
            service_key=self.service_key,
            patient_id=patient_id,
            total_records=len(records),
            signal_counts=dict(counts),
            insights=insights or ["No immediate wearable concerns detected."],
        )

    def list_records(self, patient_id: str | None = None) -> list[NormalizedWearableRecord]:
        if patient_id is None:
            return list(self._records)
        return [record for record in self._records if record.patient_id == patient_id]
