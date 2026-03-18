"""Use case: register a new user."""

from src.application.dto.user import RegisterUserInput
from src.domain.entities.user import User, UserRole
from src.domain.exceptions.core import DomainException
from src.domain.ports.user_repository_port import UserRepository
from src.infrastructure.security.password import hash_password


class UserAlreadyExistsError(DomainException):
    """Raised when a user with the given email already exists."""


class RegisterUser:
    """Create a new user account with hashed password."""

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repo = user_repository

    async def execute(self, input_dto: RegisterUserInput) -> User:
        existing = await self._user_repo.get_by_email(str(input_dto.email))
        if existing is not None:
            raise UserAlreadyExistsError(
                f"User with email {input_dto.email} already exists"
            )
        user = User(
            email=input_dto.email,
            name=input_dto.name,
            hashed_password=hash_password(input_dto.password),
            phone=input_dto.phone,
            role=UserRole(input_dto.role),
            fcm_token=input_dto.fcm_token,
        )

        return await self._user_repo.save(user)
