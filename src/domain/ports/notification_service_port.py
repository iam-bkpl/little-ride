"""Port for external notification delivery (e.g. FCM push)."""

from abc import ABC, abstractmethod


class NotificationServicePort(ABC):
    """Abstract interface for sending push notifications to users."""

    @abstractmethod
    async def send_push(
        self,
        user_id: str,
        title: str,
        body: str,
        data: dict[str, str] | None = None,
    ) -> bool:
        """Send a push notification to a user.

        Returns True if the notification was delivered successfully.
        """
        ...
