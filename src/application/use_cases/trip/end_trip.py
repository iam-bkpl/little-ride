"""Use case: end an active trip."""

from datetime import datetime, timezone

from src.application.dto.trip import EndTripInput
from src.domain.entities.trip import Trip, TripStatus
from src.domain.exceptions.core import TripNotFoundError
from src.domain.ports.location_cache_port import LocationCachePort
from src.domain.ports.trip_repository_port import TripRepository


class EndTrip:
    """End an active trip, mark it as completed, and purge cached location."""

    def __init__(
        self,
        trip_repository: TripRepository,
        location_cache: LocationCachePort,
    ) -> None:
        self._trip_repo = trip_repository
        self._location_cache = location_cache

    async def execute(self, input_dto: EndTripInput) -> Trip:
        trip = await self._trip_repo.get_by_id(input_dto.trip_id)
        if trip is None:
            raise TripNotFoundError(f"Trip {input_dto.trip_id} not found")

        if trip.status != TripStatus.IN_PROGRESS:
            raise TripNotFoundError(
                f"Trip {input_dto.trip_id} is not active (status={trip.status})"
            )

        trip.status = TripStatus.COMPLETED
        trip.end_time = datetime.now(timezone.utc)

        saved_trip = await self._trip_repo.save(trip)

        # Purge ephemeral bus location from Redis
        await self._location_cache.delete_bus_location(trip.bus_id)

        return saved_trip
