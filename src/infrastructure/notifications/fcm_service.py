"""Firebase Cloud Messaging notification service.

Implements NotificationServicePort using the firebase-admin SDK.
The SDK's messaging calls are synchronous, so we wrap them with
asyncio.to_thread to avoid blocking the event loop.
"""

import asyncio
import logging

import firebase_admin
from firebase_admin import credentials, messaging
from firebase_admin.exceptions import (
    FirebaseError,
    InvalidArgumentError,
    NotFoundError,
)

from src.domain.ports.notification_service_port import NotificationServicePort
from src.domain.ports.user_repository_port import UserRepository

logger = logging.getLogger(__name__)


class FCMService(NotificationServicePort):
    """Sends push notifications via Firebase Cloud Messaging."""

    def __init__(
        self,
        user_repository: UserRepository,
        credentials_path: str | None = None,
        dry_run: bool = False,
    ) -> None:
        self._user_repo = user_repository
        self._dry_run = dry_run
        self._initialize_firebase(credentials_path)

    def _initialize_firebase(self, credentials_path: str | None) -> None:
        """Initialize the Firebase app if not already initialized."""
        if firebase_admin._apps:
            return

        if credentials_path:
            cred = credentials.Certificate(credentials_path)
            firebase_admin.initialize_app(cred)
        else:
            # Falls back to GOOGLE_APPLICATION_CREDENTIALS env var
            # or Application Default Credentials
            firebase_admin.initialize_app()

        logger.info("Firebase app initialized")

    async def send_push(
        self,
        user_id: str,
        title: str,
        body: str,
        data: dict[str, str] | None = None,
    ) -> bool:
        """Send a push notification to a user's device via FCM.

        Resolves the user_id to a device token via UserRepository.
        Returns False (without raising) when the token is missing or
        Firebase rejects the message.
        """
        user = await self._user_repo.get_by_id(user_id)
        if user is None:
            logger.warning("Cannot send push — user %s not found", user_id)
            return False

        if not user.fcm_token:
            logger.warning("Cannot send push — user %s has no FCM token", user_id)
            return False

        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data=data or {},
            token=user.fcm_token,
        )

        return await self._send(message, user_id)

    async def _send(self, message: messaging.Message, user_id: str) -> bool:
        """Dispatch the FCM message in a thread to avoid blocking the loop."""
        try:
            response = await asyncio.to_thread(
                messaging.send, message, dry_run=self._dry_run
            )
            logger.info(
                "FCM message sent to user %s (message_id=%s, dry_run=%s)",
                user_id,
                response,
                self._dry_run,
            )
            return True

        except (NotFoundError, InvalidArgumentError) as exc:
            # Token is invalid or unregistered — the client needs to
            # re-register.  Not a system error, just log and move on.
            logger.warning("FCM token invalid for user %s: %s", user_id, exc)
            return False

        except FirebaseError as exc:
            logger.error("FCM delivery failed for user %s: %s", user_id, exc)
            return False
