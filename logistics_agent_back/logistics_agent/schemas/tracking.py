"""Pydantic models for tracking, annexes, pickup and volume endpoints."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Tracking
# ---------------------------------------------------------------------------

class TrackingEvent(BaseModel):
    """A single tracking event in a shipment timeline."""

    timestamp: str = Field("", description="ISO-8601 datetime of the event")
    location: str = Field("", description="Location description")
    status: str = Field("", description="Status code / label")
    description: str = Field("", description="Human-readable event description")


class TrackingResponse(BaseModel):
    """Full tracking result for one shipment."""

    order_number: str = ""
    waybill_number: str = ""
    current_status: str = ""
    events: List[TrackingEvent] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Annexes (attachments)
# ---------------------------------------------------------------------------

class AnnexInfo(BaseModel):
    """Metadata for a single order attachment / annex."""

    file_name: str = ""
    file_url: str = ""
    file_type: str = ""
    upload_time: str = ""


# ---------------------------------------------------------------------------
# Pickup
# ---------------------------------------------------------------------------

class PickupInfo(BaseModel):
    """Pickup / collection details for an order."""

    pickup_date: str = ""
    pickup_time: str = ""
    pickup_location: str = ""
    handler: str = ""
    notes: str = ""


# ---------------------------------------------------------------------------
# Volume (actual measured dimensions)
# ---------------------------------------------------------------------------

class VolumeDetail(BaseModel):
    """Actual measured volume details for a package."""

    child_number: str = ""
    actual_weight: str = ""
    actual_length: str = ""
    actual_width: str = ""
    actual_height: str = ""
    volumetric_weight: str = ""
