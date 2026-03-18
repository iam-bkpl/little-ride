"""Domain entities."""

from src.domain.entities.bus import Bus, BusStatus
from src.domain.entities.location import Coordinate, Location
from src.domain.entities.notification import (
    Notification,
    NotificationStatus,
    NotificationType,
)
from src.domain.entities.route import Route, RouteStatus, RouteStop
from src.domain.entities.stop import Stop
from src.domain.entities.subscription import Subscription
from src.domain.entities.trip import Trip, TripStatus
from src.domain.entities.user import Driver, User, UserRole

__all__ = [
    "Bus",
    "BusStatus",
    "Coordinate",
    "Driver",
    "Location",
    "Notification",
    "NotificationStatus",
    "NotificationType",
    "Route",
    "RouteStatus",
    "RouteStop",
    "Stop",
    "Subscription",
    "Trip",
    "TripStatus",
    "User",
    "UserRole",
]
