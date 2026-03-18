"""JWT creation and verification using PyJWT."""

from datetime import datetime, timedelta, timezone

import jwt


class JWTHandler:
    """Creates and verifies HS256 JSON Web Tokens."""

    def __init__(
        self,
        secret: str,
        algorithm: str = "HS256",
        expiration_minutes: int = 60,
    ) -> None:
        self._secret = secret
        self._algorithm = algorithm
        self._expiration_minutes = expiration_minutes

    def create_access_token(
        self,
        subject: str,
        extra_claims: dict[str, str] | None = None,
    ) -> str:
        """Create a signed JWT with `sub` set to *subject*.

        Args:
            subject: Typically the user ID (as string).
            extra_claims: Optional additional claims (e.g. role).

        Returns:
            Encoded JWT string.
        """
        now = datetime.now(timezone.utc)
        payload: dict[str, object] = {
            "sub": subject,
            "iat": now,
            "exp": now + timedelta(minutes=self._expiration_minutes),
        }
        if extra_claims:
            payload.update(extra_claims)

        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def verify_token(self, token: str) -> dict[str, object]:
        """Decode and verify a JWT.

        Returns:
            The decoded payload dict.

        Raises:
            jwt.ExpiredSignatureError: Token has expired.
            jwt.InvalidTokenError: Token is malformed or signature is bad.
        """
        return jwt.decode(
            token,
            self._secret,
            algorithms=[self._algorithm],
        )
