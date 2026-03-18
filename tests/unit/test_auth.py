"""Unit tests for JWT handler and password hashing."""

import time

import jwt
import pytest

from src.infrastructure.security.jwt_handler import JWTHandler
from src.infrastructure.security.password import hash_password, verify_password


# ---------------------------------------------------------------------------
# Password hashing
# ---------------------------------------------------------------------------


class TestPasswordHashing:
    def test_hash_password_returns_bcrypt_string(self):
        hashed = hash_password("mysecretpassword")
        assert hashed.startswith("$2b$")

    def test_verify_correct_password(self):
        plain = "mysecretpassword"
        hashed = hash_password(plain)
        assert verify_password(plain, hashed) is True

    def test_verify_wrong_password(self):
        hashed = hash_password("correct_password")
        assert verify_password("wrong_password", hashed) is False

    def test_different_hashes_for_same_password(self):
        """bcrypt uses random salts, so two hashes of the same password differ."""
        h1 = hash_password("same_password")
        h2 = hash_password("same_password")
        assert h1 != h2
        # But both should verify
        assert verify_password("same_password", h1) is True
        assert verify_password("same_password", h2) is True


# ---------------------------------------------------------------------------
# JWT handler
# ---------------------------------------------------------------------------


class TestJWTHandler:
    @pytest.fixture
    def handler(self):
        return JWTHandler(
            secret="test-secret-key-at-least-32-bytes!",
            algorithm="HS256",
            expiration_minutes=30,
        )

    def test_create_and_verify_token(self, handler):
        token = handler.create_access_token(subject="user-123")
        payload = handler.verify_token(token)
        assert payload["sub"] == "user-123"

    def test_token_contains_extra_claims(self, handler):
        token = handler.create_access_token(
            subject="user-123",
            extra_claims={"role": "admin"},
        )
        payload = handler.verify_token(token)
        assert payload["role"] == "admin"

    def test_token_has_expiration(self, handler):
        token = handler.create_access_token(subject="user-123")
        payload = handler.verify_token(token)
        assert "exp" in payload
        assert "iat" in payload

    def test_expired_token_raises(self):
        handler = JWTHandler(
            secret="test-secret-key-at-least-32-bytes!",
            expiration_minutes=0,  # Expires immediately
        )
        token = handler.create_access_token(subject="user-123")
        # Wait a moment to ensure expiration
        time.sleep(1)
        with pytest.raises(jwt.ExpiredSignatureError):
            handler.verify_token(token)

    def test_tampered_token_raises(self, handler):
        token = handler.create_access_token(subject="user-123")
        # Tamper with the token
        tampered = token[:-5] + "XXXXX"
        with pytest.raises(jwt.InvalidTokenError):
            handler.verify_token(tampered)

    def test_wrong_secret_raises(self, handler):
        token = handler.create_access_token(subject="user-123")
        other_handler = JWTHandler(secret="a-totally-different-secret-32bytes!")
        with pytest.raises(jwt.InvalidTokenError):
            other_handler.verify_token(token)
