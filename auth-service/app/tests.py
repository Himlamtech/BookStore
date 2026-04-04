from __future__ import annotations

from unittest.mock import Mock, patch

from django.test import Client, TestCase


class AuthApiTests(TestCase):
    """Tests for auth-service account endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    @patch("app.views.requests.request")
    def test_post_register_customer_when_profile_created_returns_token(
        self,
        mock_request: Mock,
    ) -> None:
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.status_code = 201
        mock_response.json.return_value = {
            "id": 8,
            "name": "Alice",
            "email": "alice@example.com",
        }
        mock_request.return_value = mock_response

        response = self.client.post(
            "/auth/register/",
            data={
                "name": "Alice",
                "email": "alice@example.com",
                "password": "secret123",
                "role": "CUSTOMER",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        payload = response.json()
        self.assertIn("token", payload)
        self.assertEqual(payload["account"]["role"], "CUSTOMER")
        self.assertEqual(payload["account"]["profile_id"], 8)

    @patch("app.views.requests.request")
    def test_post_login_when_credentials_valid_returns_token(
        self, mock_request: Mock
    ) -> None:
        register_response = Mock()
        register_response.raise_for_status.return_value = None
        register_response.status_code = 201
        register_response.json.return_value = {
            "id": 3,
            "name": "Alice",
            "email": "alice@example.com",
        }
        mock_request.return_value = register_response

        self.client.post(
            "/auth/register/",
            data={
                "name": "Alice",
                "email": "alice@example.com",
                "password": "secret123",
                "role": "CUSTOMER",
            },
            content_type="application/json",
        )

        response = self.client.post(
            "/auth/login/",
            data={"email": "alice@example.com", "password": "secret123"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.json())

    def test_post_register_manager_from_public_request_returns_forbidden(self) -> None:
        response = self.client.post(
            "/auth/register/",
            data={
                "name": "Manager",
                "email": "manager-public@example.com",
                "password": "secret123",
                "role": "MANAGER",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.json()["error"],
            "Public registration only supports customer accounts",
        )

    @patch("app.views.requests.request")
    def test_post_register_staff_from_internal_request_returns_token(
        self,
        mock_request: Mock,
    ) -> None:
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.status_code = 201
        mock_response.json.return_value = {
            "id": 9,
            "name": "Ops Staff",
            "email": "ops@example.com",
            "role": "EDITOR",
        }
        mock_request.return_value = mock_response

        response = self.client.post(
            "/auth/register/",
            data={
                "name": "Ops Staff",
                "email": "ops@example.com",
                "password": "secret123",
                "role": "STAFF",
                "staff_role": "EDITOR",
            },
            content_type="application/json",
            HTTP_X_INTERNAL_TOKEN="bookstore-internal-token",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["account"]["role"], "STAFF")

    @patch("app.views.requests.request")
    def test_get_me_when_token_valid_returns_account(self, mock_request: Mock) -> None:
        register_response = Mock()
        register_response.raise_for_status.return_value = None
        register_response.status_code = 201
        register_response.json.return_value = {
            "id": 5,
            "name": "Alice",
            "email": "alice@example.com",
        }
        mock_request.return_value = register_response

        register_payload = self.client.post(
            "/auth/register/",
            data={
                "name": "Alice",
                "email": "alice@example.com",
                "password": "secret123",
                "role": "CUSTOMER",
            },
            content_type="application/json",
        ).json()

        response = self.client.get(
            "/auth/me/",
            HTTP_AUTHORIZATION=f"Bearer {register_payload['token']}",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["email"], "alice@example.com")
