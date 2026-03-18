"""Request / response schemas for subscription endpoints."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CreateSubscriptionRequest(BaseModel):
    """POST /subscriptions body."""

    bus_id: str
    stop_id: str
    route_id: str
    threshold_minutes: float = Field(default=5.0, gt=0)


class SubscriptionResponse(BaseModel):
    """Subscription in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: str
    bus_id: str
    stop_id: str
    route_id: str
    threshold_minutes: float
    is_active: bool
    created_at: datetime
    updated_at: datetime
