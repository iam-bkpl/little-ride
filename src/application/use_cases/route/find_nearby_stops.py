"""Use case: find stops near a geographic coordinate."""

from src.application.dto.route import FindNearbyStopsInput
from src.domain.entities.stop import Stop
from src.domain.ports.stop_repository_port import StopRepository


class FindNearbyStops:
    """Find all stops within a given radius of a coordinate.

    Uses the StopRepository geospatial query (2dsphere index).
    """

    def __init__(self, stop_repository: StopRepository) -> None:
        self._stop_repo = stop_repository

    async def execute(self, input_dto: FindNearbyStopsInput) -> list[Stop]:
        return await self._stop_repo.get_nearby(
            latitude=input_dto.latitude,
            longitude=input_dto.longitude,
            radius_meters=input_dto.radius_meters,
        )
