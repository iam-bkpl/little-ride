"""Location entity for real-time tracking."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class Coordinate(BaseModel):
    """Geographic coordinate value object."""

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy: float | None = None


class Location(BaseModel):
    """Location entity representing a point in space-time."""

    model_config = ConfigDict(from_attributes=True)

    id: str | None = None
    coordinate: Coordinate
    timestamp: datetime = Field(default_factory=datetime.now)
    altitude: float | None = None
    speed: float | None = Field(None, ge=0)
    heading: float | None = Field(None, ge=0, le=360)
