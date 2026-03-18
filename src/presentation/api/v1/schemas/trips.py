"""Request / response schemas for trip endpoints."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class StartTripRequest(BaseModel):
    """POST /trips body."""

    bus_id: str
    route_id: str


class EndTripRequest(BaseModel):
    """POST /trips/{trip_id}/end body (empty — trip_id is in the path)."""


class TripResponse(BaseModel):
    """Trip in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    bus_id: str
    route_id: str
    driver_id: str
    status: str
    start_time: datetime | None
    end_time: datetime | None
    created_at: datetime
    updated_at: datetime
