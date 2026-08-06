"""Unit tests for password hashing and token security utilities."""

from __future__ import annotations

from app.core.security import (
    compute_sha256,
    generate_safe_filename,
    hash_password,
    verify_password,
)


class TestPasswordHashing:
    """Argon2 password hashing tests."""

    def test_hash_and_verify(self) -> None:
        """A correctly hashed password verifies successfully."""
        password = "very-secure-password"
        hashed = hash_password(password)
        assert hashed != password
        assert verify_password(password, hashed) is True

    def test_wrong_password_fails(self) -> None:
        """An incorrect password fails verification."""
        hashed = hash_password("correct-password")
        assert verify_password("wrong-password", hashed) is False

    def test_hash_is_unique(self) -> None:
        """Hashing the same password twice yields different salts."""
        password = "same-password"
        assert hash_password(password) != hash_password(password)


class TestChecksum:
    """SHA-256 checksum tests."""

    def test_compute_sha256(self) -> None:
        """Compute a deterministic SHA-256 hex digest."""
        digest = compute_sha256(b"hello world")
        assert len(digest) == 64
        assert digest == compute_sha256(b"hello world")


class TestSafeFilename:
    """Safe filename generation tests."""

    def test_keeps_extension(self) -> None:
        """Safe filenames preserve the original extension."""
        name = generate_safe_filename("report.pdf")
        assert name.lower().endswith(".pdf")

    def test_strips_path(self) -> None:
        """Path separators are stripped from filenames."""
        name = generate_safe_filename("../../etc/passwd.txt")
        assert "/" not in name
        assert "\\" not in name
        assert name.lower().endswith(".txt")

    def test_unsafe_characters_replaced(self) -> None:
        """Unsafe characters are replaced with underscores."""
        name = generate_safe_filename("my;file's?name.txt")
        assert not any(c in name for c in [";", "'", "?", " "])
