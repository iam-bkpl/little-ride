"""Location entity for real-time tracking."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class Coordinate(BaseModel):
    """Geographic coordinate value object."""

    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    accuracy: Optional[float] = None  # in meters


class Location(BaseModel):
    """Location entity representing a point in space-time."""

    id: Optional[str] = None
    coordinate: Coordinate
    timestamp: datetime
    altitude: Optional[float] = None
    speed: Optional[float] = None  # in m/s
    heading: Optional[float] = None  # in degrees

    class Config:
        from_attributes = True
