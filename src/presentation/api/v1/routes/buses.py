"""Bus endpoints — list and status."""

from fastapi import APIRouter, Depends

from src.config.container import ApplicationContainer
from src.domain.exceptions.core import BusNotFoundError
from src.presentation.api.dependencies import get_container
from src.presentation.api.v1.schemas.buses import BusResponse
from src.presentation.api.v1.schemas.common import ApiResponse

router = APIRouter(prefix="/buses", tags=["buses"])


@router.get("", response_model=ApiResponse[list[BusResponse]])
async def list_buses(
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[list[BusResponse]]:
    repo = container.bus_repository()
    buses = await repo.get_all()
    return ApiResponse(data=[BusResponse.model_validate(b) for b in buses])


@router.get("/{bus_id}", response_model=ApiResponse[BusResponse])
async def get_bus(
    bus_id: str,
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[BusResponse]:
    repo = container.bus_repository()
    bus = await repo.get_by_id(bus_id)
    if bus is None:
        raise BusNotFoundError(f"Bus {bus_id} not found")
    return ApiResponse(data=BusResponse.model_validate(bus))
