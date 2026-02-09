"""Trip entity representing a bus journey."""

from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from src.domain.entities.location import Location


class TripStatus(StrEnum):
    """Trip status enumeration using modern StrEnum."""

    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Trip(BaseModel):
    """Trip entity representing a bus journey."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    bus_id: str
    route_id: str
    driver_id: str
    status: TripStatus = TripStatus.SCHEDULED

    start_time: datetime | None = None
    end_time: datetime | None = None
    current_location: Location | None = None

    locations_history: list[Location] = Field(default_factory=list)

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
