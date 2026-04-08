from unittest.mock import Mock, patch

import requests
from rest_framework.test import APIRequestFactory
from django.test import TestCase

from app.views import OrderListCreate

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class OrderApiTests(TestCase):
    """Tests for order creation and upstream integration handling."""

    def setUp(self) -> None:
        self.factory = APIRequestFactory()
        self.view = OrderListCreate.as_view()

    @patch("app.views.requests.put")
    @patch("app.views.requests.post")
    @patch("app.views.requests.get")
    def test_post_order_when_pay_and_ship_ok_returns_confirmed(
        self,
        mock_get: Mock,
        mock_post: Mock,
        mock_put: Mock,
    ) -> None:
        book_response = Mock()
        book_response.raise_for_status.return_value = None
        book_response.json.return_value = {
            "id": 1,
            "title": "Clean Architecture",
            "author": "Martin",
            "price": "10.00",
            "stock": 5,
            "catalog_id": 1,
        }

        pay_response = Mock()
        pay_response.raise_for_status.return_value = None
        pay_response.json.return_value = {"id": 1}

        ship_response = Mock()
        ship_response.raise_for_status.return_value = None

        mock_get.return_value = book_response
        mock_post.side_effect = [pay_response, ship_response]
        mock_put.return_value = Mock(raise_for_status=Mock())

        request = self.factory.post(
            "/orders/",
            {
                "customer_id": 1,
                "items": [{"book_id": 1, "quantity": 2, "unit_price": "10.00"}],
                "payment_method": "CARD",
                "shipping_address": "123 Main St",
            },
            format="json",
            **INTERNAL_HEADERS,
        )

        response = self.view(request)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "CONFIRMED")

    @patch("app.views.requests.put")
    @patch("app.views.requests.post")
    @patch("app.views.requests.get")
    def test_post_order_when_pay_fails_returns_bad_gateway(
        self,
        mock_get: Mock,
        mock_post: Mock,
        mock_put: Mock,
    ) -> None:
        book_response = Mock()
        book_response.raise_for_status.return_value = None
        book_response.json.return_value = {
            "id": 3,
            "title": "DDD",
            "author": "Evans",
            "price": "20.00",
            "stock": 5,
            "catalog_id": 1,
        }
        mock_get.return_value = book_response
        mock_post.side_effect = requests.RequestException("pay down")
        mock_put.return_value = Mock(raise_for_status=Mock())

        request = self.factory.post(
            "/orders/",
            {
                "customer_id": 2,
                "items": [{"book_id": 3, "quantity": 1, "unit_price": "20.00"}],
            },
            format="json",
            **INTERNAL_HEADERS,
        )

        response = self.view(request)

        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.data["error"], "Payment service unavailable")
