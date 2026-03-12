"""ODMantic model for Trip."""

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID, uuid4

from odmantic import Field, Model

from src.domain.entities.location import Coordinate, Location
from src.domain.entities.trip import Trip, TripStatus


def _location_to_dict(loc: Location) -> dict[str, Any]:
    return {
        "id": str(loc.id),
        "coordinate": {
            "latitude": loc.coordinate.latitude,
            "longitude": loc.coordinate.longitude,
            "accuracy": loc.coordinate.accuracy,
        },
        "timestamp": loc.timestamp.isoformat(),
        "altitude": loc.altitude,
        "speed": loc.speed,
        "heading": loc.heading,
    }


def _dict_to_location(data: dict[str, Any]) -> Location:
    return Location(
        id=data["id"],
        coordinate=Coordinate(**data["coordinate"]),
        timestamp=datetime.fromisoformat(data["timestamp"]),
        altitude=data.get("altitude"),
        speed=data.get("speed"),
        heading=data.get("heading"),
    )


class TripDocument(Model):
    """MongoDB document model for Trip."""

    model_config = {"collection": "trips"}

    uid: UUID = Field(default_factory=uuid4)
    bus_id: str
    route_id: str
    driver_id: str
    status: str = TripStatus.SCHEDULED
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    current_location: Optional[dict[str, Any]] = None
    locations_history: list[dict[str, Any]] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_entity(self) -> Trip:
        current_loc = (
            _dict_to_location(self.current_location)
            if self.current_location
            else None
        )
        history = [_dict_to_location(loc) for loc in self.locations_history]

        return Trip(
            id=self.uid,
            bus_id=self.bus_id,
            route_id=self.route_id,
            driver_id=self.driver_id,
            status=TripStatus(self.status),
            start_time=self.start_time,
            end_time=self.end_time,
            current_location=current_loc,
            locations_history=history,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_entity(cls, entity: Trip) -> "TripDocument":
        current_loc = (
            _location_to_dict(entity.current_location)
            if entity.current_location
            else None
        )
        history = [_location_to_dict(loc) for loc in entity.locations_history]

        return cls(
            uid=entity.id,
            bus_id=entity.bus_id,
            route_id=entity.route_id,
            driver_id=entity.driver_id,
            status=entity.status.value,
            start_time=entity.start_time,
            end_time=entity.end_time,
            current_location=current_loc,
            locations_history=history,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
