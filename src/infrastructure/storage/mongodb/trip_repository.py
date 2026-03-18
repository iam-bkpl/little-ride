"""MongoDB implementation of Trip repository port."""

from datetime import datetime, timezone

from odmantic import AIOEngine, query

from src.domain.entities.trip import Trip, TripStatus
from src.domain.ports.trip_repository_port import TripRepository
from src.infrastructure.storage.mongodb.models.trip_model import TripDocument


class MongoTripRepository(TripRepository):
    """MongoDB adapter for TripRepository port."""

    def __init__(self, engine: AIOEngine) -> None:
        self._engine = engine

    async def get_by_id(self, trip_id: str) -> Trip | None:
        doc = await self._engine.find_one(TripDocument, TripDocument.uid == trip_id)
        return doc.to_entity() if doc else None

    async def get_by_bus_id(self, bus_id: str) -> Trip | None:
        doc = await self._engine.find_one(
            TripDocument,
            query.and_(
                TripDocument.bus_id == bus_id,
                TripDocument.status == TripStatus.IN_PROGRESS,
            ),
        )
        return doc.to_entity() if doc else None

    async def save(self, trip: Trip) -> Trip:
        existing = await self._engine.find_one(
            TripDocument, TripDocument.uid == trip.id
        )
        if existing:
            existing.bus_id = trip.bus_id
            existing.route_id = trip.route_id
            existing.driver_id = trip.driver_id
            existing.status = trip.status.value
            existing.start_time = trip.start_time
            existing.end_time = trip.end_time
            if trip.current_location:
                from src.infrastructure.storage.mongodb.models.trip_model import (
                    _location_to_dict,
                )

                existing.current_location = _location_to_dict(trip.current_location)
            else:
                existing.current_location = None
            existing.locations_history = (
                [_location_to_dict(loc) for loc in trip.locations_history]
                if trip.locations_history
                else []
            )
            existing.updated_at = datetime.now(timezone.utc)
            await self._engine.save(existing)
            return existing.to_entity()

        doc = TripDocument.from_entity(trip)
        await self._engine.save(doc)
        return doc.to_entity()

    async def get_trip_history(self, bus_id: str, limit: int = 10) -> list[Trip]:
        docs = await self._engine.find(
            TripDocument,
            TripDocument.bus_id == bus_id,
            sort=TripDocument.created_at.desc(),  # type: ignore[attr-defined]
            limit=limit,
        )
        return [doc.to_entity() for doc in docs]
