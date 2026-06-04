"""Tests for the /users endpoint.

Demonstrates:
  - Basic CRUD operations
  - Parameterized tests
  - Custom assertion helpers
  - Response-time checks
"""

import pytest

from core.assertions import (
    assert_json_key,
    assert_json_list,
    assert_json_schema,
    assert_response_time,
    assert_status,
)

USER_SCHEMA = ["id", "name", "username", "email"]


class TestGetUsers:
    """GET /users -- list & single-resource retrieval."""

    def test_list_users_returns_200(self, api):
        resp = api.get("/users")
        assert_status(resp, 200)
        assert_json_list(resp, min_length=1)

    def test_list_users_schema(self, api):
        resp = api.get("/users")
        assert_status(resp, 200)
        assert_json_schema(resp, USER_SCHEMA)

    @pytest.mark.parametrize("user_id", [1, 2, 3])
    def test_get_user_by_id(self, api, user_id):
        resp = api.get(f"/users/{user_id}")
        assert_status(resp, 200)
        assert_json_key(resp, "id", user_id)

    def test_get_nonexistent_user_returns_404(self, api):
        resp = api.get("/users/9999")
        assert_status(resp, 404)

    @pytest.mark.performance
    def test_list_users_performance(self, api):
        resp = api.get("/users")
        assert_status(resp, 200)
        assert_response_time(resp, max_ms=3000)


class TestCreateUser:
    """POST /users -- resource creation."""

    def test_create_user_returns_201(self, api):
        payload = {
            "name": "Test User",
            "username": "testuser",
            "email": "test@example.com",
        }
        resp = api.post("/users", json=payload)
        assert_status(resp, 201)
        assert_json_key(resp, "name", "Test User")
        assert_json_key(resp, "id")  # server should assign an id

    def test_create_user_with_full_payload(self, api):
        payload = {
            "name": "Full User",
            "username": "fulluser",
            "email": "full@example.com",
            "phone": "1-234-567-8900",
            "website": "fulluser.dev",
        }
        resp = api.post("/users", json=payload)
        assert_status(resp, 201)
        assert_json_key(resp, "email", "full@example.com")


class TestUpdateUser:
    """PUT / PATCH /users/:id -- resource updates."""

    def test_put_user(self, api):
        payload = {"name": "Updated Name", "username": "updated", "email": "u@e.com"}
        resp = api.put("/users/1", json=payload)
        assert_status(resp, 200)
        assert_json_key(resp, "name", "Updated Name")

    def test_patch_user(self, api):
        resp = api.patch("/users/1", json={"name": "Patched"})
        assert_status(resp, 200)
        assert_json_key(resp, "name", "Patched")


class TestDeleteUser:
    """DELETE /users/:id -- resource deletion."""

    def test_delete_user(self, api):
        resp = api.delete("/users/1")
        assert_status(resp, 200)
