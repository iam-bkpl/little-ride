"""Notification entity for sent notification records."""

from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class NotificationStatus(StrEnum):
    """Notification delivery status."""

    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class NotificationType(StrEnum):
    """Notification type."""

    PROXIMITY_ALERT = "proximity_alert"


class Notification(BaseModel):
    """Record of a sent notification (used for deduplication)."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    subscription_id: str
    trip_id: str
    user_id: str
    type: NotificationType = NotificationType.PROXIMITY_ALERT
    status: NotificationStatus = NotificationStatus.PENDING
    message: str
    eta_minutes: float | None = None

    sent_at: datetime | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
