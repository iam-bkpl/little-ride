"""DTOs for location and ETA data transfer between services."""

from pydantic import BaseModel, ConfigDict, Field


class BusLocationUpdate(BaseModel):
    """Incoming bus location update from the GPS pipeline."""

    model_config = ConfigDict(from_attributes=True)

    bus_id: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    speed: float | None = Field(default=None, ge=0)  # m/s
    heading: float | None = Field(default=None, ge=0, le=360)


class StopETA(BaseModel):
    """ETA result for a single stop."""

    model_config = ConfigDict(from_attributes=True)

    stop_id: str
    stop_name: str
    distance_meters: float = Field(ge=0)
    eta_minutes: float = Field(ge=0)


class ETAResult(BaseModel):
    """Complete ETA calculation result for a bus on its active trip."""

    model_config = ConfigDict(from_attributes=True)

    bus_id: str
    trip_id: str
    route_id: str
    stop_etas: list[StopETA]
