"""DTOs for trip use case inputs."""

from pydantic import BaseModel, ConfigDict


class StartTripInput(BaseModel):
    """Input for starting a new trip."""

    model_config = ConfigDict(from_attributes=True)

    bus_id: str
    route_id: str
    driver_id: str


class EndTripInput(BaseModel):
    """Input for ending an active trip."""

    model_config = ConfigDict(from_attributes=True)

    trip_id: str
