"""DTOs for user use case inputs."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterUserInput(BaseModel):
    """Input for registering a new user."""

    model_config = ConfigDict(from_attributes=True)

    email: EmailStr
    name: str
    password: str = Field(min_length=8)
    phone: str | None = None
    role: str = "student"
    fcm_token: str | None = None


class UpdateProfileInput(BaseModel):
    """Input for updating user profile.

    All fields are optional — only provided fields are updated.
    """

    model_config = ConfigDict(from_attributes=True)

    name: str | None = None
    phone: str | None = None
    fcm_token: str | None = None
