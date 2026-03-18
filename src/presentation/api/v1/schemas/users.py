"""Request / response schemas for user endpoints."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterUserRequest(BaseModel):
    """POST /users body."""

    email: EmailStr
    name: str
    phone: str | None = Field(default=None, pattern=r"^\+?[1-9]\d{1,14}$")
    role: str = "student"
    fcm_token: str | None = None


class UpdateProfileRequest(BaseModel):
    """PATCH /users/{user_id} body."""

    name: str | None = None
    phone: str | None = Field(default=None, pattern=r"^\+?[1-9]\d{1,14}$")
    fcm_token: str | None = None


class UserResponse(BaseModel):
    """User in API responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    name: str
    phone: str | None
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
