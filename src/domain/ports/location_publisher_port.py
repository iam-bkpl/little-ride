"""Port for real-time location broadcast (pub/sub)."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from src.domain.entities.location import Coordinate


class LocationPublisherPort(ABC):
    """Interface for broadcasting bus location updates.

    Publishers push updates; subscribers (e.g., WebSocket handlers)
    receive them in real time.
    """

    @abstractmethod
    async def publish_location(
        self,
        bus_id: str,
        coordinate: Coordinate,
        speed: float | None = None,
        heading: float | None = None,
    ) -> None:
        """Broadcast a bus location update to all subscribers."""
        ...

    @abstractmethod
    async def subscribe(self, bus_id: str) -> AsyncIterator[dict]:
        """Subscribe to location updates for a specific bus.

        Yields dicts with keys: bus_id, latitude, longitude, speed, heading, timestamp.
        Used by WebSocket handlers to stream live positions to clients.
        """
        ...
