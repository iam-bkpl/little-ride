"""Notification dispatch service — checks subscriptions, deduplicates, and sends."""

import logging
from datetime import datetime, timezone

from src.application.dto.location import ETAResult
from src.application.dto.notifications import NotificationPayload, NotificationResult
from src.domain.entities.notification import Notification, NotificationStatus
from src.domain.ports.notification_repository_port import NotificationRepository
from src.domain.ports.notification_service_port import NotificationServicePort
from src.domain.ports.subscription_repository_port import SubscriptionRepository

logger = logging.getLogger(__name__)


class NotificationDispatchService:
    """Evaluates ETA results against user subscriptions and dispatches alerts.

    For each stop with a calculated ETA, finds active subscriptions and sends
    a push notification if:
      1. The ETA is within the subscriber's threshold.
      2. No notification has already been sent for that subscription + trip.
    """

    def __init__(
        self,
        subscription_repository: SubscriptionRepository,
        notification_repository: NotificationRepository,
        notification_service: NotificationServicePort,
    ) -> None:
        self._subscription_repo = subscription_repository
        self._notification_repo = notification_repository
        self._notification_svc = notification_service

    async def process_eta_result(
        self, eta_result: ETAResult
    ) -> list[NotificationResult]:
        """Evaluate an ETA result and dispatch notifications where appropriate."""
        results: list[NotificationResult] = []

        for stop_eta in eta_result.stop_etas:
            subscriptions = await self._subscription_repo.get_active_by_stop_id(
                stop_eta.stop_id,
            )

            for sub in subscriptions:
                # Only notify subscribers watching this specific bus
                if sub.bus_id != eta_result.bus_id:
                    continue

                # Check threshold
                if stop_eta.eta_minutes > sub.threshold_minutes:
                    continue

                # Deduplicate — one notification per subscription per trip
                already_sent = await self._notification_repo.exists_for_trip(
                    subscription_id=str(sub.id),
                    trip_id=eta_result.trip_id,
                )
                if already_sent:
                    results.append(
                        NotificationResult(
                            subscription_id=str(sub.id),
                            user_id=sub.user_id,
                            sent=False,
                            skipped_duplicate=True,
                        )
                    )
                    continue

                payload = NotificationPayload(
                    subscription_id=str(sub.id),
                    trip_id=eta_result.trip_id,
                    user_id=sub.user_id,
                    bus_id=eta_result.bus_id,
                    stop_id=stop_eta.stop_id,
                    stop_name=stop_eta.stop_name,
                    eta_minutes=stop_eta.eta_minutes,
                    message=(
                        f"Your bus is approximately {stop_eta.eta_minutes:.0f} "
                        f"minutes away from {stop_eta.stop_name}."
                    ),
                )

                result = await self._dispatch(payload)
                results.append(result)

        return results

    async def _dispatch(self, payload: NotificationPayload) -> NotificationResult:
        """Send the push notification and persist the record."""
        sent = await self._notification_svc.send_push(
            user_id=payload.user_id,
            title="Bus Approaching",
            body=payload.message,
            data={
                "bus_id": payload.bus_id,
                "stop_id": payload.stop_id,
                "trip_id": payload.trip_id,
                "eta_minutes": str(payload.eta_minutes),
            },
        )

        now = datetime.now(timezone.utc)

        notification = Notification(
            subscription_id=payload.subscription_id,
            trip_id=payload.trip_id,
            user_id=payload.user_id,
            message=payload.message,
            eta_minutes=payload.eta_minutes,
            status=NotificationStatus.SENT if sent else NotificationStatus.FAILED,
            sent_at=now if sent else None,
        )
        await self._notification_repo.save(notification)

        if sent:
            logger.info(
                "Notification sent to user %s for stop %s (ETA %.1f min)",
                payload.user_id,
                payload.stop_name,
                payload.eta_minutes,
            )
        else:
            logger.warning(
                "Failed to send notification to user %s for stop %s",
                payload.user_id,
                payload.stop_name,
            )

        return NotificationResult(
            subscription_id=payload.subscription_id,
            user_id=payload.user_id,
            sent=sent,
        )
