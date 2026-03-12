"""MongoDB implementation of Notification repository port with deduplication."""

from odmantic import AIOEngine, query

from src.domain.entities.notification import Notification
from src.domain.ports.notification_repository_port import NotificationRepository
from src.infrastructure.storage.mongodb.models.notification_model import (
    NotificationDocument,
)


class MongoNotificationRepository(NotificationRepository):
    """MongoDB adapter for NotificationRepository port.

    Handles notification persistence and dedup checks to prevent
    sending duplicate proximity alerts for the same subscription+trip.
    """

    def __init__(self, engine: AIOEngine) -> None:
        self._engine = engine

    async def save(self, notification: Notification) -> Notification:
        doc = NotificationDocument.from_entity(notification)
        await self._engine.save(doc)
        return doc.to_entity()

    async def exists_for_trip(self, subscription_id: str, trip_id: str) -> bool:
        """Check if a notification was already sent for this subscription+trip.

        This is the core dedup mechanism: before sending a proximity alert,
        check if we already notified this user for this trip at this stop.
        """
        doc = await self._engine.find_one(
            NotificationDocument,
            query.and_(
                NotificationDocument.subscription_id == subscription_id,
                NotificationDocument.trip_id == trip_id,
            ),
        )
        return doc is not None

    async def get_by_user_id(
        self, user_id: str, limit: int = 50
    ) -> list[Notification]:
        docs = await self._engine.find(
            NotificationDocument,
            NotificationDocument.user_id == user_id,
            sort=NotificationDocument.created_at.desc(),  # type: ignore[attr-defined]
            limit=limit,
        )
        return [doc.to_entity() for doc in docs]
