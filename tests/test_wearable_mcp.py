import json
from datetime import UTC, datetime
from pathlib import Path

from neuro_engine_fabric.wearables import WearableIngestBatch, WearableIngestionPipeline, WearableVendor
from wearable_mcp.service import WearableMCPService
from wearable_mcp.models import WearableConnectionProfile


FIXTURES = Path(__file__).resolve().parent / "fixtures" / "wearables"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def build_profile(vendor: WearableVendor) -> WearableConnectionProfile:
    return WearableConnectionProfile(
        vendor=vendor,
        account_id=f"{vendor.value}-account",
        patient_id="patient-wearable-001",
        tenant_id="sandbox-hospital",
        facility_id="main-campus",
        scopes=["sleep", "heart_rate", "recovery"],
        connected_at=datetime.now(UTC),
    )


def test_wearable_mcp_lists_adapter_manifests() -> None:
    service = WearableMCPService()

    manifests = service.list_adapters()

    assert len(manifests) == 4
    assert {item["vendor"] for item in manifests} == {
        "apple-healthkit",
        "health-connect",
        "garmin",
        "whoop",
    }


def test_apple_healthkit_normalization() -> None:
    service = WearableMCPService()

    result = service.normalize(
        "apple-healthkit",
        load_fixture("apple-healthkit-sleep.json"),
        build_profile(WearableVendor.APPLE_HEALTHKIT),
    )

    assert result.adapter_key == "apple-healthkit-adapter"
    assert len(result.records) == 2
    assert result.records[0].signal_type.value == "sleep.session.v1"


def test_health_connect_normalization() -> None:
    service = WearableMCPService()

    result = service.normalize(
        "health-connect",
        load_fixture("health-connect-sleep-spo2.json"),
        build_profile(WearableVendor.HEALTH_CONNECT),
    )

    assert result.vendor == WearableVendor.HEALTH_CONNECT
    assert {record.signal_type.value for record in result.records} == {
        "sleep.session.v1",
        "spo2.measurement.v1",
    }


def test_garmin_ingest_pipeline_receipt() -> None:
    service = WearableMCPService()

    result = service.ingest(
        "garmin",
        load_fixture("garmin-recovery.json"),
        build_profile(WearableVendor.GARMIN),
    )

    assert result["receipt"]["total_records"] == 2
    assert len(result["events"]) == 2
    assert result["events"][0]["topic"].startswith("wearables.")


def test_whoop_normalization_and_pipeline_record_listing() -> None:
    pipeline = WearableIngestionPipeline()
    service = WearableMCPService(pipeline=pipeline)
    normalized = service.normalize(
        "whoop",
        load_fixture("whoop-recovery.json"),
        build_profile(WearableVendor.WHOOP),
    )
    batch = WearableIngestBatch(
        adapter_key=normalized.adapter_key,
        patient_id="patient-wearable-001",
        tenant_id="sandbox-hospital",
        facility_id="main-campus",
        records=normalized.records,
    )

    receipt = pipeline.ingest(batch)
    records = pipeline.list_records("patient-wearable-001")

    assert receipt.total_records == 2
    assert len(records) == 2
    assert records[0].device_vendor == WearableVendor.WHOOP
