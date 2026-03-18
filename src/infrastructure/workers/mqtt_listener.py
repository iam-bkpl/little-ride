"""MQTT listener that receives bus GPS updates from Mosquitto.

Subscribes to: bus/+/location
Payload format (JSON):
    {
        "bus_id": "abc-123",
        "latitude": 27.7172,
        "longitude": 85.3240,
        "speed": 12.5,
        "heading": 180.0,
        "accuracy": 5.0
    }

On each message:
    1. Cache the location in Redis (TTL-based, ephemeral)
    2. Broadcast via Redis Pub/Sub (for WebSocket live streaming)
    3. Enqueue ETA calculation + notification task via taskiq
"""

import asyncio
import json
import logging

import aiomqtt

from src.domain.entities.location import Coordinate
from src.domain.ports.location_cache_port import LocationCachePort
from src.domain.ports.location_publisher_port import LocationPublisherPort
from src.infrastructure.workers.tasks.process_location import process_bus_location

logger = logging.getLogger(__name__)


class MQTTListener:
    """Manages the MQTT connection and dispatches GPS messages."""

    def __init__(
        self,
        host: str,
        port: int,
        location_cache: LocationCachePort,
        location_publisher: LocationPublisherPort,
        topic_prefix: str = "bus",
        keepalive: int = 60,
    ) -> None:
        self._host = host
        self._port = port
        self._keepalive = keepalive
        self._topic = f"{topic_prefix}/+/location"
        self._cache = location_cache
        self._publisher = location_publisher
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        """Start the MQTT listener as a background task."""
        self._task = asyncio.create_task(self._listen(), name="mqtt-listener")
        logger.info("MQTT listener started (topic=%s)", self._topic)

    async def stop(self) -> None:
        """Cancel the background listener task."""
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            logger.info("MQTT listener stopped")

    async def _listen(self) -> None:
        """Connect to broker and process messages forever.

        Reconnects automatically on disconnect (aiomqtt handles this
        via the context manager — we wrap in a retry loop).
        """
        while True:
            try:
                async with aiomqtt.Client(
                    hostname=self._host,
                    port=self._port,
                    keepalive=self._keepalive,
                ) as client:
                    await client.subscribe(self._topic)
                    logger.info(
                        "Connected to MQTT broker %s:%d, subscribed to %s",
                        self._host,
                        self._port,
                        self._topic,
                    )
                    async for message in client.messages:
                        await self._handle_message(message)

            except aiomqtt.MqttError as e:
                logger.warning("MQTT connection lost: %s — reconnecting in 5s", e)
                await asyncio.sleep(5)
            except asyncio.CancelledError:
                logger.info("MQTT listener cancelled")
                return

    async def _handle_message(self, message: aiomqtt.Message) -> None:
        """Parse a GPS message and dispatch to cache + publisher."""
        try:
            payload = json.loads(message.payload)

            bus_id = payload.get("bus_id")
            latitude = payload.get("latitude")
            longitude = payload.get("longitude")

            if not bus_id or latitude is None or longitude is None:
                logger.warning("Invalid MQTT payload (missing fields): %s", payload)
                return

            coordinate = Coordinate(
                latitude=latitude,
                longitude=longitude,
                accuracy=payload.get("accuracy"),
            )
            speed = payload.get("speed")
            heading = payload.get("heading")

            # 1. Cache in Redis (5-min TTL)
            await self._cache.set_bus_location(
                bus_id=bus_id,
                coordinate=coordinate,
                speed=speed,
                heading=heading,
            )

            # 2. Broadcast for live WebSocket subscribers
            await self._publisher.publish_location(
                bus_id=bus_id,
                coordinate=coordinate,
                speed=speed,
                heading=heading,
            )

            # 3. Enqueue ETA calculation + notification task via taskiq
            await process_bus_location.kiq(
                bus_id=bus_id,
                latitude=latitude,
                longitude=longitude,
                speed=speed,
                heading=heading,
            )

            logger.debug(
                "Processed GPS update: bus=%s lat=%.6f lon=%.6f speed=%s",
                bus_id,
                latitude,
                longitude,
                speed,
            )

        except json.JSONDecodeError:
            logger.warning("Invalid JSON from MQTT: %s", message.payload)
        except Exception:
            logger.exception("Error handling MQTT message")
