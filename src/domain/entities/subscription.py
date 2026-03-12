"""Subscription entity for proximity notifications."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class Subscription(BaseModel):
    """User subscription: notify when a bus is near a stop."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    user_id: str
    bus_id: str
    stop_id: str
    route_id: str
    threshold_minutes: float = Field(default=5.0, gt=0)
    is_active: bool = True

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
