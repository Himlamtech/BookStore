from django.test import Client, TestCase


class ShipmentApiTests(TestCase):
    """Tests for shipment endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_shipment_reserve_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/shipments/reserve/",
            data={"order_id": 1, "address": "HCM City"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "RESERVED")

    def test_post_shipment_cancel_existing_shipment_returns_cancelled(self) -> None:
        created = self.client.post(
            "/shipments/reserve/",
            data={"order_id": 3, "address": "Danang"},
            content_type="application/json",
        ).json()

        response = self.client.post(f"/shipments/{created['id']}/cancel/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "CANCELLED")
