"""ODMantic model for Subscription."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from odmantic import Field, Model

from src.domain.entities.subscription import Subscription


class SubscriptionDocument(Model):
    """MongoDB document model for Subscription."""

    model_config = {"collection": "subscriptions"}

    uid: UUID = Field(default_factory=uuid4)
    user_id: str
    bus_id: str
    stop_id: str
    route_id: str
    threshold_minutes: float = 5.0
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_entity(self) -> Subscription:
        return Subscription(
            id=self.uid,
            user_id=self.user_id,
            bus_id=self.bus_id,
            stop_id=self.stop_id,
            route_id=self.route_id,
            threshold_minutes=self.threshold_minutes,
            is_active=self.is_active,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_entity(cls, entity: Subscription) -> "SubscriptionDocument":
        return cls(
            uid=entity.id,
            user_id=entity.user_id,
            bus_id=entity.bus_id,
            stop_id=entity.stop_id,
            route_id=entity.route_id,
            threshold_minutes=entity.threshold_minutes,
            is_active=entity.is_active,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
