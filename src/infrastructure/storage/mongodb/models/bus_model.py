"""ODMantic model for Bus."""

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from odmantic import Field, Model

from src.domain.entities.bus import Bus, BusStatus


class BusDocument(Model):
    """MongoDB document model for Bus."""

    model_config = {"collection": "buses"}

    uid: UUID = Field(default_factory=uuid4)
    registration_number: str
    bus_model: str
    capacity: int
    status: str = BusStatus.INACTIVE
    current_trip_id: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_entity(self) -> Bus:
        return Bus(
            id=self.uid,
            registration_number=self.registration_number,
            model=self.bus_model,
            capacity=self.capacity,
            status=BusStatus(self.status),
            current_trip_id=self.current_trip_id,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_entity(cls, entity: Bus) -> "BusDocument":
        return cls(
            uid=entity.id,
            registration_number=entity.registration_number,
            bus_model=entity.model,
            capacity=entity.capacity,
            status=entity.status.value,
            current_trip_id=entity.current_trip_id,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
