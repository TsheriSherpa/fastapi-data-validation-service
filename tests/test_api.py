"""Integration tests for the POST /validate endpoint.

Uses FastAPI's TestClient so no live server is required.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, raise_server_exceptions=True)


def post(payload: dict) -> tuple:
    """POST payload to /validate and return (status_code, body)."""
    response = client.post("/validate", json=payload)
    return response.status_code, response.json()


# ─────────────────────────────────────────────────────────────────────────────
# Happy path
# ─────────────────────────────────────────────────────────────────────────────


class TestValidRequests:
    """Fully valid payloads must return HTTP 200 with success=True."""

    @pytest.mark.parametrize("payload", [
        {
            "full_name": "François Tremblay",
            "email": "f.tremblay@example.com",
            "phone": "+1 (514) 555-1234",
        },
        {
            "full_name": "Anne-Marie O'Connor",
            "email": "anne.oconnor@test.ca",
            "phone": "416-555-1234",
        },
        {
            "full_name": "Jean-Pierre Levesque",
            "email": "jp.levesque@gmail.com",
            "phone": "5145551234",
        },
        {
            "full_name": "Chloë Dubois",
            "email": "chloe.dubois@hotmail.com",
            "phone": "(647) 555-9999",
        },
        {
            "full_name": "John Smith",
            "email": "john.smith@example.com",
            "phone": "+1-800-555-1234",
        },
    ])
    def test_valid_payload_returns_200(self, payload):
        """Valid payload must return HTTP 200."""
        status, body = post(payload)
        assert status == 200

    def test_valid_payload_success_true(self):
        """Valid payload must include success=True."""
        _, body = post({
            "full_name": "John Smith",
            "email": "john@example.com",
            "phone": "416-555-1234",
        })
        assert body["success"] is True

    def test_valid_payload_empty_errors(self):
        """Valid payload must include an empty errors dict."""
        _, body = post({
            "full_name": "John Smith",
            "email": "john@example.com",
            "phone": "416-555-1234",
        })
        assert body["errors"] == {}


# ─────────────────────────────────────────────────────────────────────────────
# Validation failures
# ─────────────────────────────────────────────────────────────────────────────


class TestInvalidRequests:
    """Invalid payloads must return HTTP 422 with success=False."""

    def test_all_fields_invalid_returns_422(self):
        """All-invalid payload must return HTTP 422."""
        status, _ = post({
            "full_name": "Mr. John Doe",
            "email": "missing@",
            "phone": "123",
        })
        assert status == 422

    def test_all_fields_invalid_success_false(self):
        """All-invalid payload must include success=False."""
        _, body = post({
            "full_name": "Mr. John Doe",
            "email": "missing@",
            "phone": "123",
        })
        assert body["success"] is False

    def test_all_fields_invalid_returns_all_error_keys(self):
        """All-invalid payload must return errors for every field."""
        _, body = post({
            "full_name": "Mr. John Doe",
            "email": "missing@",
            "phone": "123",
        })
        assert set(body["errors"].keys()) == {"full_name", "email", "phone"}

    def test_only_name_invalid(self):
        """Only invalid name must return exactly one error key."""
        _, body = post({
            "full_name": "Madonna",
            "email": "valid@example.com",
            "phone": "416-555-1234",
        })
        assert body["success"] is False
        assert "full_name" in body["errors"]
        assert "email" not in body["errors"]
        assert "phone" not in body["errors"]

    def test_only_email_invalid(self):
        """Only invalid email must return exactly one error key."""
        _, body = post({
            "full_name": "John Smith",
            "email": "not-an-email",
            "phone": "416-555-1234",
        })
        assert body["success"] is False
        assert "email" in body["errors"]
        assert "full_name" not in body["errors"]
        assert "phone" not in body["errors"]

    def test_only_phone_invalid(self):
        """Only invalid phone must return exactly one error key."""
        _, body = post({
            "full_name": "John Smith",
            "email": "valid@example.com",
            "phone": "000-000-0000",
        })
        assert body["success"] is False
        assert "phone" in body["errors"]
        assert "full_name" not in body["errors"]
        assert "email" not in body["errors"]

    def test_error_values_are_strings(self):
        """Error values in the response must be non-empty strings."""
        _, body = post({
            "full_name": "Madonna",
            "email": "bad",
            "phone": "123",
        })
        for key, msg in body["errors"].items():
            assert isinstance(msg, str), f"{key} error is not a string"
            assert len(msg) > 0, f"{key} error is an empty string"


# ─────────────────────────────────────────────────────────────────────────────
# Schema / contract
# ─────────────────────────────────────────────────────────────────────────────


class TestResponseContract:
    """Response body must always contain 'success' and 'errors' keys."""

    def test_response_has_success_key_on_valid(self):
        """Success response must contain a 'success' key."""
        _, body = post({
            "full_name": "John Smith",
            "email": "j@example.com",
            "phone": "416-555-1234",
        })
        assert "success" in body

    def test_response_has_errors_key_on_valid(self):
        """Success response must contain an 'errors' key."""
        _, body = post({
            "full_name": "John Smith",
            "email": "j@example.com",
            "phone": "416-555-1234",
        })
        assert "errors" in body

    def test_response_has_success_key_on_invalid(self):
        """Error response must contain a 'success' key."""
        _, body = post({
            "full_name": "Bad",
            "email": "bad",
            "phone": "bad",
        })
        assert "success" in body

    def test_response_has_errors_key_on_invalid(self):
        """Error response must contain an 'errors' key."""
        _, body = post({
            "full_name": "Bad",
            "email": "bad",
            "phone": "bad",
        })
        assert "errors" in body

    def test_missing_field_returns_422(self):
        """Missing required field must return HTTP 422."""
        response = client.post("/validate", json={
            "full_name": "John Smith",
            "email": "j@example.com",
        })
        assert response.status_code == 422

    def test_empty_body_returns_422(self):
        """Empty body must return HTTP 422."""
        response = client.post("/validate", json={})
        assert response.status_code == 422
