"""DTOs for subscription use case inputs."""

from pydantic import BaseModel, ConfigDict, Field


class CreateSubscriptionInput(BaseModel):
    """Input for creating a new proximity alert subscription."""

    model_config = ConfigDict(from_attributes=True)

    user_id: str
    bus_id: str
    stop_id: str
    route_id: str
    threshold_minutes: float = Field(default=5.0, gt=0)
