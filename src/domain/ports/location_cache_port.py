"""Port for real-time bus location cache (Redis-backed)."""

from abc import ABC, abstractmethod

from src.domain.entities.location import Coordinate


class LocationCachePort(ABC):
    """Interface for ephemeral bus location storage.

    Stores the latest GPS position of each bus with a TTL.
    This is NOT for persistent history — that's LocationRepository (MongoDB).
    """

    @abstractmethod
    async def set_bus_location(
        self,
        bus_id: str,
        coordinate: Coordinate,
        speed: float | None = None,
        heading: float | None = None,
        ttl_seconds: int = 300,
    ) -> None:
        """Cache the latest bus location with TTL (default 5 min).

        If no update arrives within TTL, the bus is considered offline.
        """
        ...

    @abstractmethod
    async def get_bus_location(self, bus_id: str) -> dict | None:
        """Get the cached location for a bus.

        Returns dict with keys: latitude, longitude, speed, heading, timestamp
        or None if the bus has no cached location (expired or never set).
        """
        ...

    @abstractmethod
    async def delete_bus_location(self, bus_id: str) -> None:
        """Remove a bus location from cache (e.g., trip ended)."""
        ...

    @abstractmethod
    async def get_all_active_buses(self) -> list[str]:
        """Get IDs of all buses with a cached location (currently online)."""
        ...
