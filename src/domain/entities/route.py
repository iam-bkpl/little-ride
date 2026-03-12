"""Route entity representing a bus route with ordered stops."""

from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class RouteStatus(StrEnum):
    """Route operational status."""

    ACTIVE = "active"
    INACTIVE = "inactive"


class RouteStop(BaseModel):
    """A stop within a route, with ordering and estimated time offset."""

    model_config = ConfigDict(from_attributes=True)

    stop_id: str
    order: int = Field(ge=0)
    estimated_minutes_from_start: float = Field(ge=0)


class Route(BaseModel):
    """Bus route with an ordered sequence of stops."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    name: str
    description: str | None = None
    stops: list[RouteStop] = Field(default_factory=list)
    status: RouteStatus = RouteStatus.ACTIVE

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
