"""User and Driver entities."""

from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRole(StrEnum):
    """User role enumeration using modern StrEnum."""

    ADMIN = "admin"
    DRIVER = "driver"
    PARENT = "parent"
    STUDENT = "student"


class User(BaseModel):
    """User entity."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    # id : Optional[UUID] = None
    email: EmailStr
    name: str
    phone: str | None = Field(default=None, pattern=r"^\+?[1-9]\d{1,14}$")
    role: UserRole
    hashed_password: str = ""
    is_active: bool = True
    fcm_token: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Driver(BaseModel):
    """Driver entity."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID = Field(default_factory=uuid4)
    email: EmailStr
    user_id: str
    license_number: str
    license_expiry: datetime
    is_available: bool = False
    current_bus_id: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
