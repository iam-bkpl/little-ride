"""FastAPI dependency helpers — DI container and auth."""

import jwt
import uuid
from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer

from src.config.container import ApplicationContainer
from src.domain.entities.user import Driver, User
from src.domain.exceptions.core import UnauthorizedAccessError
from src.infrastructure.security.jwt_handler import JWTHandler
from src.application.helpers.helpers import str_to_uuid

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")


def get_container(request: Request) -> ApplicationContainer:
    """Extract the DI container stored on app.state during lifespan."""
    return request.app.state.container  # type: ignore[no-any-return]


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    container: ApplicationContainer = Depends(get_container),
) -> User:
    """Decode JWT and return the authenticated User entity."""

    settings = container.config
    jwt_handler = JWTHandler(
        secret=settings.JWT_SECRET(),
        algorithm=settings.JWT_ALGORITHM(),
        expiration_minutes=settings.JWT_EXPIRATION_MINUTES(),
    )

    try:
        payload = jwt_handler.verify_token(token)
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError) as exc:
        raise UnauthorizedAccessError("Invalid or expired token") from exc

    raw_user_id = payload.get("sub")
    if not isinstance(raw_user_id, str):
        raise UnauthorizedAccessError("Invalid token payload")
    user_repo = container.user_repository()

    user_id: uuid.UUID = str_to_uuid(raw_user_id)
    user = await user_repo.get_by_id(user_id)

    if user is None:
        raise UnauthorizedAccessError("User not found")

    if not user.is_active:
        raise UnauthorizedAccessError("User account is deactivated")

    return user


async def get_current_driver(
    user: User = Depends(get_current_user),
    container: ApplicationContainer = Depends(get_container),
) -> Driver:
    """Ensure the authenticated user has a driver profile."""
    driver_repo = container.driver_repository()
    driver = await driver_repo.get_by_user_id(str(user.id))

    if driver is None:
        raise UnauthorizedAccessError("Driver profile not found")

    return driver
