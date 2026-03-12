"""ODMantic model for Notification."""

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from odmantic import Field, Model

from src.domain.entities.notification import (
    Notification,
    NotificationStatus,
    NotificationType,
)


class NotificationDocument(Model):
    """MongoDB document model for Notification."""

    model_config = {"collection": "notifications"}

    uid: UUID = Field(default_factory=uuid4)
    subscription_id: str
    trip_id: str
    user_id: str
    type: str = NotificationType.PROXIMITY_ALERT
    status: str = NotificationStatus.PENDING
    message: str = ""
    eta_minutes: Optional[float] = None
    sent_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_entity(self) -> Notification:
        return Notification(
            id=self.uid,
            subscription_id=self.subscription_id,
            trip_id=self.trip_id,
            user_id=self.user_id,
            type=NotificationType(self.type),
            status=NotificationStatus(self.status),
            message=self.message,
            eta_minutes=self.eta_minutes,
            sent_at=self.sent_at,
            created_at=self.created_at,
        )

    @classmethod
    def from_entity(cls, entity: Notification) -> "NotificationDocument":
        return cls(
            uid=entity.id,
            subscription_id=entity.subscription_id,
            trip_id=entity.trip_id,
            user_id=entity.user_id,
            type=entity.type.value,
            status=entity.status.value,
            message=entity.message,
            eta_minutes=entity.eta_minutes,
            sent_at=entity.sent_at,
            created_at=entity.created_at,
        )
