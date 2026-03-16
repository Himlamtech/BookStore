from django.test import Client, TestCase


class CategoryApiTests(TestCase):
    """Tests for category endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_category_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/categories/",
            data={"name": "Programming", "description": "Technical books"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["name"], "Programming")

    def test_get_categories_after_create_returns_list(self) -> None:
        self.client.post(
            "/categories/",
            data={"name": "Fiction", "description": "Stories"},
            content_type="application/json",
        )

        response = self.client.get("/categories/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
