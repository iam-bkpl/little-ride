"""Map domain exceptions to HTTP responses."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.application.use_cases.user.register_user import UserAlreadyExistsError
from src.application.use_cases.user.update_profile import UserNotFoundError
from src.domain.exceptions.core import (
    BusNotFoundError,
    DomainException,
    DuplicateNotificationError,
    InvalidLocationError,
    RouteNotFoundError,
    StopNotFoundError,
    SubscriptionNotFoundError,
    TripAlreadyActiveError,
    TripNotFoundError,
    UnauthorizedAccessError,
)

_NOT_FOUND_EXCEPTIONS = (
    BusNotFoundError,
    TripNotFoundError,
    RouteNotFoundError,
    StopNotFoundError,
    SubscriptionNotFoundError,
    UserNotFoundError,
)

_CONFLICT_EXCEPTIONS = (
    TripAlreadyActiveError,
    DuplicateNotificationError,
    UserAlreadyExistsError,
)


def register_exception_handlers(app: FastAPI) -> None:
    """Install domain-exception → HTTP-response mappings on the app."""

    @app.exception_handler(UnauthorizedAccessError)
    async def _unauthorized(
        request: Request, exc: UnauthorizedAccessError
    ) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": str(exc)})

    @app.exception_handler(InvalidLocationError)
    async def _bad_location(
        request: Request, exc: InvalidLocationError
    ) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    for exc_cls in _NOT_FOUND_EXCEPTIONS:

        @app.exception_handler(exc_cls)
        async def _not_found(request: Request, exc: DomainException) -> JSONResponse:
            return JSONResponse(status_code=404, content={"detail": str(exc)})

    for exc_cls in _CONFLICT_EXCEPTIONS:

        @app.exception_handler(exc_cls)
        async def _conflict(request: Request, exc: DomainException) -> JSONResponse:
            return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DomainException)
    async def _domain_fallback(request: Request, exc: DomainException) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception) -> JSONResponse:
        _logger = logging.getLogger("little_ride.errors")
        _logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )
