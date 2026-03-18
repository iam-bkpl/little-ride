"""Request / response schemas for bus endpoints."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class BusResponse(BaseModel):
    """Bus in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    registration_number: str
    model: str
    capacity: int
    status: str
    current_trip_id: str | None
    created_at: datetime
    updated_at: datetime
