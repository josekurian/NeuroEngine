from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from neuro_engine_fabric.wearables import NormalizedWearableRecord, WearableVendor


class AdapterCapability(BaseModel):
    name: str
    description: str


class WearableConnectionProfile(BaseModel):
    vendor: WearableVendor
    account_id: str
    patient_id: str
    tenant_id: str
    facility_id: str
    scopes: list[str] = Field(default_factory=list)
    connected_at: datetime


class AdapterNormalizationResult(BaseModel):
    adapter_key: str
    vendor: WearableVendor
    records: list[NormalizedWearableRecord]


class WearableAdapterManifest(BaseModel):
    key: str
    vendor: WearableVendor
    display_name: str
    capabilities: list[AdapterCapability]
    supported_signals: list[str]
