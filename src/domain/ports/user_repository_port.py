"""Repository port interfaces (abstract contracts)."""

from abc import ABC, abstractmethod

from src.domain.entities.user import Driver, User


class UserRepository(ABC):
    """Port for user persistence."""

    @abstractmethod
    async def get_by_id(self, user_id: str) -> User | None:
        """Get user by ID."""
        ...

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """Get user by email."""
        ...

    @abstractmethod
    async def save(self, user: User) -> User:
        """Save or update user."""
        ...


class DriverRepository(ABC):
    """Port for driver persistence."""

    @abstractmethod
    async def get_by_id(self, driver_id: str) -> Driver | None:
        """Get driver by ID."""
        ...

    @abstractmethod
    async def get_by_user_id(self, user_id: str) -> Driver | None:
        """Get driver by user ID."""
        ...

    @abstractmethod
    async def save(self, driver: Driver) -> Driver:
        """Save or update driver."""
        ...
