"""DTOs for notification data transfer between services."""

from pydantic import BaseModel, ConfigDict, Field


class NotificationPayload(BaseModel):
    """Payload prepared for notification dispatch."""

    model_config = ConfigDict(from_attributes=True)

    subscription_id: str
    trip_id: str
    user_id: str
    bus_id: str
    stop_id: str
    stop_name: str
    eta_minutes: float = Field(ge=0)
    message: str


class NotificationResult(BaseModel):
    """Outcome of a notification dispatch attempt."""

    model_config = ConfigDict(from_attributes=True)

    subscription_id: str
    user_id: str
    sent: bool
    skipped_duplicate: bool = False
