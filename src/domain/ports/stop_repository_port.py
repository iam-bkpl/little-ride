from abc import ABC, abstractmethod

from src.domain.entities.stop import Stop


class StopRepository(ABC):
    """Port for stop persistence."""

    @abstractmethod
    async def get_by_id(self, stop_id: str) -> Stop | None:
        """Get stop by ID."""
        ...

    @abstractmethod
    async def get_by_route_id(self, route_id: str) -> list[Stop]:
        """Get all stops for a route."""
        ...

    @abstractmethod
    async def get_nearby(
        self, latitude: float, longitude: float, radius_meters: float
    ) -> list[Stop]:
        """Get stops within a radius of a coordinate (geospatial query)."""
        ...

    @abstractmethod
    async def save(self, stop: Stop) -> Stop:
        """Save or update a stop."""
        ...

    @abstractmethod
    async def delete(self, stop_id: str) -> bool:
        """Delete a stop by ID."""
        ...
