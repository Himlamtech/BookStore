from django.test import Client, TestCase
from unittest.mock import patch

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class ShipmentApiTests(TestCase):
    """Tests for shipment endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_shipment_reserve_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/shipments/reserve/",
            data={"order_id": 1, "address": "HCM City"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "PROCESSING")

    def test_post_shipment_cancel_existing_shipment_returns_cancelled(self) -> None:
        created = self.client.post(
            "/shipments/reserve/",
            data={"order_id": 3, "address": "Danang"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        ).json()

        response = self.client.post(
            f"/shipments/{created['id']}/cancel/",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "CANCELLED")

    def test_get_shipment_by_order_customer_owner_returns_shipments(self) -> None:
        created = self.client.post(
            "/shipments/reserve/",
            data={"order_id": 4, "address": "HCM City"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        ).json()

        with (
            patch("app.views._current_account") as current_account,
            patch("app.views._require_order_owner_or_admin") as require_order_owner_or_admin,
        ):
            current_account.return_value = (
                {"role": "CUSTOMER", "profile_id": 11, "permissions": ["view_orders"]},
                None,
            )
            require_order_owner_or_admin.return_value = None
            response = self.client.get("/shipments/4/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["id"], created["id"])
