"""DTOs for route and stop use case inputs."""

from pydantic import BaseModel, ConfigDict, Field


class FindNearbyStopsInput(BaseModel):
    """Input for finding stops within a radius."""

    model_config = ConfigDict(from_attributes=True)

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    radius_meters: float = Field(gt=0, le=50_000)
