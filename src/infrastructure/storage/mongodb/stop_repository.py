"""MongoDB implementation of Stop repository port with geospatial queries."""

from datetime import datetime, timezone
from typing import Any

from odmantic import AIOEngine

from src.domain.entities.stop import Stop
from src.domain.ports.stop_repository_port import StopRepository
from src.infrastructure.storage.mongodb.models.stop_model import StopDocument


class MongoStopRepository(StopRepository):
    """MongoDB adapter for StopRepository port.

    Uses MongoDB $nearSphere with 2dsphere index for geospatial proximity queries.
    """

    def __init__(self, engine: AIOEngine) -> None:
        self._engine = engine

    async def _ensure_geo_index(self) -> None:
        """Ensure 2dsphere index exists on location field."""
        collection = self._engine.get_collection(StopDocument)
        await collection.create_index([("location", "2dsphere")])

    async def get_by_id(self, stop_id: str) -> Stop | None:
        doc = await self._engine.find_one(
            StopDocument, StopDocument.uid == stop_id
        )
        return doc.to_entity() if doc else None

    async def get_by_route_id(self, route_id: str) -> list[Stop]:
        collection = self._engine.get_collection(StopDocument)
        cursor = collection.find({"route_ids": route_id})
        docs: list[Stop] = []
        async for raw in cursor:
            doc = StopDocument(**raw)
            docs.append(doc.to_entity())
        return docs

    async def get_nearby(
        self, latitude: float, longitude: float, radius_meters: float
    ) -> list[Stop]:
        """Find stops within radius_meters of the given coordinate.

        Uses MongoDB $nearSphere with $maxDistance for spherical geometry.
        Requires a 2dsphere index on the `location` field.
        """
        await self._ensure_geo_index()

        collection = self._engine.get_collection(StopDocument)
        geo_query: dict[str, Any] = {
            "location": {
                "$nearSphere": {
                    "$geometry": {
                        "type": "Point",
                        "coordinates": [longitude, latitude],
                    },
                    "$maxDistance": radius_meters,
                }
            }
        }
        cursor = collection.find(geo_query)
        results: list[Stop] = []
        async for raw in cursor:
            doc = StopDocument(**raw)
            results.append(doc.to_entity())
        return results

    async def save(self, stop: Stop) -> Stop:
        await self._ensure_geo_index()

        existing = await self._engine.find_one(
            StopDocument, StopDocument.uid == stop.id
        )
        if existing:
            existing.name = stop.name
            existing.location = {
                "type": "Point",
                "coordinates": [
                    stop.coordinate.longitude,
                    stop.coordinate.latitude,
                ],
            }
            existing.accuracy = stop.coordinate.accuracy
            existing.route_ids = stop.route_ids
            existing.updated_at = datetime.now(timezone.utc)
            await self._engine.save(existing)
            return existing.to_entity()

        doc = StopDocument.from_entity(stop)
        await self._engine.save(doc)
        return doc.to_entity()

    async def delete(self, stop_id: str) -> bool:
        doc = await self._engine.find_one(
            StopDocument, StopDocument.uid == stop_id
        )
        if not doc:
            return False
        await self._engine.delete(doc)
        return True
