"""MongoDB implementation of User and Driver repository ports."""

from datetime import datetime, timezone

from odmantic import AIOEngine

from src.domain.entities.user import Driver, User
from src.domain.ports.user_repository_port import DriverRepository, UserRepository
from src.infrastructure.storage.mongodb.models.user_model import (
    DriverDocument,
    UserDocument,
)
import uuid

class MongoUserRepository(UserRepository):
    """MongoDB adapter for UserRepository port."""

    def __init__(self, engine: AIOEngine) -> None:
        self._engine = engine

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        # breakpoint()
        doc = await self._engine.find_one(UserDocument, UserDocument.uid == user_id)
        return doc.to_entity() if doc else None

    async def get_by_email(self, email: str) -> User | None:
        doc = await self._engine.find_one(UserDocument, UserDocument.email == email)
        return doc.to_entity() if doc else None

    async def save(self, user: User) -> User:
        # existing = await self._engine.find_one(
        #     UserDocument, UserDocument.uid == user.id
        # )
        # if existing:
        #     existing.email = str(user.email)
        #     existing.name = user.name
        #     existing.phone = user.phone
        #     existing.role = user.role.value
        #     existing.hashed_password = user.hashed_password
        #     existing.is_active = user.is_active
        #     existing.fcm_token = user.fcm_token
        #     existing.updated_at = datetime.now(timezone.utc)
        #     await self._engine.save(existing)
        #     return existing.to_entity()

        doc = UserDocument.from_entity(user)
        await self._engine.save(doc)
        return doc.to_entity()


class MongoDriverRepository(DriverRepository):
    """MongoDB adapter for DriverRepository port."""

    def __init__(self, engine: AIOEngine) -> None:
        self._engine = engine

    async def get_by_id(self, driver_id: str) -> Driver | None:
        doc = await self._engine.find_one(
            DriverDocument, DriverDocument.uid == driver_id
        )
        return doc.to_entity() if doc else None

    async def get_by_user_id(self, user_id: str) -> Driver | None:
        doc = await self._engine.find_one(
            DriverDocument, DriverDocument.user_id == user_id
        )
        return doc.to_entity() if doc else None

    async def save(self, driver: Driver) -> Driver:
        existing = await self._engine.find_one(
            DriverDocument, DriverDocument.uid == driver.id
        )
        if existing:
            existing.email = str(driver.email)
            existing.user_id = driver.user_id
            existing.license_number = driver.license_number
            existing.license_expiry = driver.license_expiry
            existing.is_available = driver.is_available
            existing.current_bus_id = driver.current_bus_id
            existing.updated_at = datetime.now(timezone.utc)
            await self._engine.save(existing)
            return existing.to_entity()

        doc = DriverDocument.from_entity(driver)
        await self._engine.save(doc)
        return doc.to_entity()
