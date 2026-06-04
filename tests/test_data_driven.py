"""Data-driven tests loaded from external JSON files.

Demonstrates:
  - Separating test data from test logic
  - Dynamic parametrization from JSON
  - Reusable test patterns
"""

import pytest

from core.assertions import assert_json_key, assert_status
from utils.data_loader import load_test_cases

# Load test data at module level (runs once at collection time)
user_cases = load_test_cases("test_users.json")
post_cases = load_test_cases("test_posts.json")


class TestDataDrivenUsers:
    """Parameterized user creation driven by data/test_users.json."""

    @pytest.mark.parametrize(
        "case",
        user_cases,
        ids=[c.get("case_id", f"case-{i}") for i, c in enumerate(user_cases)],
    )
    def test_create_user(self, api, case):
        resp = api.post("/users", json=case["payload"])
        assert_status(resp, case["expected_status"])
        for key, value in case.get("expected_fields", {}).items():
            assert_json_key(resp, key, value)


class TestDataDrivenPosts:
    """Parameterized post creation driven by data/test_posts.json."""

    @pytest.mark.parametrize(
        "case",
        post_cases,
        ids=[c.get("case_id", f"case-{i}") for i, c in enumerate(post_cases)],
    )
    def test_create_post(self, api, case):
        resp = api.post("/posts", json=case["payload"])
        assert_status(resp, case["expected_status"])
        for key, value in case.get("expected_fields", {}).items():
            assert_json_key(resp, key, value)
