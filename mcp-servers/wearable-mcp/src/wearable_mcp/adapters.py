from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import UTC, datetime

from neuro_engine_fabric.wearables import (
    NormalizedWearableRecord,
    WearableProvenance,
    WearableSignalType,
    WearableVendor,
)
from wearable_mcp.models import (
    AdapterCapability,
    AdapterNormalizationResult,
    WearableAdapterManifest,
    WearableConnectionProfile,
)


def _iso_to_dt(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


class WearableAdapter(ABC):
    manifest: WearableAdapterManifest

    @abstractmethod
    def normalize_payload(
        self,
        payload: dict[str, object],
        profile: WearableConnectionProfile,
    ) -> AdapterNormalizationResult:
        raise NotImplementedError

    def _base_record(
        self,
        *,
        profile: WearableConnectionProfile,
        source_record_id: str,
        source_device_id: str,
        source_type: str,
        signal_type: WearableSignalType,
        recorded_at: str,
        value: float,
        unit: str,
        quality_score: float,
        tags: dict[str, str] | None = None,
    ) -> NormalizedWearableRecord:
        return NormalizedWearableRecord(
            patient_id=profile.patient_id,
            tenant_id=profile.tenant_id,
            facility_id=profile.facility_id,
            device_vendor=profile.vendor,
            device_model=(tags or {}).get("device_model", "unknown"),
            source_type=source_type,
            signal_type=signal_type,
            recorded_at=_iso_to_dt(recorded_at),
            received_at=datetime.now(UTC),
            timezone=(tags or {}).get("timezone", "UTC"),
            value=value,
            unit=unit,
            quality_score=quality_score,
            consent_scope=profile.scopes,
            tags=tags or {},
            provenance=WearableProvenance(
                source_record_id=source_record_id,
                source_device_id=source_device_id,
                source_payload_version="v1",
                ingestion_batch_id=f"{self.manifest.key}-batch",
            ),
        )


class AppleHealthKitAdapter(WearableAdapter):
    manifest = WearableAdapterManifest(
        key="apple-healthkit-adapter",
        vendor=WearableVendor.APPLE_HEALTHKIT,
        display_name="Apple HealthKit Adapter",
        capabilities=[
            AdapterCapability(name="sleep-import", description="Normalize sleep summaries from HealthKit."),
            AdapterCapability(name="heart-rate-import", description="Normalize heart rate samples from HealthKit."),
        ],
        supported_signals=[WearableSignalType.SLEEP_SESSION.value, WearableSignalType.HEART_RATE.value],
    )

    def normalize_payload(self, payload: dict[str, object], profile: WearableConnectionProfile) -> AdapterNormalizationResult:
        records = [
            self._base_record(
                profile=profile,
                source_record_id=str(item["sample_id"]),
                source_device_id=str(item["device_id"]),
                source_type="healthkit",
                signal_type=WearableSignalType(item["signal_type"]),
                recorded_at=str(item["recorded_at"]),
                value=float(item["value"]),
                unit=str(item["unit"]),
                quality_score=float(item.get("quality_score", 0.95)),
                tags={
                    "device_model": str(item.get("device_model", "Apple Watch")),
                    "timezone": str(item.get("timezone", "UTC")),
                },
            )
            for item in payload["samples"]
        ]
        return AdapterNormalizationResult(adapter_key=self.manifest.key, vendor=profile.vendor, records=records)


class HealthConnectAdapter(WearableAdapter):
    manifest = WearableAdapterManifest(
        key="health-connect-adapter",
        vendor=WearableVendor.HEALTH_CONNECT,
        display_name="Android Health Connect Adapter",
        capabilities=[
            AdapterCapability(name="sleep-import", description="Normalize sleep sessions from Health Connect."),
            AdapterCapability(name="spo2-import", description="Normalize SpO2 samples from Health Connect."),
        ],
        supported_signals=[WearableSignalType.SLEEP_SESSION.value, WearableSignalType.SPO2.value],
    )

    def normalize_payload(self, payload: dict[str, object], profile: WearableConnectionProfile) -> AdapterNormalizationResult:
        records = [
            self._base_record(
                profile=profile,
                source_record_id=str(item["record_id"]),
                source_device_id=str(item["device_uid"]),
                source_type="health-connect",
                signal_type=WearableSignalType(item["signal_type"]),
                recorded_at=str(item["recorded_at"]),
                value=float(item["value"]),
                unit=str(item["unit"]),
                quality_score=float(item.get("quality_score", 0.92)),
                tags={
                    "device_model": str(item.get("device_model", "Android wearable")),
                    "timezone": str(item.get("timezone", "UTC")),
                },
            )
            for item in payload["records"]
        ]
        return AdapterNormalizationResult(adapter_key=self.manifest.key, vendor=profile.vendor, records=records)


class GarminAdapter(WearableAdapter):
    manifest = WearableAdapterManifest(
        key="garmin-adapter",
        vendor=WearableVendor.GARMIN,
        display_name="Garmin Health Adapter",
        capabilities=[
            AdapterCapability(name="recovery-import", description="Normalize recovery and HRV metrics from Garmin."),
            AdapterCapability(name="activity-import", description="Normalize workouts from Garmin."),
        ],
        supported_signals=[WearableSignalType.RECOVERY_SCORE.value, WearableSignalType.HRV.value, WearableSignalType.ACTIVITY_WORKOUT.value],
    )

    def normalize_payload(self, payload: dict[str, object], profile: WearableConnectionProfile) -> AdapterNormalizationResult:
        records = [
            self._base_record(
                profile=profile,
                source_record_id=str(item["summary_id"]),
                source_device_id=str(item["device_id"]),
                source_type="garmin",
                signal_type=WearableSignalType(item["signal_type"]),
                recorded_at=str(item["recorded_at"]),
                value=float(item["value"]),
                unit=str(item["unit"]),
                quality_score=float(item.get("quality_score", 0.94)),
                tags={
                    "device_model": str(item.get("device_model", "Garmin")),
                    "timezone": str(item.get("timezone", "UTC")),
                },
            )
            for item in payload["summaries"]
        ]
        return AdapterNormalizationResult(adapter_key=self.manifest.key, vendor=profile.vendor, records=records)


class WhoopAdapter(WearableAdapter):
    manifest = WearableAdapterManifest(
        key="whoop-adapter",
        vendor=WearableVendor.WHOOP,
        display_name="WHOOP Adapter",
        capabilities=[
            AdapterCapability(name="recovery-import", description="Normalize WHOOP recovery and strain metrics."),
            AdapterCapability(name="respiration-import", description="Normalize WHOOP respiratory signals."),
        ],
        supported_signals=[
            WearableSignalType.RECOVERY_SCORE.value,
            WearableSignalType.RESPIRATION.value,
            WearableSignalType.HRV.value,
        ],
    )

    def normalize_payload(self, payload: dict[str, object], profile: WearableConnectionProfile) -> AdapterNormalizationResult:
        records = [
            self._base_record(
                profile=profile,
                source_record_id=str(item["cycle_id"]),
                source_device_id=str(item["device_id"]),
                source_type="whoop",
                signal_type=WearableSignalType(item["signal_type"]),
                recorded_at=str(item["recorded_at"]),
                value=float(item["value"]),
                unit=str(item["unit"]),
                quality_score=float(item.get("quality_score", 0.93)),
                tags={
                    "device_model": str(item.get("device_model", "WHOOP")),
                    "timezone": str(item.get("timezone", "UTC")),
                },
            )
            for item in payload["cycles"]
        ]
        return AdapterNormalizationResult(adapter_key=self.manifest.key, vendor=profile.vendor, records=records)


ADAPTER_REGISTRY: dict[str, WearableAdapter] = {
    "apple-healthkit": AppleHealthKitAdapter(),
    "health-connect": HealthConnectAdapter(),
    "garmin": GarminAdapter(),
    "whoop": WhoopAdapter(),
}
