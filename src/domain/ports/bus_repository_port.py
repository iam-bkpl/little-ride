"""Repository port interfaces (abstract contracts)."""

from abc import ABC, abstractmethod

from src.domain.entities.bus import Bus


class BusRepository(ABC):
    """Port for bus persistence."""

    @abstractmethod
    async def get_by_id(self, bus_id: str) -> Bus | None:
        """Get bus by ID."""
        ...

    @abstractmethod
    async def get_all(self) -> list[Bus]:
        """Get all buses."""
        ...

    @abstractmethod
    async def save(self, bus: Bus) -> Bus:
        """Save or update bus."""
        ...

    @abstractmethod
    async def delete(self, bus_id: str) -> bool:
        """Delete bus."""
        ...
