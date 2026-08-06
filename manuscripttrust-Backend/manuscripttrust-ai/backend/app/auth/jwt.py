"""JWT token generation and validation utilities (TICKET-002)."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import jwt
from jwt import InvalidTokenError

from app.core.config import settings
from app.core.exceptions import TokenExpiredError, TokenInvalidError
from app.core.security import is_token_blacklisted
from app.models.enums import TokenType
from app.models.user import User


def _create_token(
    subject: str,
    token_type: TokenType,
    *,
    expires_delta: timedelta,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> tuple[str, str, datetime]:
    """Create a signed JWT.

    Args:
        subject: The token subject (user ID).
        token_type: Either access or refresh.
        expires_delta: Lifetime of the token.
        extra_claims: Additional claims to embed.

    Returns:
        A tuple of (encoded_token, jti, expires_at).
    """
    now = datetime.now(timezone.utc)
    jti = uuid.uuid4().hex
    expires_at = now + expires_delta
    claims: Dict[str, Any] = {
        "sub": str(subject),
        "jti": jti,
        "type": token_type.value,
        "iat": now,
        "nbf": now,
        "exp": expires_at,
        "iss": settings.PROJECT_NAME,
        "aud": settings.PROJECT_NAME,
    }
    if extra_claims:
        claims.update(extra_claims)
    token = jwt.encode(claims, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, jti, expires_at


def create_access_token(
    user: User, *, extra_claims: Optional[Dict[str, Any]] = None
) -> tuple[str, str, datetime]:
    """Create an access token for a user.

    Args:
        user: The user to issue the token for.
        extra_claims: Additional claims.

    Returns:
        A tuple of (token, jti, expires_at).
    """
    return _create_token(
        str(user.id),
        TokenType.ACCESS,
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        extra_claims={
            "role": user.role.value,
            "email": user.email,
            **(extra_claims or {}),
        },
    )


def create_refresh_token(
    user: User, *, extra_claims: Optional[Dict[str, Any]] = None
) -> tuple[str, str, datetime]:
    """Create a refresh token for a user.

    Args:
        user: The user to issue the token for.
        extra_claims: Additional claims.

    Returns:
        A tuple of (token, jti, expires_at).
    """
    return _create_token(
        str(user.id),
        TokenType.REFRESH,
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        extra_claims=extra_claims,
    )


def decode_token(token: str, expected_type: TokenType) -> Dict[str, Any]:
    """Validate and decode a JWT.

    Args:
        token: The encoded JWT.
        expected_type: The expected token type (access/refresh).

    Returns:
        The decoded claims.

    Raises:
        TokenExpiredError: If the token has expired.
        TokenInvalidError: If the token is invalid or wrong type.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            audience=settings.PROJECT_NAME,
            issuer=settings.PROJECT_NAME,
        )
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpiredError(details={"reason": "signature_expired"}) from exc
    except InvalidTokenError as exc:
        raise TokenInvalidError(details={"reason": str(exc)}) from exc

    token_type = payload.get("type")
    if token_type != expected_type.value:
        raise TokenInvalidError(
            details={"reason": f"expected_type={expected_type.value}, got={token_type}"}
        )

    jti = payload.get("jti")
    if is_token_blacklisted(jti):
        raise TokenInvalidError(details={"reason": "token_blacklisted"})

    return payload


def get_expiry_from_payload(payload: Dict[str, Any]) -> datetime:
    """Extract the expiry timestamp from decoded claims.

    Args:
        payload: The decoded JWT claims.

    Returns:
        The expiry as a timezone-aware datetime.
    """
    exp = payload.get("exp")
    return datetime.fromtimestamp(exp, tz=timezone.utc)
