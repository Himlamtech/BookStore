from unittest.mock import Mock, patch

from django.test import Client, TestCase
import requests

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class CustomerApiTests(TestCase):
    """Tests for customer endpoints and cart auto-create call."""

    def setUp(self) -> None:
        self.client = Client()

    @patch("app.views.requests.post")
    def test_post_customer_when_cart_service_ok_returns_created(self, mock_post: Mock) -> None:
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response

        response = self.client.post(
            "/customers/",
            data={"name": "Alice", "email": "alice@example.com"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 201)
        mock_post.assert_called_once()

    @patch("app.views.requests.post")
    def test_post_customer_when_cart_service_down_returns_bad_gateway(self, mock_post: Mock) -> None:
        mock_post.side_effect = requests.RequestException("cart service error")

        response = self.client.post(
            "/customers/",
            data={"name": "Bob", "email": "bob@example.com"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 502)
