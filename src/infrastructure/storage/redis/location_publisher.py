"""Redis Pub/Sub implementation of the location publisher port."""

import json
import logging
from collections.abc import AsyncIterator
from datetime import datetime, timezone

from redis.asyncio import Redis

from src.domain.entities.location import Coordinate
from src.domain.ports.location_publisher_port import LocationPublisherPort

logger = logging.getLogger(__name__)

# Channel prefix for per-bus location streams
_CHANNEL_PREFIX = "bus:stream:"


class RedisLocationPublisher(LocationPublisherPort):
    """Broadcasts bus location updates via Redis Pub/Sub.

    Channel format: bus:stream:{bus_id}
    Payload: JSON with bus_id, lat, lon, speed, heading, timestamp

    WebSocket handlers subscribe to specific bus channels to
    stream live positions to connected clients.
    """

    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    async def publish_location(
        self,
        bus_id: str,
        coordinate: Coordinate,
        speed: float | None = None,
        heading: float | None = None,
    ) -> None:
        channel = f"{_CHANNEL_PREFIX}{bus_id}"
        payload = json.dumps(
            {
                "bus_id": bus_id,
                "latitude": coordinate.latitude,
                "longitude": coordinate.longitude,
                "accuracy": coordinate.accuracy,
                "speed": speed,
                "heading": heading,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )
        receivers = await self._redis.publish(channel, payload)
        logger.debug(
            "Published location for bus %s to %d subscriber(s)", bus_id, receivers
        )

    async def subscribe(self, bus_id: str) -> AsyncIterator[dict]:
        """Subscribe to a bus's location channel.

        Yields parsed location dicts as they arrive.
        Caller is responsible for breaking the loop when done (e.g., WebSocket disconnect).
        """
        channel = f"{_CHANNEL_PREFIX}{bus_id}"
        pubsub = self._redis.pubsub()
        await pubsub.subscribe(channel)
        logger.debug("Subscribed to channel %s", channel)

        try:
            async for message in pubsub.listen():
                if message["type"] != "message":
                    continue
                data = json.loads(message["data"])
                yield data
        finally:
            await pubsub.unsubscribe(channel)
            await pubsub.aclose()
            logger.debug("Unsubscribed from channel %s", channel)
