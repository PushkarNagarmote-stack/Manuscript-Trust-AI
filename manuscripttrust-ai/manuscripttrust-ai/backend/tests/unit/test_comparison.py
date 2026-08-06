"""Unit tests for the semantic comparison stub."""

from __future__ import annotations

from ai_engine.comparison import compare_versions, _is_formatting_noise


def test_compare_detects_additions():
    result = compare_versions(1, 2, 0, 1, "Hello world.", "Hello world. New sentence here.")
    assert result.total_added == 1


def test_compare_detects_removals():
    result = compare_versions(1, 2, 0, 1, "Alpha. Beta. Gamma.", "Alpha. Gamma.")
    assert result.total_removed == 1


def test_formatting_noise_detection():
    assert _is_formatting_noise("Hello   world", "hello world")
    assert not _is_formatting_noise("Hello world", "Hello there")


def test_compare_identical_texts_no_changes():
    result = compare_versions(1, 2, 0, 1, "Same text.", "Same text.")
    assert result.total_added == 0
    assert result.total_removed == 0
