"""ETA calculation service for bus-to-stop proximity estimation."""

import logging
import math

from src.application.dto.location import BusLocationUpdate, ETAResult, StopETA
from src.domain.entities.location import Coordinate
from src.domain.entities.route import Route
from src.domain.entities.trip import TripStatus
from src.domain.exceptions.core import RouteNotFoundError
from src.domain.ports.route_repository_port import RouteRepository
from src.domain.ports.stop_repository_port import StopRepository
from src.domain.ports.trip_repository_port import TripRepository

logger = logging.getLogger(__name__)

# Earth's radius in meters
_EARTH_RADIUS_M = 6_371_000.0

# Default average bus speed when actual speed is unavailable (m/s ≈ 25 km/h)
_DEFAULT_BUS_SPEED_MS = 7.0


def haversine_distance(coord_a: Coordinate, coord_b: Coordinate) -> float:
    """Calculate the great-circle distance between two coordinates in meters.

    Uses the Haversine formula. This is a straight-line approximation and
    can be swapped for a routing API (OSRM / Google Maps) for road-distance
    accuracy.
    """
    lat1 = math.radians(coord_a.latitude)
    lat2 = math.radians(coord_b.latitude)
    dlat = math.radians(coord_b.latitude - coord_a.latitude)
    dlon = math.radians(coord_b.longitude - coord_a.longitude)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return _EARTH_RADIUS_M * c


def estimate_eta_minutes(distance_meters: float, speed_ms: float | None) -> float:
    """Convert distance to estimated travel time in minutes.

    Falls back to a default average bus speed when no speed is provided.
    This function is the single point to replace with a more sophisticated
    routing/traffic-aware estimator later.
    """
    effective_speed = speed_ms if speed_ms and speed_ms > 0 else _DEFAULT_BUS_SPEED_MS
    return (distance_meters / effective_speed) / 60.0


class ETAService:
    """Calculates ETAs from a bus's current position to its upcoming stops."""

    def __init__(
        self,
        trip_repository: TripRepository,
        route_repository: RouteRepository,
        stop_repository: StopRepository,
    ) -> None:
        self._trip_repo = trip_repository
        self._route_repo = route_repository
        self._stop_repo = stop_repository

    async def calculate_etas(self, update: BusLocationUpdate) -> ETAResult | None:
        """Calculate ETAs for a bus to each upcoming stop on its active trip.

        Returns None if the bus has no active trip (not an error — the bus
        may simply be off-duty).

        Raises:
            TripNotFoundError: if the trip referenced by the bus cannot be loaded.
            RouteNotFoundError: if the route for the active trip is missing.
        """
        trip = await self._trip_repo.get_by_bus_id(update.bus_id)

        if trip is None or trip.status != TripStatus.IN_PROGRESS:
            logger.debug("Bus %s has no active trip — skipping ETA", update.bus_id)
            return None

        route = await self._route_repo.get_by_id(trip.route_id)
        if route is None:
            raise RouteNotFoundError(
                f"Route {trip.route_id} not found for trip {trip.id}"
            )

        bus_coord = Coordinate(latitude=update.latitude, longitude=update.longitude)

        stop_etas = await self._compute_stop_etas(route, bus_coord, update.speed)

        return ETAResult(
            bus_id=update.bus_id,
            trip_id=str(trip.id),
            route_id=trip.route_id,
            stop_etas=stop_etas,
        )

    async def _compute_stop_etas(
        self,
        route: Route,
        bus_coord: Coordinate,
        speed: float | None,
    ) -> list[StopETA]:
        """Compute distance and ETA from the bus to each stop on the route."""
        stop_etas: list[StopETA] = []

        for route_stop in route.stops:
            stop = await self._stop_repo.get_by_id(route_stop.stop_id)
            if stop is None:
                logger.warning(
                    "Stop %s on route %s not found — skipping",
                    route_stop.stop_id,
                    route.id,
                )
                continue

            distance = haversine_distance(bus_coord, stop.coordinate)
            eta = estimate_eta_minutes(distance, speed)

            stop_etas.append(
                StopETA(
                    stop_id=route_stop.stop_id,
                    stop_name=stop.name,
                    distance_meters=distance,
                    eta_minutes=round(eta, 2),
                )
            )

        return stop_etas
