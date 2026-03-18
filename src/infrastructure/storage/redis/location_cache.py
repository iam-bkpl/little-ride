"""Redis implementation of the location cache port."""

import json
import logging
from datetime import datetime, timezone

from redis.asyncio import Redis

from src.domain.entities.location import Coordinate
from src.domain.ports.location_cache_port import LocationCachePort

logger = logging.getLogger(__name__)

# Redis key prefix for bus locations
_KEY_PREFIX = "bus:location:"


class RedisLocationCache(LocationCachePort):
    """Stores the latest bus GPS position in Redis with TTL.

    Key format: bus:location:{bus_id}
    Value: JSON hash with lat, lon, speed, heading, timestamp
    TTL: configurable, defaults to 300s (5 min) — bus goes "offline" on expiry.
    """

    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    async def set_bus_location(
        self,
        bus_id: str,
        coordinate: Coordinate,
        speed: float | None = None,
        heading: float | None = None,
        ttl_seconds: int = 300,
    ) -> None:
        key = f"{_KEY_PREFIX}{bus_id}"
        payload = json.dumps(
            {
                "latitude": coordinate.latitude,
                "longitude": coordinate.longitude,
                "accuracy": coordinate.accuracy,
                "speed": speed,
                "heading": heading,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )
        await self._redis.setex(key, ttl_seconds, payload)
        logger.debug("Cached location for bus %s (TTL=%ds)", bus_id, ttl_seconds)

    async def get_bus_location(self, bus_id: str) -> dict | None:
        key = f"{_KEY_PREFIX}{bus_id}"
        raw = await self._redis.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    async def delete_bus_location(self, bus_id: str) -> None:
        key = f"{_KEY_PREFIX}{bus_id}"
        await self._redis.delete(key)

    async def get_all_active_buses(self) -> list[str]:
        """Scan for all bus:location:* keys and extract bus IDs."""
        prefix = _KEY_PREFIX
        bus_ids: list[str] = []
        async for key in self._redis.scan_iter(match=f"{prefix}*", count=100):
            # key is already a string (decode_responses=True)
            bus_id = key.removeprefix(prefix)
            bus_ids.append(bus_id)
        return bus_ids
