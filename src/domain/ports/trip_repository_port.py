from abc import ABC, abstractmethod

from src.domain.entities.trip import Trip


class TripRepository(ABC):
    """Port for trip persistence."""

    @abstractmethod
    async def get_by_id(self, trip_id: str) -> Trip | None:
        """Get trip by ID."""
        ...

    @abstractmethod
    async def get_by_bus_id(self, bus_id: str) -> Trip | None:
        """Get active trip for a bus."""
        ...

    @abstractmethod
    async def save(self, trip: Trip) -> Trip:
        """Save or update trip."""
        ...

    @abstractmethod
    async def get_trip_history(self, bus_id: str, limit: int = 10) -> list[Trip]:
        """Get trip history for a bus."""
        ...
