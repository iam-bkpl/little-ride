"""Location entity for real-time tracking."""

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class Coordinate(BaseModel):
    """Geographic coordinate value object."""

    model_config = ConfigDict(from_attributes=True)

    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    accuracy: float | None = None  # in meters


class Location(BaseModel):
    """Location entity representing a point in space-time."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    coordinate: Coordinate
    timestamp: datetime
    altitude: float | None = None
    speed: float | None = Field(default=None, ge=0)  # in m/s
    heading: float | None = Field(default=None, ge=0, le=360)  # in degrees
