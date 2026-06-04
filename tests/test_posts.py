"""Tests for the /posts and /posts/:id/comments endpoints.

Demonstrates:
  - Relationship / nested-resource testing
  - Query-parameter filtering
  - Boundary testing
"""

import pytest

from core.assertions import (
    assert_json_key,
    assert_json_list,
    assert_json_schema,
    assert_status,
)

POST_SCHEMA = ["id", "userId", "title", "body"]
COMMENT_SCHEMA = ["id", "postId", "name", "email", "body"]


class TestGetPosts:
    """GET /posts"""

    def test_list_posts(self, api):
        resp = api.get("/posts")
        assert_status(resp, 200)
        assert_json_list(resp, min_length=1)

    def test_list_posts_schema(self, api):
        resp = api.get("/posts")
        assert_status(resp, 200)
        assert_json_schema(resp, POST_SCHEMA)

    def test_get_single_post(self, api):
        resp = api.get("/posts/1")
        assert_status(resp, 200)
        assert_json_key(resp, "userId")
        assert_json_key(resp, "id", 1)

    def test_filter_posts_by_user(self, api):
        resp = api.get("/posts", params={"userId": 1})
        assert_status(resp, 200)
        assert_json_list(resp, min_length=1)
        for post in resp.json_body:
            assert post["userId"] == 1, f"Post {post['id']} has wrong userId"


class TestPostComments:
    """GET /posts/:id/comments -- nested resource."""

    def test_get_comments_for_post(self, api):
        resp = api.get("/posts/1/comments")
        assert_status(resp, 200)
        assert_json_list(resp, min_length=1)
        assert_json_schema(resp, COMMENT_SCHEMA)

    def test_comments_belong_to_post(self, api):
        post_id = 1
        resp = api.get(f"/posts/{post_id}/comments")
        assert_status(resp, 200)
        for comment in resp.json_body:
            assert comment["postId"] == post_id

    def test_comments_have_valid_email(self, api):
        resp = api.get("/posts/1/comments")
        assert_status(resp, 200)
        for comment in resp.json_body:
            assert "@" in comment["email"], (
                f"Comment {comment['id']} has invalid email: {comment['email']}"
            )


class TestCreatePost:
    """POST /posts"""

    def test_create_post(self, api):
        payload = {"title": "New Post", "body": "Content here", "userId": 1}
        resp = api.post("/posts", json=payload)
        assert_status(resp, 201)
        assert_json_key(resp, "title", "New Post")

    @pytest.mark.parametrize(
        "title, body",
        [
            ("Short", "B"),
            ("A" * 200, "Long title post"),
            ("Special <>&chars", "Body with special chars"),
        ],
        ids=["short-values", "long-title", "special-chars"],
    )
    def test_create_post_boundary(self, api, title, body):
        payload = {"title": title, "body": body, "userId": 1}
        resp = api.post("/posts", json=payload)
        assert_status(resp, 201)
        assert_json_key(resp, "title", title)
