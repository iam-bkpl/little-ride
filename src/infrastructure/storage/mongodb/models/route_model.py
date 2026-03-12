"""ODMantic model for Route."""

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID, uuid4

from odmantic import Field, Model

from src.domain.entities.route import Route, RouteStatus, RouteStop


class RouteDocument(Model):
    """MongoDB document model for Route."""

    model_config = {"collection": "routes"}

    uid: UUID = Field(default_factory=uuid4)
    name: str
    description: Optional[str] = None
    stops: list[dict[str, Any]] = Field(default_factory=list)
    status: str = RouteStatus.ACTIVE
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_entity(self) -> Route:
        route_stops = [
            RouteStop(
                stop_id=s["stop_id"],
                order=s["order"],
                estimated_minutes_from_start=s["estimated_minutes_from_start"],
            )
            for s in self.stops
        ]
        return Route(
            id=self.uid,
            name=self.name,
            description=self.description,
            stops=route_stops,
            status=RouteStatus(self.status),
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_entity(cls, entity: Route) -> "RouteDocument":
        stops_data = [
            {
                "stop_id": s.stop_id,
                "order": s.order,
                "estimated_minutes_from_start": s.estimated_minutes_from_start,
            }
            for s in entity.stops
        ]
        return cls(
            uid=entity.id,
            name=entity.name,
            description=entity.description,
            stops=stops_data,
            status=entity.status.value,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
