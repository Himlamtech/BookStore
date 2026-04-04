from unittest.mock import Mock, patch

from django.test import Client, TestCase

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class ManagerApiTests(TestCase):
    """Tests for manager endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_manager_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/managers/",
            data={"name": "Lina", "email": "lina@shop.com"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["name"], "Lina")

    def test_get_managers_after_create_returns_list(self) -> None:
        self.client.post(
            "/managers/",
            data={"name": "Tom", "email": "tom@shop.com"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        response = self.client.get("/managers/", **INTERNAL_HEADERS)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    @patch("app.views.requests.get")
    def test_get_report_overview_with_internal_token_returns_kpis(self, mock_get: Mock) -> None:
        orders_response = Mock()
        orders_response.raise_for_status.return_value = None
        orders_response.json.return_value = [{"id": 1, "status": "PENDING"}]

        payments_response = Mock()
        payments_response.raise_for_status.return_value = None
        payments_response.json.return_value = [
            {"id": 1, "order_id": 1, "amount": "20.00", "status": "COMPLETED"}
        ]

        shipments_response = Mock()
        shipments_response.raise_for_status.return_value = None
        shipments_response.json.return_value = [{"id": 1, "order_id": 1, "status": "DELIVERED"}]

        mock_get.side_effect = [orders_response, payments_response, shipments_response]

        response = self.client.get("/reports/overview/", **INTERNAL_HEADERS)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_orders"], 1)
        self.assertEqual(response.json()["revenue"], "20.00")
