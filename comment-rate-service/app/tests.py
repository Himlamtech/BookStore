from unittest.mock import Mock, patch

import requests
from django.test import Client, TestCase

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}
CUSTOMER_HEADERS = {"HTTP_AUTHORIZATION": "Bearer test-token"}


class ReviewApiTests(TestCase):
    """Tests for review endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    @patch("app.views.requests.get")
    def test_post_review_valid_payload_returns_created(self, mock_get: Mock) -> None:
        orders_response = Mock()
        orders_response.raise_for_status.return_value = None
        orders_response.json.return_value = [
            {"id": 11, "customer_id": 1, "items": [{"book_id": 2}]}
        ]

        shipments_response = Mock()
        shipments_response.raise_for_status.return_value = None
        shipments_response.json.return_value = [{"id": 4, "status": "DELIVERED"}]

        mock_get.side_effect = [orders_response, shipments_response]

        response = self.client.post(
            "/reviews/create/",
            data={"customer_id": 1, "book_id": 2, "rating": 5, "comment": "Great"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["rating"], 5)

    @patch("app.views.requests.get")
    def test_get_reviews_by_book_after_create_returns_list(self, mock_get: Mock) -> None:
        orders_response = Mock()
        orders_response.raise_for_status.return_value = None
        orders_response.json.return_value = [
            {"id": 12, "customer_id": 3, "items": [{"book_id": 9}]}
        ]

        shipments_response = Mock()
        shipments_response.raise_for_status.return_value = None
        shipments_response.json.return_value = [{"id": 7, "status": "DELIVERED"}]

        mock_get.side_effect = [orders_response, shipments_response]
        self.client.post(
            "/reviews/create/",
            data={"customer_id": 3, "book_id": 9, "rating": 4, "comment": "Good"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        response = self.client.get("/reviews/book/9/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    @patch("app.views.requests.get")
    def test_post_review_when_order_service_fails_returns_bad_gateway(self, mock_get: Mock) -> None:
        mock_get.side_effect = requests.RequestException("order down")

        response = self.client.post(
            "/reviews/create/",
            data={"customer_id": 3, "book_id": 9, "rating": 4, "comment": "Good"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 502)

    @patch("app.views.requests.get")
    def test_post_review_customer_token_without_customer_id_uses_profile_id(
        self, mock_get: Mock
    ) -> None:
        auth_response = Mock()
        auth_response.status_code = 200
        auth_response.raise_for_status.return_value = None
        auth_response.json.return_value = {
            "role": "CUSTOMER",
            "profile_id": 7,
            "permissions": ["review_books"],
        }

        orders_response = Mock()
        orders_response.raise_for_status.return_value = None
        orders_response.json.return_value = [
            {"id": 15, "customer_id": 7, "items": [{"book_id": 9}]}
        ]

        shipments_response = Mock()
        shipments_response.raise_for_status.return_value = None
        shipments_response.json.return_value = [{"id": 9, "status": "DELIVERED"}]

        mock_get.side_effect = [auth_response, orders_response, shipments_response]

        response = self.client.post(
            "/reviews/create/",
            data={"book_id": 9, "rating": 5, "comment": "Verified"},
            content_type="application/json",
            **CUSTOMER_HEADERS,
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["customer_id"], 7)

    @patch("app.views.requests.get")
    def test_post_review_customer_token_with_foreign_customer_id_returns_forbidden(
        self, mock_get: Mock
    ) -> None:
        auth_response = Mock()
        auth_response.status_code = 200
        auth_response.raise_for_status.return_value = None
        auth_response.json.return_value = {
            "role": "CUSTOMER",
            "profile_id": 7,
            "permissions": ["review_books"],
        }
        mock_get.return_value = auth_response

        response = self.client.post(
            "/reviews/create/",
            data={"customer_id": 99, "book_id": 9, "rating": 1, "comment": "Blocked"},
            content_type="application/json",
            **CUSTOMER_HEADERS,
        )

        self.assertEqual(response.status_code, 403)
