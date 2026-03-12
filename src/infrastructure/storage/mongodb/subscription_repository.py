"""MongoDB implementation of Subscription repository port."""

from datetime import datetime, timezone

from odmantic import AIOEngine, query

from src.domain.entities.subscription import Subscription
from src.domain.ports.subscription_repository_port import SubscriptionRepository
from src.infrastructure.storage.mongodb.models.subscription_model import (
    SubscriptionDocument,
)


class MongoSubscriptionRepository(SubscriptionRepository):
    """MongoDB adapter for SubscriptionRepository port."""

    def __init__(self, engine: AIOEngine) -> None:
        self._engine = engine

    async def get_by_id(self, subscription_id: str) -> Subscription | None:
        doc = await self._engine.find_one(
            SubscriptionDocument, SubscriptionDocument.uid == subscription_id
        )
        return doc.to_entity() if doc else None

    async def get_by_user_id(self, user_id: str) -> list[Subscription]:
        docs = await self._engine.find(
            SubscriptionDocument, SubscriptionDocument.user_id == user_id
        )
        return [doc.to_entity() for doc in docs]

    async def get_active_by_stop_id(self, stop_id: str) -> list[Subscription]:
        """Get all active subscriptions for a given stop.

        Used during ETA check: when a bus is approaching a stop,
        find all users who want to be notified.
        """
        docs = await self._engine.find(
            SubscriptionDocument,
            query.and_(
                SubscriptionDocument.stop_id == stop_id,
                SubscriptionDocument.is_active == True,  # noqa: E712
            ),
        )
        return [doc.to_entity() for doc in docs]

    async def save(self, subscription: Subscription) -> Subscription:
        existing = await self._engine.find_one(
            SubscriptionDocument, SubscriptionDocument.uid == subscription.id
        )
        if existing:
            existing.user_id = subscription.user_id
            existing.bus_id = subscription.bus_id
            existing.stop_id = subscription.stop_id
            existing.route_id = subscription.route_id
            existing.threshold_minutes = subscription.threshold_minutes
            existing.is_active = subscription.is_active
            existing.updated_at = datetime.now(timezone.utc)
            await self._engine.save(existing)
            return existing.to_entity()

        doc = SubscriptionDocument.from_entity(subscription)
        await self._engine.save(doc)
        return doc.to_entity()

    async def delete(self, subscription_id: str) -> bool:
        doc = await self._engine.find_one(
            SubscriptionDocument, SubscriptionDocument.uid == subscription_id
        )
        if not doc:
            return False
        await self._engine.delete(doc)
        return True
