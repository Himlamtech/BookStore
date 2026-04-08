from django.test import Client, TestCase
from unittest.mock import patch

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class PaymentApiTests(TestCase):
    """Tests for payment endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_payment_reserve_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/payments/reserve/",
            data={"order_id": 1, "amount": "99.50", "method": "CARD"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "COMPLETED")
        self.assertEqual(response.json()["invoice_status"], "ISSUED")
        self.assertTrue(response.json()["invoice_number"].startswith("INV-1-"))

    def test_post_payment_confirm_existing_payment_returns_confirmed(self) -> None:
        from app.models import Payment

        created = Payment.objects.create(
            order_id=2,
            amount="10.00",
            method="COD",
            status="RESERVED",
            invoice_number="INV-2-000001",
            invoice_status="ISSUED",
        )

        response = self.client.post(
            f"/payments/{created.id}/confirm/",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "CONFIRMED")

    def test_get_payment_by_order_customer_owner_returns_payments(self) -> None:
        created = self.client.post(
            "/payments/reserve/",
            data={"order_id": 4, "amount": "44.00", "method": "CARD"},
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
            response = self.client.get("/payments/4/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["id"], created["id"])
        self.assertEqual(response.json()[0]["invoice_status"], "ISSUED")
