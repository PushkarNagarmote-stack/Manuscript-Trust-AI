"""Security utilities for ManuscriptTrust AI.

Provides password hashing via Argon2, token blacklist support backed by
Redis, and safe filename generation utilities used by the file validation
pipeline.
"""

from __future__ import annotations

import hashlib
import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.core.config import settings
from app.core.exceptions import (
    AuthenticationError,
    TokenExpiredError,
    TokenInvalidError,
)

# ---------------------------------------------------------------------------
# Argon2 Password Hashing
# ---------------------------------------------------------------------------

_ph = PasswordHasher(
    time_cost=3,
    memory_cost=65536,  # 64 MiB
    parallelism=4,
    hash_len=32,
    salt_len=16,
)


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id.

    Args:
        password: The plaintext password to hash.

    Returns:
        The Argon2id hash string.
    """
    return _ph.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a plaintext password against an Argon2id hash.

    Args:
        password: The plaintext password.
        password_hash: The stored Argon2id hash.

    Returns:
        True if the password matches the hash, False otherwise.
    """
    try:
        return _ph.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def password_needs_rehash(password_hash: str) -> bool:
    """Determine whether a stored hash needs to be rehashed.

    Args:
        password_hash: The stored Argon2id hash.

    Returns:
        True if the hash parameters are outdated.
    """
    try:
        return _ph.check_needs_rehash(password_hash)
    except InvalidHashError:
        return True


# ---------------------------------------------------------------------------
# Safe Filename Generation
# ---------------------------------------------------------------------------

_SAFE_FILENAME_RE = re.compile(r"[^a-zA-Z0-9._-]")


def generate_safe_filename(original_name: str) -> str:
    """Generate a safe, unique filename from an original name.

    Strips path separators, replaces unsafe characters, appends a random
    UUID suffix, and preserves the original extension.

    Args:
        original_name: The original uploaded filename.

    Returns:
        A sanitized, unique filename.
    """
    # Strip any path components
    base = original_name.replace("\\", "/").split("/")[-1]
    base = base.replace("\x00", "")
    # Separate extension
    name, dot, ext = base.rpartition(".")
    if not dot:
        name, ext = base, ""
    else:
        ext = ext.lower()
    # Sanitize base name
    safe_name = _SAFE_FILENAME_RE.sub("_", name).strip("._")
    if not safe_name:
        safe_name = "file"
    unique = uuid.uuid4().hex[:12]
    if ext:
        return f"{safe_name}_{unique}.{ext}"
    return f"{safe_name}_{unique}"


def compute_sha256(data: bytes) -> str:
    """Compute the SHA-256 checksum of a byte payload.

    Args:
        data: The raw bytes.

    Returns:
        The hex-encoded SHA-256 digest.
    """
    return hashlib.sha256(data).hexdigest()


def compute_file_sha256(file_path: str) -> str:
    """Compute the SHA-256 checksum of a file on disk using streaming.

    Args:
        file_path: Path to the file.

    Returns:
        The hex-encoded SHA-256 digest.
    """
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


# ---------------------------------------------------------------------------
# Token Blacklist (Redis)
# ---------------------------------------------------------------------------

_redis_client: Optional[object] = None


def set_redis_client(client: object) -> None:
    """Set the global Redis client used for token blacklisting.

    Args:
        client: A Redis client instance.
    """
    global _redis_client
    _redis_client = client


def get_redis_client() -> Optional[object]:
    """Return the configured Redis client.

    Returns:
        The Redis client or None if not configured.
    """
    return _redis_client


def blacklist_token(jti: str, expires_at: datetime) -> None:
    """Add a token's JTI to the blacklist for its remaining lifetime.

    Args:
        jti: The JWT ID to blacklist.
        expires_at: The token's expiry timestamp.
    """
    client = get_redis_client()
    if client is None:
        # Redis unavailable: no-op to avoid breaking auth flows.
        return
    ttl = max(1, int((expires_at - datetime.now(timezone.utc)).total_seconds()))
    key = f"{settings.token_blacklist_prefix}{jti}"
    try:
        client.setex(key, ttl, "1")
    except Exception:  # pragma: no cover - defensive
        pass


def is_token_blacklisted(jti: Optional[str]) -> bool:
    """Check whether a token JTI is blacklisted.

    Args:
        jti: The JWT ID to check.

    Returns:
        True if the token is blacklisted, False otherwise.
    """
    if not jti:
        return False
    client = get_redis_client()
    if client is None:
        return False
    key = f"{settings.token_blacklist_prefix}{jti}"
    try:
        return bool(client.get(key))
    except Exception:  # pragma: no cover - defensive
        return False
