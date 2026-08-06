"""Shared pytest fixtures for the ManuscriptTrust AI test suite."""

from __future__ import annotations

import pytest


@pytest.fixture
def sample_user_create() -> dict:
    """Return a valid user registration payload."""
    return {
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "strong-password-123",
    }


@pytest.fixture
def sample_project_create() -> dict:
    """Return a valid project creation payload."""
    return {"name": "Project Alpha", "description": "A test manuscript project"}


@pytest.fixture
def sample_filename() -> str:
    """Return a sample filename."""
    return "manuscript_v1.docx"
