from unittest.mock import Mock, patch

import requests
from rest_framework.test import APIRequestFactory
from django.test import TestCase

from app.views import OrderListCreate


class OrderApiTests(TestCase):
    """Tests for order creation and upstream integration handling."""

    def setUp(self) -> None:
        self.factory = APIRequestFactory()
        self.view = OrderListCreate.as_view()

    @patch("app.views.requests.post")
    def test_post_order_when_pay_and_ship_ok_returns_confirmed(self, mock_post: Mock) -> None:
        pay_response = Mock()
        pay_response.raise_for_status.return_value = None
        pay_response.json.return_value = {"id": 1}

        ship_response = Mock()
        ship_response.raise_for_status.return_value = None

        mock_post.side_effect = [pay_response, ship_response]

        request = self.factory.post(
            "/orders/",
            {
                "customer_id": 1,
                "items": [{"book_id": 1, "quantity": 2, "unit_price": "10.00"}],
                "payment_method": "CARD",
                "shipping_address": "123 Main St",
            },
            format="json",
        )

        response = self.view(request)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "CONFIRMED")

    @patch("app.views.requests.post")
    def test_post_order_when_pay_fails_returns_bad_gateway(self, mock_post: Mock) -> None:
        mock_post.side_effect = requests.RequestException("pay down")

        request = self.factory.post(
            "/orders/",
            {
                "customer_id": 2,
                "items": [{"book_id": 3, "quantity": 1, "unit_price": "20.00"}],
            },
            format="json",
        )

        response = self.view(request)

        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.data["error"], "Payment service unavailable")
