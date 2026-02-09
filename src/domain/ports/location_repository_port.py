from abc import ABC, abstractmethod

from src.domain.entities.location import Location


class LocationRepository(ABC):
    """Port for location persistence."""

    @abstractmethod
    async def save(self, location: Location) -> Location:
        """Save location."""
        ...

    @abstractmethod
    async def get_recent_locations(
        self, trip_id: str, limit: int = 100
    ) -> list[Location]:
        """Get recent locations for a trip."""
        ...
