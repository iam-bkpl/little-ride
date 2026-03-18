"""Use case: update a user's profile."""

from datetime import datetime, timezone

from src.application.dto.user import UpdateProfileInput
from src.domain.entities.user import User
from src.domain.exceptions.core import DomainException
from src.domain.ports.user_repository_port import UserRepository


class UserNotFoundError(DomainException):
    """Raised when the user to update does not exist."""


class UpdateProfile:
    """Update user metadata (name, phone, FCM token).

    Only fields provided in the input are updated; others are left unchanged.
    """

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repo = user_repository

    async def execute(self, user_id: str, input_dto: UpdateProfileInput) -> User:
        user = await self._user_repo.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(f"User {user_id} not found")

        if input_dto.name is not None:
            user.name = input_dto.name
        if input_dto.phone is not None:
            user.phone = input_dto.phone
        if input_dto.fcm_token is not None:
            user.fcm_token = input_dto.fcm_token

        user.updated_at = datetime.now(timezone.utc)

        return await self._user_repo.save(user)
