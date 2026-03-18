"""Unit tests for ETA calculation — haversine formula and ETAService."""

import pytest

from src.application.dto.location import BusLocationUpdate
from src.application.services.eta_service import (
    ETAService,
    _DEFAULT_BUS_SPEED_MS,
    estimate_eta_minutes,
    haversine_distance,
)
from src.domain.entities.location import Coordinate
from src.domain.entities.route import RouteStop
from src.domain.entities.trip import TripStatus
from src.domain.exceptions.core import RouteNotFoundError


# ---------------------------------------------------------------------------
# haversine_distance
# ---------------------------------------------------------------------------


class TestHaversineDistance:
    def test_same_point_returns_zero(self):
        coord = Coordinate(latitude=27.7172, longitude=85.3240)
        assert haversine_distance(coord, coord) == pytest.approx(0.0, abs=0.1)

    def test_known_distance_kathmandu_to_pokhara(self):
        """Kathmandu → Pokhara ≈ 150 km straight-line."""
        ktm = Coordinate(latitude=27.7172, longitude=85.3240)
        pkr = Coordinate(latitude=28.2096, longitude=83.9856)
        distance = haversine_distance(ktm, pkr)
        # Should be approximately 150 km (± 10 km for haversine approximation)
        assert 140_000 < distance < 160_000

    def test_short_distance_accuracy(self):
        """Two points ~1 km apart in Kathmandu."""
        a = Coordinate(latitude=27.7000, longitude=85.3000)
        b = Coordinate(latitude=27.7090, longitude=85.3000)
        distance = haversine_distance(a, b)
        # ~1 km (0.009 degrees latitude ≈ 1 km)
        assert 900 < distance < 1100

    def test_symmetric(self):
        a = Coordinate(latitude=27.7, longitude=85.3)
        b = Coordinate(latitude=28.2, longitude=84.0)
        assert haversine_distance(a, b) == pytest.approx(
            haversine_distance(b, a), rel=1e-9
        )

    def test_antipodal_points(self):
        """Diametrically opposite points — maximum distance ~20,000 km."""
        a = Coordinate(latitude=0.0, longitude=0.0)
        b = Coordinate(latitude=0.0, longitude=180.0)
        distance = haversine_distance(a, b)
        assert 20_000_000 < distance < 20_100_000


# ---------------------------------------------------------------------------
# estimate_eta_minutes
# ---------------------------------------------------------------------------


class TestEstimateETA:
    def test_with_known_speed(self):
        # 7000 meters at 7 m/s = 1000 seconds = ~16.67 minutes
        result = estimate_eta_minutes(7000.0, 7.0)
        assert result == pytest.approx(16.67, rel=0.01)

    def test_with_zero_speed_uses_default(self):
        result = estimate_eta_minutes(7000.0, 0.0)
        expected = (7000.0 / _DEFAULT_BUS_SPEED_MS) / 60.0
        assert result == pytest.approx(expected, rel=0.01)

    def test_with_none_speed_uses_default(self):
        result = estimate_eta_minutes(7000.0, None)
        expected = (7000.0 / _DEFAULT_BUS_SPEED_MS) / 60.0
        assert result == pytest.approx(expected, rel=0.01)

    def test_zero_distance(self):
        assert estimate_eta_minutes(0.0, 10.0) == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# ETAService.calculate_etas
# ---------------------------------------------------------------------------


class TestETAService:
    @pytest.fixture
    def eta_service(
        self, mock_trip_repository, mock_route_repository, mock_stop_repository
    ):
        return ETAService(
            trip_repository=mock_trip_repository,
            route_repository=mock_route_repository,
            stop_repository=mock_stop_repository,
        )

    async def test_no_active_trip_returns_none(self, eta_service, mock_trip_repository):
        mock_trip_repository.get_by_bus_id.return_value = None
        update = BusLocationUpdate(bus_id="bus-1", latitude=27.7172, longitude=85.3240)
        result = await eta_service.calculate_etas(update)
        assert result is None

    async def test_completed_trip_returns_none(
        self, eta_service, mock_trip_repository, make_trip
    ):
        trip = make_trip(status=TripStatus.COMPLETED)
        mock_trip_repository.get_by_bus_id.return_value = trip

        update = BusLocationUpdate(bus_id="bus-1", latitude=27.7172, longitude=85.3240)
        result = await eta_service.calculate_etas(update)
        assert result is None

    async def test_missing_route_raises(
        self, eta_service, mock_trip_repository, mock_route_repository, make_trip
    ):
        trip = make_trip(status=TripStatus.IN_PROGRESS)
        mock_trip_repository.get_by_bus_id.return_value = trip
        mock_route_repository.get_by_id.return_value = None

        update = BusLocationUpdate(bus_id="bus-1", latitude=27.7172, longitude=85.3240)
        with pytest.raises(RouteNotFoundError):
            await eta_service.calculate_etas(update)

    async def test_calculates_etas_for_stops(
        self,
        eta_service,
        mock_trip_repository,
        mock_route_repository,
        mock_stop_repository,
        make_trip,
        make_route,
        make_stop,
    ):
        stop_a = make_stop(name="Stop A", latitude=27.7200, longitude=85.3240)
        stop_b = make_stop(name="Stop B", latitude=27.7300, longitude=85.3240)

        route = make_route(
            stops=[
                RouteStop(
                    stop_id=str(stop_a.id),
                    order=0,
                    estimated_minutes_from_start=0,
                ),
                RouteStop(
                    stop_id=str(stop_b.id),
                    order=1,
                    estimated_minutes_from_start=5,
                ),
            ],
        )

        trip = make_trip(bus_id="bus-1", route_id=str(route.id))
        mock_trip_repository.get_by_bus_id.return_value = trip
        mock_route_repository.get_by_id.return_value = route

        mock_stop_repository.get_by_id.side_effect = lambda sid: {
            str(stop_a.id): stop_a,
            str(stop_b.id): stop_b,
        }.get(sid)

        update = BusLocationUpdate(
            bus_id="bus-1", latitude=27.7172, longitude=85.3240, speed=10.0
        )
        result = await eta_service.calculate_etas(update)

        assert result is not None
        assert result.bus_id == "bus-1"
        assert result.trip_id == str(trip.id)
        assert len(result.stop_etas) == 2
        # Stop A is closer than Stop B
        assert result.stop_etas[0].stop_name == "Stop A"
        assert result.stop_etas[1].stop_name == "Stop B"
        assert result.stop_etas[0].distance_meters < result.stop_etas[1].distance_meters
        assert result.stop_etas[0].eta_minutes < result.stop_etas[1].eta_minutes

    async def test_skips_missing_stops(
        self,
        eta_service,
        mock_trip_repository,
        mock_route_repository,
        mock_stop_repository,
        make_trip,
        make_route,
    ):
        route = make_route(
            stops=[
                RouteStop(
                    stop_id="nonexistent",
                    order=0,
                    estimated_minutes_from_start=0,
                ),
            ],
        )
        trip = make_trip(bus_id="bus-1", route_id=str(route.id))
        mock_trip_repository.get_by_bus_id.return_value = trip
        mock_route_repository.get_by_id.return_value = route
        mock_stop_repository.get_by_id.return_value = None

        update = BusLocationUpdate(bus_id="bus-1", latitude=27.7172, longitude=85.3240)
        result = await eta_service.calculate_etas(update)
        assert result is not None
        assert len(result.stop_etas) == 0
