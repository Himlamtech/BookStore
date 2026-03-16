from django.test import Client, TestCase


class ManagerApiTests(TestCase):
    """Tests for manager endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_manager_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/managers/",
            data={"name": "Lina", "email": "lina@shop.com"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["name"], "Lina")

    def test_get_managers_after_create_returns_list(self) -> None:
        self.client.post(
            "/managers/",
            data={"name": "Tom", "email": "tom@shop.com"},
            content_type="application/json",
        )

        response = self.client.get("/managers/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
