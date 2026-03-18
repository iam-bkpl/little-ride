"""Request / response schemas for route and stop endpoints."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CoordinateResponse(BaseModel):
    """Geographic coordinate."""

    model_config = ConfigDict(from_attributes=True)

    latitude: float
    longitude: float
    accuracy: float | None = None


class StopResponse(BaseModel):
    """Stop in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    coordinate: CoordinateResponse
    route_ids: list[str]
    created_at: datetime
    updated_at: datetime


class RouteStopResponse(BaseModel):
    """Inline stop reference within a route."""

    model_config = ConfigDict(from_attributes=True)

    stop_id: str
    order: int
    estimated_minutes_from_start: float


class RouteResponse(BaseModel):
    """Route in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    stops: list[RouteStopResponse]
    status: str
    created_at: datetime
    updated_at: datetime


class RouteDetailsResponse(BaseModel):
    """Route with resolved stops."""

    route: RouteResponse
    stops: list[StopResponse]


class FindNearbyStopsRequest(BaseModel):
    """Query params for nearby-stops search."""

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    radius_meters: float = Field(gt=0, le=50_000, default=1000)
