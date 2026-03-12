"""Domain-specific exceptions."""


class DomainException(Exception):
    """Base exception for domain layer."""

    pass


class BusNotFoundError(DomainException):
    """Raised when a bus is not found."""

    pass


class TripNotFoundError(DomainException):
    """Raised when a trip is not found."""

    pass


class InvalidLocationError(DomainException):
    """Raised when location data is invalid."""

    pass


class TripAlreadyActiveError(DomainException):
    """Raised when trying to start a trip that's already active."""

    pass


class UnauthorizedAccessError(DomainException):
    """Raised when user lacks necessary permissions."""

    pass


class RouteNotFoundError(DomainException):
    """Raised when a route is not found."""

    pass


class StopNotFoundError(DomainException):
    """Raised when a stop is not found."""

    pass


class SubscriptionNotFoundError(DomainException):
    """Raised when a subscription is not found."""

    pass


class DuplicateNotificationError(DomainException):
    """Raised when a notification was already sent for this subscription+trip."""

    pass
