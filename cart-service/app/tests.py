from unittest.mock import Mock, patch

from django.test import Client, TestCase
import requests

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class CartApiTests(TestCase):
    """Tests for cart and cart-item endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_cart_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/carts/",
            data={"customer_id": 1},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["customer_id"], 1)

    def test_post_cart_duplicate_customer_returns_existing_cart(self) -> None:
        first_response = self.client.post(
            "/carts/",
            data={"customer_id": 1},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )
        second_response = self.client.post(
            "/carts/",
            data={"customer_id": 1},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(first_response.status_code, 201)
        self.assertEqual(second_response.status_code, 200)
        self.assertEqual(second_response.json()["customer_id"], 1)

    @patch("app.views.requests.get")
    def test_post_cart_item_when_book_exists_returns_created(self, mock_get: Mock) -> None:
        self.client.post(
            "/carts/",
            data={"customer_id": 1},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {"id": 99, "stock": 5}
        mock_get.return_value = mock_response

        response = self.client.post(
            "/cart-items/",
            data={"cart": 1, "book_id": 99, "quantity": 2},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 201)

    @patch("app.views.requests.get")
    def test_post_cart_item_when_book_service_fails_returns_bad_request(self, mock_get: Mock) -> None:
        self.client.post(
            "/carts/",
            data={"customer_id": 2},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )
        mock_get.side_effect = requests.RequestException("book service fail")

        response = self.client.post(
            "/cart-items/",
            data={"cart": 2, "book_id": 100, "quantity": 1},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())
