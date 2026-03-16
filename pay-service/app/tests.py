from django.test import Client, TestCase


class PaymentApiTests(TestCase):
    """Tests for payment endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_payment_reserve_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/payments/reserve/",
            data={"order_id": 1, "amount": "99.50", "method": "CARD"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "RESERVED")

    def test_post_payment_confirm_existing_payment_returns_confirmed(self) -> None:
        created = self.client.post(
            "/payments/reserve/",
            data={"order_id": 2, "amount": "10.00", "method": "COD"},
            content_type="application/json",
        ).json()

        response = self.client.post(f"/payments/{created['id']}/confirm/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "CONFIRMED")
