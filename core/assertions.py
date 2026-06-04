"""Custom assertion helpers for API response validation.

These helpers produce clear, descriptive error messages and can be used
alongside standard ``assert`` statements in test functions.
"""

from __future__ import annotations

from typing import Any

from core.api_client import Response


def assert_status(response: Response, expected: int) -> None:
    """Assert that the response status code matches *expected*."""
    assert response.status_code == expected, (
        f"Expected status {expected}, got {response.status_code}. "
        f"Body: {_truncate(response.json_body)}"
    )


def assert_json_key(response: Response, key: str, expected: Any = ...) -> None:
    """Assert that a top-level JSON key exists (and optionally equals *expected*)."""
    body = response.json_body
    assert isinstance(body, dict), f"Expected JSON object, got {type(body).__name__}"
    assert key in body, f"Key '{key}' not found in response. Keys: {list(body.keys())}"
    if expected is not ...:
        assert body[key] == expected, (
            f"Key '{key}': expected {expected!r}, got {body[key]!r}"
        )


def assert_json_list(response: Response, min_length: int = 1) -> None:
    """Assert that the response body is a non-empty JSON list."""
    body = response.json_body
    assert isinstance(body, list), f"Expected JSON array, got {type(body).__name__}"
    assert len(body) >= min_length, (
        f"Expected at least {min_length} items, got {len(body)}"
    )


def assert_json_schema(response: Response, required_keys: list[str]) -> None:
    """Assert that every item (or the single object) contains *required_keys*."""
    body = response.json_body
    items = body if isinstance(body, list) else [body]
    for idx, item in enumerate(items):
        for key in required_keys:
            assert key in item, (
                f"Item [{idx}] missing required key '{key}'. "
                f"Keys present: {list(item.keys())}"
            )


def assert_response_time(response: Response, max_ms: float) -> None:
    """Assert that the response time is within *max_ms* milliseconds."""
    assert response.elapsed_ms <= max_ms, (
        f"Response too slow: {response.elapsed_ms:.0f} ms > {max_ms:.0f} ms"
    )


def _truncate(obj: Any, max_len: int = 200) -> str:
    text = str(obj)
    return text if len(text) <= max_len else text[:max_len] + "..."
