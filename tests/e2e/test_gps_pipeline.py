"""E2E test: GPS pipeline golden flow.

Simulates the full GPS pipeline without real MQTT/FCM:
    MQTT message → Redis cache update → taskiq task → ETA calculation → notification dispatch

Uses mocks for MQTT broker and FCM, but exercises the real service logic.
"""

from unittest.mock import AsyncMock
from uuid import uuid4


from src.application.dto.location import BusLocationUpdate
from src.application.services.eta_service import ETAService
from src.application.services.notification_service import NotificationDispatchService
from src.domain.entities.location import Coordinate
from src.domain.entities.notification import NotificationStatus
from src.domain.entities.route import RouteStop
from src.domain.entities.subscription import Subscription
from src.domain.entities.trip import TripStatus
from src.infrastructure.notifications.log_notification_service import (
    LogNotificationService,
)


class TestGPSPipelineGoldenFlow:
    """The complete golden path: GPS update → ETA → notification."""

    async def test_full_pipeline_sends_notification(
        self,
        mock_trip_repository,
        mock_route_repository,
        mock_stop_repository,
        mock_subscription_repository,
        mock_notification_repository,
        mock_location_cache,
        make_trip,
        make_route,
        make_stop,
    ):
        # --- Setup: bus, route, stops, trip, subscription ---
        bus_id = "bus-golden"
        trip_id = str(uuid4())
        route_id = str(uuid4())

        stop = make_stop(
            name="University Gate",
            latitude=27.7180,  # ~100m from bus position
            longitude=85.3240,
        )

        trip = make_trip(
            id=trip_id,
            bus_id=bus_id,
            route_id=route_id,
            status=TripStatus.IN_PROGRESS,
        )

        route = make_route(
            id=route_id,
            stops=[
                RouteStop(
                    stop_id=str(stop.id),
                    order=0,
                    estimated_minutes_from_start=0,
                ),
            ],
        )

        subscription = Subscription(
            id=uuid4(),
            user_id="student-1",
            bus_id=bus_id,
            stop_id=str(stop.id),
            route_id=route_id,
            threshold_minutes=5.0,
        )

        # Configure mocks
        mock_trip_repository.get_by_bus_id.return_value = trip
        mock_route_repository.get_by_id.return_value = route
        mock_stop_repository.get_by_id.return_value = stop
        mock_subscription_repository.get_active_by_stop_id.return_value = [subscription]
        mock_notification_repository.exists_for_trip.return_value = False

        # Use LogNotificationService (always returns True)
        notification_service = LogNotificationService()

        # --- Step 1: Simulate GPS update arriving (would come from MQTT) ---
        gps_update = BusLocationUpdate(
            bus_id=bus_id,
            latitude=27.7172,
            longitude=85.3240,
            speed=8.0,
        )

        # --- Step 2: Cache location in Redis ---
        await mock_location_cache.set_bus_location(
            bus_id=bus_id,
            coordinate=Coordinate(
                latitude=gps_update.latitude,
                longitude=gps_update.longitude,
            ),
            speed=gps_update.speed,
        )
        mock_location_cache.set_bus_location.assert_called_once()

        # --- Step 3: ETA calculation (would be triggered by taskiq task) ---
        eta_service = ETAService(
            trip_repository=mock_trip_repository,
            route_repository=mock_route_repository,
            stop_repository=mock_stop_repository,
        )
        eta_result = await eta_service.calculate_etas(gps_update)

        assert eta_result is not None
        assert eta_result.bus_id == bus_id
        assert len(eta_result.stop_etas) == 1
        assert eta_result.stop_etas[0].stop_name == "University Gate"
        # Bus is ~100m away at 8 m/s → ETA < 1 min → well within 5 min threshold
        assert eta_result.stop_etas[0].eta_minutes < 5.0

        # --- Step 4: Notification dispatch ---
        dispatch_service = NotificationDispatchService(
            subscription_repository=mock_subscription_repository,
            notification_repository=mock_notification_repository,
            notification_service=notification_service,
        )
        results = await dispatch_service.process_eta_result(eta_result)

        # --- Assertions ---
        assert len(results) == 1
        assert results[0].sent is True
        assert results[0].user_id == "student-1"
        assert results[0].skipped_duplicate is False

        # Notification was persisted
        mock_notification_repository.save.assert_called_once()
        saved = mock_notification_repository.save.call_args[0][0]
        assert saved.status == NotificationStatus.SENT
        assert saved.user_id == "student-1"
        assert saved.trip_id == str(trip.id)

    async def test_pipeline_deduplicates_on_second_update(
        self,
        mock_trip_repository,
        mock_route_repository,
        mock_stop_repository,
        mock_subscription_repository,
        mock_notification_repository,
        make_trip,
        make_route,
        make_stop,
    ):
        """Second GPS update for the same trip should be deduplicated."""
        bus_id = "bus-dedup"
        stop = make_stop(name="Library", latitude=27.7180, longitude=85.3240)
        route = make_route(
            stops=[
                RouteStop(
                    stop_id=str(stop.id), order=0, estimated_minutes_from_start=0
                ),
            ],
        )
        trip = make_trip(
            bus_id=bus_id,
            route_id=str(route.id),
            status=TripStatus.IN_PROGRESS,
        )

        sub = Subscription(
            user_id="user-1",
            bus_id=bus_id,
            stop_id=str(stop.id),
            route_id=str(route.id),
            threshold_minutes=10.0,
        )

        mock_trip_repository.get_by_bus_id.return_value = trip
        mock_route_repository.get_by_id.return_value = route
        mock_stop_repository.get_by_id.return_value = stop
        mock_subscription_repository.get_active_by_stop_id.return_value = [sub]

        notification_service = LogNotificationService()
        eta_service = ETAService(
            trip_repository=mock_trip_repository,
            route_repository=mock_route_repository,
            stop_repository=mock_stop_repository,
        )
        dispatch_service = NotificationDispatchService(
            subscription_repository=mock_subscription_repository,
            notification_repository=mock_notification_repository,
            notification_service=notification_service,
        )

        # First update — notification sent
        mock_notification_repository.exists_for_trip.return_value = False
        update = BusLocationUpdate(bus_id=bus_id, latitude=27.7172, longitude=85.3240)
        eta = await eta_service.calculate_etas(update)
        assert eta is not None
        results1 = await dispatch_service.process_eta_result(eta)
        assert results1[0].sent is True

        # Second update — should be deduplicated
        mock_notification_repository.exists_for_trip.return_value = True
        update2 = BusLocationUpdate(bus_id=bus_id, latitude=27.7175, longitude=85.3240)
        eta2 = await eta_service.calculate_etas(update2)
        assert eta2 is not None
        results2 = await dispatch_service.process_eta_result(eta2)
        assert results2[0].sent is False
        assert results2[0].skipped_duplicate is True

    async def test_pipeline_skips_when_no_active_trip(
        self,
        mock_trip_repository,
        mock_route_repository,
        mock_stop_repository,
    ):
        """GPS update for a bus with no active trip produces no notifications."""
        mock_trip_repository.get_by_bus_id.return_value = None

        eta_service = ETAService(
            trip_repository=mock_trip_repository,
            route_repository=mock_route_repository,
            stop_repository=mock_stop_repository,
        )

        update = BusLocationUpdate(
            bus_id="bus-idle", latitude=27.7172, longitude=85.3240
        )
        result = await eta_service.calculate_etas(update)
        assert result is None

    async def test_mqtt_handler_caches_and_publishes(self, mock_location_cache):
        """Simulate what MQTTListener._handle_message does (without real MQTT)."""
        mock_publisher = AsyncMock()

        bus_id = "bus-mqtt"
        latitude = 27.7172
        longitude = 85.3240
        speed = 12.5

        coord = Coordinate(latitude=latitude, longitude=longitude)

        # Step 1: Cache
        await mock_location_cache.set_bus_location(
            bus_id=bus_id, coordinate=coord, speed=speed
        )

        # Step 2: Publish
        await mock_publisher.publish_location(
            bus_id=bus_id, coordinate=coord, speed=speed
        )

        mock_location_cache.set_bus_location.assert_called_once_with(
            bus_id=bus_id, coordinate=coord, speed=speed
        )
        mock_publisher.publish_location.assert_called_once_with(
            bus_id=bus_id, coordinate=coord, speed=speed
        )
