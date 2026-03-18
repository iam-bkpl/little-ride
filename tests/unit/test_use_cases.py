"""Unit tests for application use cases."""

import pytest

from src.application.dto.trip import StartTripInput
from src.application.dto.user import RegisterUserInput
from src.application.use_cases.trip.start_trip import StartTrip
from src.application.use_cases.user.register_user import (
    RegisterUser,
    UserAlreadyExistsError,
)
from src.domain.entities.user import UserRole
from src.domain.exceptions.core import (
    BusNotFoundError,
    RouteNotFoundError,
    TripAlreadyActiveError,
)


# ---------------------------------------------------------------------------
# RegisterUser
# ---------------------------------------------------------------------------


class TestRegisterUser:
    @pytest.fixture
    def use_case(self, mock_user_repository):
        return RegisterUser(user_repository=mock_user_repository)

    async def test_registers_new_user(self, use_case, mock_user_repository):
        result = await use_case.execute(
            RegisterUserInput(
                email="new@example.com",
                name="New User",
                password="securepass123",
                role="student",
            )
        )
        assert result.email == "new@example.com"
        assert result.name == "New User"
        assert result.role == UserRole.STUDENT
        assert result.hashed_password != "securepass123"  # Should be hashed
        mock_user_repository.save.assert_called_once()

    async def test_rejects_duplicate_email(
        self, use_case, mock_user_repository, make_user
    ):
        existing = make_user(email="existing@example.com")
        mock_user_repository.get_by_email.return_value = existing

        with pytest.raises(UserAlreadyExistsError):
            await use_case.execute(
                RegisterUserInput(
                    email="existing@example.com",
                    name="Duplicate",
                    password="securepass123",
                )
            )


# ---------------------------------------------------------------------------
# StartTrip
# ---------------------------------------------------------------------------


class TestStartTrip:
    @pytest.fixture
    def use_case(
        self, mock_trip_repository, mock_bus_repository, mock_route_repository
    ):
        return StartTrip(
            trip_repository=mock_trip_repository,
            bus_repository=mock_bus_repository,
            route_repository=mock_route_repository,
        )

    async def test_starts_trip_successfully(
        self, use_case, mock_bus_repository, mock_route_repository, make_bus, make_route
    ):
        bus = make_bus()
        route = make_route()
        mock_bus_repository.get_by_id.return_value = bus
        mock_route_repository.get_by_id.return_value = route

        result = await use_case.execute(
            StartTripInput(
                bus_id=str(bus.id),
                route_id=str(route.id),
                driver_id="driver-1",
            )
        )
        assert result.bus_id == str(bus.id)
        assert result.status == "in_progress"

    async def test_raises_when_bus_not_found(self, use_case):
        with pytest.raises(BusNotFoundError):
            await use_case.execute(
                StartTripInput(
                    bus_id="nonexistent",
                    route_id="route-1",
                    driver_id="driver-1",
                )
            )

    async def test_raises_when_route_not_found(
        self, use_case, mock_bus_repository, make_bus
    ):
        mock_bus_repository.get_by_id.return_value = make_bus()

        with pytest.raises(RouteNotFoundError):
            await use_case.execute(
                StartTripInput(
                    bus_id="bus-1",
                    route_id="nonexistent",
                    driver_id="driver-1",
                )
            )

    async def test_raises_when_trip_already_active(
        self,
        use_case,
        mock_bus_repository,
        mock_route_repository,
        mock_trip_repository,
        make_bus,
        make_route,
        make_trip,
    ):
        bus = make_bus()
        mock_bus_repository.get_by_id.return_value = bus
        mock_route_repository.get_by_id.return_value = make_route()
        mock_trip_repository.get_by_bus_id.return_value = make_trip(bus_id=str(bus.id))

        with pytest.raises(TripAlreadyActiveError):
            await use_case.execute(
                StartTripInput(
                    bus_id=str(bus.id),
                    route_id="route-1",
                    driver_id="driver-1",
                )
            )
