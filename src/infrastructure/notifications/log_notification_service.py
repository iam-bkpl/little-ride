"""Logging-only notification service (placeholder until FCM is configured).

Implements NotificationServicePort by logging the notification instead of
actually delivering it.  Swap this for an FCM adapter in production.
"""

import logging

from src.domain.ports.notification_service_port import NotificationServicePort

logger = logging.getLogger(__name__)


class LogNotificationService(NotificationServicePort):
    """Logs notifications instead of sending them — useful for dev/testing."""

    async def send_push(
        self,
        user_id: str,
        title: str,
        body: str,
        data: dict[str, str] | None = None,
    ) -> bool:
        logger.info(
            "[PUSH] user=%s title=%r body=%r data=%s",
            user_id,
            title,
            body,
            data,
        )
        return True
