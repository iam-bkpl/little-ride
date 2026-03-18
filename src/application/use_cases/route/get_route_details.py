"""Use case: get route details with resolved stops."""

from pydantic import BaseModel, ConfigDict

from src.domain.entities.route import Route
from src.domain.entities.stop import Stop
from src.domain.exceptions.core import RouteNotFoundError
from src.domain.ports.route_repository_port import RouteRepository
from src.domain.ports.stop_repository_port import StopRepository


class RouteDetails(BaseModel):
    """Route with fully resolved stop entities."""

    model_config = ConfigDict(from_attributes=True)

    route: Route
    stops: list[Stop]


class GetRouteDetails:
    """Fetch a route and resolve all its stops into full entities."""

    def __init__(
        self,
        route_repository: RouteRepository,
        stop_repository: StopRepository,
    ) -> None:
        self._route_repo = route_repository
        self._stop_repo = stop_repository

    async def execute(self, route_id: str) -> RouteDetails:
        route = await self._route_repo.get_by_id(route_id)
        if route is None:
            raise RouteNotFoundError(f"Route {route_id} not found")

        stops: list[Stop] = []
        for route_stop in route.stops:
            stop = await self._stop_repo.get_by_id(route_stop.stop_id)
            if stop is not None:
                stops.append(stop)

        return RouteDetails(route=route, stops=stops)
