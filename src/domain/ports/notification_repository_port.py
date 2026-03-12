from abc import ABC, abstractmethod

from src.domain.entities.notification import Notification


class NotificationRepository(ABC):
    """Port for notification persistence."""

    @abstractmethod
    async def save(self, notification: Notification) -> Notification:
        """Save a notification record."""
        ...

    @abstractmethod
    async def exists_for_trip(self, subscription_id: str, trip_id: str) -> bool:
        """Check if a notification was already sent for this subscription+trip (dedup)."""
        ...

    @abstractmethod
    async def get_by_user_id(
        self, user_id: str, limit: int = 50
    ) -> list[Notification]:
        """Get recent notifications for a user."""
        ...
