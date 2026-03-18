"""Shared test fixtures for the Little Ride test suite."""

from datetime import datetime, timezone
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from src.domain.entities.bus import Bus, BusStatus
from src.domain.entities.location import Coordinate
from src.domain.entities.notification import Notification, NotificationStatus
from src.domain.entities.route import Route, RouteStop
from src.domain.entities.stop import Stop
from src.domain.entities.subscription import Subscription
from src.domain.entities.trip import Trip, TripStatus
from src.domain.entities.user import User, UserRole


# ---------------------------------------------------------------------------
# Domain entity factories
# ---------------------------------------------------------------------------


@pytest.fixture
def make_user():
    """Factory for creating User entities with sensible defaults."""

    def _make(**overrides):
        defaults = {
            "id": uuid4(),
            "email": "test@example.com",
            "name": "Test User",
            "role": UserRole.STUDENT,
            "hashed_password": "hashed_pw",
            "is_active": True,
        }
        defaults.update(overrides)
        return User(**defaults)

    return _make


@pytest.fixture
def make_bus():
    """Factory for creating Bus entities."""

    def _make(**overrides):
        defaults = {
            "id": uuid4(),
            "registration_number": "BA-01-PA-1234",
            "model": "Tata Starbus",
            "capacity": 40,
            "status": BusStatus.ACTIVE,
        }
        defaults.update(overrides)
        return Bus(**defaults)

    return _make


@pytest.fixture
def make_stop():
    """Factory for creating Stop entities."""

    def _make(
        name: str = "Test Stop",
        latitude: float = 27.7172,
        longitude: float = 85.3240,
        **overrides,
    ):
        defaults = {
            "id": uuid4(),
            "name": name,
            "coordinate": Coordinate(latitude=latitude, longitude=longitude),
        }
        defaults.update(overrides)
        return Stop(**defaults)

    return _make


@pytest.fixture
def make_route():
    """Factory for creating Route entities."""

    def _make(stops: list[RouteStop] | None = None, **overrides):
        defaults = {
            "id": uuid4(),
            "name": "Test Route",
            "stops": stops or [],
        }
        defaults.update(overrides)
        return Route(**defaults)

    return _make


@pytest.fixture
def make_trip():
    """Factory for creating Trip entities."""

    def _make(**overrides):
        defaults = {
            "id": uuid4(),
            "bus_id": "bus-1",
            "route_id": "route-1",
            "driver_id": "driver-1",
            "status": TripStatus.IN_PROGRESS,
            "start_time": datetime.now(timezone.utc),
        }
        defaults.update(overrides)
        return Trip(**defaults)

    return _make


@pytest.fixture
def make_subscription():
    """Factory for creating Subscription entities."""

    def _make(**overrides):
        defaults = {
            "id": uuid4(),
            "user_id": "user-1",
            "bus_id": "bus-1",
            "stop_id": "stop-1",
            "route_id": "route-1",
            "threshold_minutes": 5.0,
            "is_active": True,
        }
        defaults.update(overrides)
        return Subscription(**defaults)

    return _make


@pytest.fixture
def make_notification():
    """Factory for creating Notification entities."""

    def _make(**overrides):
        defaults = {
            "id": uuid4(),
            "subscription_id": "sub-1",
            "trip_id": "trip-1",
            "user_id": "user-1",
            "message": "Your bus is approaching!",
            "eta_minutes": 3.0,
            "status": NotificationStatus.SENT,
            "sent_at": datetime.now(timezone.utc),
        }
        defaults.update(overrides)
        return Notification(**defaults)

    return _make


# ---------------------------------------------------------------------------
# Mock repository fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def mock_trip_repository():
    repo = AsyncMock()
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_by_bus_id = AsyncMock(return_value=None)
    repo.save = AsyncMock(side_effect=lambda trip: trip)
    return repo


@pytest.fixture
def mock_route_repository():
    repo = AsyncMock()
    repo.get_by_id = AsyncMock(return_value=None)
    return repo


@pytest.fixture
def mock_stop_repository():
    repo = AsyncMock()
    repo.get_by_id = AsyncMock(return_value=None)
    return repo


@pytest.fixture
def mock_subscription_repository():
    repo = AsyncMock()
    repo.get_active_by_stop_id = AsyncMock(return_value=[])
    return repo


@pytest.fixture
def mock_notification_repository():
    repo = AsyncMock()
    repo.exists_for_trip = AsyncMock(return_value=False)
    repo.save = AsyncMock(side_effect=lambda n: n)
    return repo


@pytest.fixture
def mock_notification_service():
    svc = AsyncMock()
    svc.send_push = AsyncMock(return_value=True)
    return svc


@pytest.fixture
def mock_bus_repository():
    repo = AsyncMock()
    repo.get_by_id = AsyncMock(return_value=None)
    return repo


@pytest.fixture
def mock_user_repository():
    repo = AsyncMock()
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_by_email = AsyncMock(return_value=None)
    repo.save = AsyncMock(side_effect=lambda user: user)
    return repo


@pytest.fixture
def mock_location_cache():
    cache = AsyncMock()
    cache.set_bus_location = AsyncMock()
    cache.get_bus_location = AsyncMock(return_value=None)
    cache.delete_bus_location = AsyncMock()
    return cache
