"""Bus entity."""

from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class BusStatus(StrEnum):
    """Bus operational status using modern StrEnum."""

    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    INACTIVE = "inactive"


class Bus(BaseModel):
    """Bus entity."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    registration_number: str
    model: str
    capacity: int = Field(gt=0)  # Ensures a bus can actually hold people
    status: BusStatus = BusStatus.INACTIVE
    current_trip_id: str | None = None

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
