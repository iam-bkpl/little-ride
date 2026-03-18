"""Route and stop endpoints — details and geospatial search."""

from fastapi import APIRouter, Depends, Query

from src.application.dto.route import FindNearbyStopsInput
from src.application.use_cases.route.find_nearby_stops import FindNearbyStops
from src.application.use_cases.route.get_route_details import GetRouteDetails
from src.config.container import ApplicationContainer
from src.presentation.api.dependencies import get_container
from src.presentation.api.v1.schemas.common import ApiResponse
from src.presentation.api.v1.schemas.routes import (
    RouteDetailsResponse,
    RouteResponse,
    StopResponse,
)

router = APIRouter(prefix="/routes", tags=["routes"])


@router.get("", response_model=ApiResponse[list[RouteResponse]])
async def list_routes(
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[list[RouteResponse]]:
    repo = container.route_repository()
    routes = await repo.get_all()
    return ApiResponse(data=[RouteResponse.model_validate(r) for r in routes])


@router.get("/stops/nearby", response_model=ApiResponse[list[StopResponse]])
async def find_nearby_stops(
    latitude: float = Query(ge=-90, le=90),
    longitude: float = Query(ge=-180, le=180),
    radius_meters: float = Query(gt=0, le=50_000, default=1000),
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[list[StopResponse]]:
    use_case = FindNearbyStops(stop_repository=container.stop_repository())
    stops = await use_case.execute(
        FindNearbyStopsInput(
            latitude=latitude,
            longitude=longitude,
            radius_meters=radius_meters,
        )
    )
    return ApiResponse(data=[StopResponse.model_validate(s) for s in stops])


@router.get("/{route_id}", response_model=ApiResponse[RouteDetailsResponse])
async def get_route_details(
    route_id: str,
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[RouteDetailsResponse]:
    use_case = GetRouteDetails(
        route_repository=container.route_repository(),
        stop_repository=container.stop_repository(),
    )
    details = await use_case.execute(route_id)
    return ApiResponse(
        data=RouteDetailsResponse(
            route=RouteResponse.model_validate(details.route),
            stops=[StopResponse.model_validate(s) for s in details.stops],
        )
    )
