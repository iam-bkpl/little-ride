from abc import ABC, abstractmethod

from src.domain.entities.route import Route


class RouteRepository(ABC):
    """Port for route persistence."""

    @abstractmethod
    async def get_by_id(self, route_id: str) -> Route | None:
        """Get route by ID."""
        ...

    @abstractmethod
    async def get_all(self) -> list[Route]:
        """Get all routes."""
        ...

    @abstractmethod
    async def save(self, route: Route) -> Route:
        """Save or update a route."""
        ...

    @abstractmethod
    async def delete(self, route_id: str) -> bool:
        """Delete a route by ID."""
        ...
