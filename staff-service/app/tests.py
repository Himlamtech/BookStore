from django.test import Client, TestCase

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class StaffApiTests(TestCase):
    """Tests for staff endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_staff_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/staff/",
            data={"name": "John", "email": "john@shop.com", "role": "EDITOR"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["email"], "john@shop.com")

    def test_get_staff_after_create_returns_list(self) -> None:
        self.client.post(
            "/staff/",
            data={"name": "Amy", "email": "amy@shop.com", "role": "ADMIN"},
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        response = self.client.get("/staff/", **INTERNAL_HEADERS)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
