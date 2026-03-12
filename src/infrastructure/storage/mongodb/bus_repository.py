"""MongoDB implementation of Bus repository port."""

from datetime import datetime, timezone

from odmantic import AIOEngine

from src.domain.entities.bus import Bus
from src.domain.ports.bus_repository_port import BusRepository
from src.infrastructure.storage.mongodb.models.bus_model import BusDocument


class MongoBusRepository(BusRepository):
    """MongoDB adapter for BusRepository port."""

    def __init__(self, engine: AIOEngine) -> None:
        self._engine = engine

    async def get_by_id(self, bus_id: str) -> Bus | None:
        doc = await self._engine.find_one(
            BusDocument, BusDocument.uid == bus_id
        )
        return doc.to_entity() if doc else None

    async def get_all(self) -> list[Bus]:
        docs = await self._engine.find(BusDocument)
        return [doc.to_entity() for doc in docs]

    async def save(self, bus: Bus) -> Bus:
        existing = await self._engine.find_one(
            BusDocument, BusDocument.uid == bus.id
        )
        if existing:
            existing.registration_number = bus.registration_number
            existing.bus_model = bus.model
            existing.capacity = bus.capacity
            existing.status = bus.status.value
            existing.current_trip_id = bus.current_trip_id
            existing.updated_at = datetime.now(timezone.utc)
            await self._engine.save(existing)
            return existing.to_entity()

        doc = BusDocument.from_entity(bus)
        await self._engine.save(doc)
        return doc.to_entity()

    async def delete(self, bus_id: str) -> bool:
        doc = await self._engine.find_one(
            BusDocument, BusDocument.uid == bus_id
        )
        if not doc:
            return False
        await self._engine.delete(doc)
        return True
