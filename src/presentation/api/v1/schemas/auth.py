"""Request / response schemas for auth endpoints."""

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """POST /auth/login body."""

    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    """POST /auth/register body."""

    email: EmailStr
    name: str
    password: str = Field(min_length=8)
    phone: str | None = Field(default=None, pattern=r"^\+?[1-9]\d{1,14}$")
    role: str = "student"
    fcm_token: str | None = None


class TokenResponse(BaseModel):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"
