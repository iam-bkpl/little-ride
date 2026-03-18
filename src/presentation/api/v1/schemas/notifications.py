"""Request / response schemas for notification endpoints."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class NotificationResponse(BaseModel):
    """Notification in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    subscription_id: str
    trip_id: str
    user_id: str
    type: str
    status: str
    message: str
    eta_minutes: float | None
    sent_at: datetime | None
    created_at: datetime
