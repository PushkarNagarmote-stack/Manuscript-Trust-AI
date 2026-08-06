"""OAuth2 Password Flow utilities (TICKET-002).

Implements the OAuth2ClientCredentials and OAuth2PasswordBearer-compatible
flow for extracting bearer tokens from the Authorization header.
"""

from __future__ import annotations

from typing import Optional

from fastapi.security import OAuth2PasswordBearer
from fastapi.security.utils import get_authorization_scheme_param

from app.core.exceptions import AuthenticationError

# Token URL used by the OAuth2 password flow.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def extract_bearer_token(authorization_header: Optional[str]) -> Optional[str]:
    """Extract a bearer token from an Authorization header value.

    Args:
        authorization_header: The raw Authorization header value.

    Returns:
        The bearer token string, or None if not present.
    """
    if not authorization_header:
        return None
    scheme, param = get_authorization_scheme_param(authorization_header)
    if not authorization_header or scheme.lower() != "bearer":
        return None
    return param


def get_oauth2_scheme() -> OAuth2PasswordBearer:
    """Return the configured OAuth2PasswordBearer dependency.

    Returns:
        The OAuth2PasswordBearer instance.
    """
    return oauth2_scheme


def require_bearer_token(authorization_header: Optional[str]) -> str:
    """Extract a bearer token, raising if missing or invalid scheme.

    Args:
        authorization_header: The raw Authorization header value.

    Returns:
        The extracted bearer token.

    Raises:
        AuthenticationError: If the header is missing or not Bearer scheme.
    """
    token = extract_bearer_token(authorization_header)
    if not token:
        raise AuthenticationError(
            message="Not authenticated",
            details={"reason": "missing_or_invalid_auth_scheme"},
        )
    return token
