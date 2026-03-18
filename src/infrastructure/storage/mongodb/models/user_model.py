"""ODMantic models for User and Driver."""

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from odmantic import Field, Model

from src.domain.entities.user import Driver, User, UserRole


class UserDocument(Model):
    """MongoDB document model for User."""

    model_config = {"collection": "users"}

    uid: UUID = Field(default_factory=uuid4)
    email: str
    name: str
    phone: Optional[str] = None
    role: str = UserRole.STUDENT
    hashed_password: str = ""
    is_active: bool = True
    fcm_token: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_entity(self) -> User:
        return User(
            id=self.uid,
            email=self.email,
            name=self.name,
            phone=self.phone,
            role=UserRole(self.role),
            hashed_password=self.hashed_password,
            is_active=self.is_active,
            fcm_token=self.fcm_token,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_entity(cls, entity: User) -> "UserDocument":
        return cls(
            uid=entity.id,
            email=str(entity.email),
            name=entity.name,
            phone=entity.phone,
            role=entity.role.value,
            hashed_password=entity.hashed_password,
            is_active=entity.is_active,
            fcm_token=entity.fcm_token,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )


class DriverDocument(Model):
    """MongoDB document model for Driver."""

    model_config = {"collection": "drivers"}

    uid: UUID = Field(default_factory=uuid4)
    email: str
    user_id: str
    license_number: str
    license_expiry: datetime
    is_available: bool = False
    current_bus_id: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_entity(self) -> Driver:
        return Driver(
            id=self.uid,
            email=self.email,
            user_id=self.user_id,
            license_number=self.license_number,
            license_expiry=self.license_expiry,
            is_available=self.is_available,
            current_bus_id=self.current_bus_id,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @classmethod
    def from_entity(cls, entity: Driver) -> "DriverDocument":
        return cls(
            uid=entity.id,
            email=str(entity.email),
            user_id=entity.user_id,
            license_number=entity.license_number,
            license_expiry=entity.license_expiry,
            is_available=entity.is_available,
            current_bus_id=entity.current_bus_id,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
