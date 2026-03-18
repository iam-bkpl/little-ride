"""Use case: start a new trip."""

from datetime import datetime, timezone

from src.application.dto.trip import StartTripInput
from src.domain.entities.trip import Trip, TripStatus
from src.domain.exceptions.core import (
    BusNotFoundError,
    RouteNotFoundError,
    TripAlreadyActiveError,
)
from src.domain.ports.bus_repository_port import BusRepository
from src.domain.ports.route_repository_port import RouteRepository
from src.domain.ports.trip_repository_port import TripRepository


class StartTrip:
    """Start a new trip for a bus on a route, driven by a specific driver.

    Validates that the bus exists, the route exists, and the bus
    does not already have an active (IN_PROGRESS) trip.
    """

    def __init__(
        self,
        trip_repository: TripRepository,
        bus_repository: BusRepository,
        route_repository: RouteRepository,
    ) -> None:
        self._trip_repo = trip_repository
        self._bus_repo = bus_repository
        self._route_repo = route_repository

    async def execute(self, input_dto: StartTripInput) -> Trip:
        bus = await self._bus_repo.get_by_id(input_dto.bus_id)
        if bus is None:
            raise BusNotFoundError(f"Bus {input_dto.bus_id} not found")

        route = await self._route_repo.get_by_id(input_dto.route_id)
        if route is None:
            raise RouteNotFoundError(f"Route {input_dto.route_id} not found")

        existing_trip = await self._trip_repo.get_by_bus_id(input_dto.bus_id)
        if existing_trip is not None:
            raise TripAlreadyActiveError(
                f"Bus {input_dto.bus_id} already has an active trip: {existing_trip.id}"
            )

        trip = Trip(
            bus_id=input_dto.bus_id,
            route_id=input_dto.route_id,
            driver_id=input_dto.driver_id,
            status=TripStatus.IN_PROGRESS,
            start_time=datetime.now(timezone.utc),
        )

        return await self._trip_repo.save(trip)
