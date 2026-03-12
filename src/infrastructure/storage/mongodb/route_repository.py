"""MongoDB implementation of Route repository port."""

from datetime import datetime, timezone

from odmantic import AIOEngine

from src.domain.entities.route import Route
from src.domain.ports.route_repository_port import RouteRepository
from src.infrastructure.storage.mongodb.models.route_model import RouteDocument


class MongoRouteRepository(RouteRepository):
    """MongoDB adapter for RouteRepository port."""

    def __init__(self, engine: AIOEngine) -> None:
        self._engine = engine

    async def get_by_id(self, route_id: str) -> Route | None:
        doc = await self._engine.find_one(
            RouteDocument, RouteDocument.uid == route_id
        )
        return doc.to_entity() if doc else None

    async def get_all(self) -> list[Route]:
        docs = await self._engine.find(RouteDocument)
        return [doc.to_entity() for doc in docs]

    async def save(self, route: Route) -> Route:
        existing = await self._engine.find_one(
            RouteDocument, RouteDocument.uid == route.id
        )
        if existing:
            existing.name = route.name
            existing.description = route.description
            existing.stops = [
                {
                    "stop_id": s.stop_id,
                    "order": s.order,
                    "estimated_minutes_from_start": s.estimated_minutes_from_start,
                }
                for s in route.stops
            ]
            existing.status = route.status.value
            existing.updated_at = datetime.now(timezone.utc)
            await self._engine.save(existing)
            return existing.to_entity()

        doc = RouteDocument.from_entity(route)
        await self._engine.save(doc)
        return doc.to_entity()

    async def delete(self, route_id: str) -> bool:
        doc = await self._engine.find_one(
            RouteDocument, RouteDocument.uid == route_id
        )
        if not doc:
            return False
        await self._engine.delete(doc)
        return True
