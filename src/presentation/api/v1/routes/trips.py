"""Trip endpoints — start and end trips (driver-only)."""

from fastapi import APIRouter, Depends

from src.application.dto.trip import EndTripInput, StartTripInput
from src.application.use_cases.trip.end_trip import EndTrip
from src.application.use_cases.trip.start_trip import StartTrip
from src.config.container import ApplicationContainer
from src.domain.entities.user import Driver
from src.presentation.api.dependencies import get_container, get_current_driver
from src.presentation.api.v1.schemas.common import ApiResponse
from src.presentation.api.v1.schemas.trips import StartTripRequest, TripResponse

router = APIRouter(prefix="/trips", tags=["trips"])


@router.post("", response_model=ApiResponse[TripResponse], status_code=201)
async def start_trip(
    body: StartTripRequest,
    driver: Driver = Depends(get_current_driver),
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[TripResponse]:
    use_case = StartTrip(
        trip_repository=container.trip_repository(),
        bus_repository=container.bus_repository(),
        route_repository=container.route_repository(),
    )
    trip = await use_case.execute(
        StartTripInput(
            bus_id=body.bus_id,
            route_id=body.route_id,
            driver_id=str(driver.id),
        )
    )
    return ApiResponse(data=TripResponse.model_validate(trip))


@router.post("/{trip_id}/end", response_model=ApiResponse[TripResponse])
async def end_trip(
    trip_id: str,
    driver: Driver = Depends(get_current_driver),
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[TripResponse]:
    use_case = EndTrip(
        trip_repository=container.trip_repository(),
        location_cache=container.location_cache(),
    )
    trip = await use_case.execute(EndTripInput(trip_id=trip_id))
    return ApiResponse(data=TripResponse.model_validate(trip))
