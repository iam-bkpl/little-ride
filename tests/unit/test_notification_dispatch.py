"""Unit tests for NotificationDispatchService — filtering, dedup, and dispatch."""

import pytest

from src.application.dto.location import ETAResult, StopETA
from src.application.services.notification_service import NotificationDispatchService


class TestNotificationDispatchService:
    @pytest.fixture
    def service(
        self,
        mock_subscription_repository,
        mock_notification_repository,
        mock_notification_service,
    ):
        return NotificationDispatchService(
            subscription_repository=mock_subscription_repository,
            notification_repository=mock_notification_repository,
            notification_service=mock_notification_service,
        )

    @pytest.fixture
    def eta_result(self):
        return ETAResult(
            bus_id="bus-1",
            trip_id="trip-1",
            route_id="route-1",
            stop_etas=[
                StopETA(
                    stop_id="stop-1",
                    stop_name="Central Station",
                    distance_meters=500.0,
                    eta_minutes=3.0,
                ),
            ],
        )

    async def test_sends_notification_when_threshold_met(
        self,
        service,
        mock_subscription_repository,
        mock_notification_service,
        eta_result,
        make_subscription,
    ):
        sub = make_subscription(
            bus_id="bus-1",
            stop_id="stop-1",
            threshold_minutes=5.0,
        )
        mock_subscription_repository.get_active_by_stop_id.return_value = [sub]

        results = await service.process_eta_result(eta_result)

        assert len(results) == 1
        assert results[0].sent is True
        assert results[0].skipped_duplicate is False
        mock_notification_service.send_push.assert_called_once()

    async def test_skips_when_eta_exceeds_threshold(
        self,
        service,
        mock_subscription_repository,
        mock_notification_service,
        eta_result,
        make_subscription,
    ):
        sub = make_subscription(
            bus_id="bus-1",
            stop_id="stop-1",
            threshold_minutes=2.0,  # ETA is 3.0, threshold is 2.0
        )
        mock_subscription_repository.get_active_by_stop_id.return_value = [sub]

        results = await service.process_eta_result(eta_result)

        assert len(results) == 0
        mock_notification_service.send_push.assert_not_called()

    async def test_skips_subscription_for_different_bus(
        self,
        service,
        mock_subscription_repository,
        mock_notification_service,
        eta_result,
        make_subscription,
    ):
        sub = make_subscription(
            bus_id="bus-OTHER",  # Different bus
            stop_id="stop-1",
            threshold_minutes=10.0,
        )
        mock_subscription_repository.get_active_by_stop_id.return_value = [sub]

        results = await service.process_eta_result(eta_result)

        assert len(results) == 0
        mock_notification_service.send_push.assert_not_called()

    async def test_deduplicates_already_sent_notification(
        self,
        service,
        mock_subscription_repository,
        mock_notification_repository,
        mock_notification_service,
        eta_result,
        make_subscription,
    ):
        sub = make_subscription(bus_id="bus-1", stop_id="stop-1")
        mock_subscription_repository.get_active_by_stop_id.return_value = [sub]
        mock_notification_repository.exists_for_trip.return_value = True

        results = await service.process_eta_result(eta_result)

        assert len(results) == 1
        assert results[0].sent is False
        assert results[0].skipped_duplicate is True
        mock_notification_service.send_push.assert_not_called()

    async def test_records_notification_after_send(
        self,
        service,
        mock_subscription_repository,
        mock_notification_repository,
        mock_notification_service,
        eta_result,
        make_subscription,
    ):
        sub = make_subscription(bus_id="bus-1", stop_id="stop-1")
        mock_subscription_repository.get_active_by_stop_id.return_value = [sub]

        await service.process_eta_result(eta_result)

        mock_notification_repository.save.assert_called_once()
        saved_notification = mock_notification_repository.save.call_args[0][0]
        assert saved_notification.trip_id == "trip-1"
        assert saved_notification.user_id == sub.user_id

    async def test_handles_failed_push_delivery(
        self,
        service,
        mock_subscription_repository,
        mock_notification_repository,
        mock_notification_service,
        eta_result,
        make_subscription,
    ):
        sub = make_subscription(bus_id="bus-1", stop_id="stop-1")
        mock_subscription_repository.get_active_by_stop_id.return_value = [sub]
        mock_notification_service.send_push.return_value = False

        results = await service.process_eta_result(eta_result)

        assert len(results) == 1
        assert results[0].sent is False
        assert results[0].skipped_duplicate is False
        # Still records the failed notification
        mock_notification_repository.save.assert_called_once()

    async def test_no_subscriptions_produces_empty_results(
        self,
        service,
        mock_subscription_repository,
        eta_result,
    ):
        mock_subscription_repository.get_active_by_stop_id.return_value = []

        results = await service.process_eta_result(eta_result)

        assert results == []

    async def test_multiple_stops_multiple_subscriptions(
        self,
        service,
        mock_subscription_repository,
        mock_notification_service,
        make_subscription,
    ):
        eta_result = ETAResult(
            bus_id="bus-1",
            trip_id="trip-1",
            route_id="route-1",
            stop_etas=[
                StopETA(
                    stop_id="stop-1",
                    stop_name="Stop A",
                    distance_meters=200.0,
                    eta_minutes=2.0,
                ),
                StopETA(
                    stop_id="stop-2",
                    stop_name="Stop B",
                    distance_meters=800.0,
                    eta_minutes=4.0,
                ),
            ],
        )

        sub_a = make_subscription(user_id="user-a", bus_id="bus-1", stop_id="stop-1")
        sub_b = make_subscription(user_id="user-b", bus_id="bus-1", stop_id="stop-2")

        mock_subscription_repository.get_active_by_stop_id.side_effect = (
            lambda stop_id: {
                "stop-1": [sub_a],
                "stop-2": [sub_b],
            }.get(stop_id, [])
        )

        results = await service.process_eta_result(eta_result)

        assert len(results) == 2
        assert all(r.sent for r in results)
        assert mock_notification_service.send_push.call_count == 2
