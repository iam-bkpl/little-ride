"""ODMantic model for Stop with GeoJSON 2dsphere support."""

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID, uuid4

from odmantic import Field, Index, Model

from src.domain.entities.location import Coordinate
from src.domain.entities.stop import Stop


class StopDocument(Model):
    """MongoDB document model for Stop.

    Uses GeoJSON Point format for the `location` field to support
    MongoDB 2dsphere geospatial indexes and $nearSphere queries.
    """

    model_config = {
        "collection": "stops",
        "indexes": lambda: [
            Index(StopDocument.location, index_type="2dsphere"),
        ],
    }

    uid: UUID = Field(default_factory=uuid4)
    name: str
    # GeoJSON Point: {"type": "Point", "coordinates": [longitude, latitude]}
    location: dict[str, Any] = Field(default_factory=dict)
    accuracy: Optional[float] = None
    route_ids: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_entity(self) -> Stop:
        coords = self.location.get("coordinates", [0, 0])
        return Stop(
            id=self.uid,
            name=self.name,
            coordinate=Coordinate(
                latitude=coords[1],
                longitude=coords[0],
                accuracy=self.accuracy,
            ),
            route_ids=self.route_ids,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_entity(cls, entity: Stop) -> "StopDocument":
        return cls(
            uid=entity.id,
            name=entity.name,
            location={
                "type": "Point",
                "coordinates": [
                    entity.coordinate.longitude,
                    entity.coordinate.latitude,
                ],
            },
            accuracy=entity.coordinate.accuracy,
            route_ids=entity.route_ids,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
