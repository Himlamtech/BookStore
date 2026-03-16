from django.test import Client, TestCase


class ReviewApiTests(TestCase):
    """Tests for review endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_review_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/reviews/",
            data={"customer_id": 1, "book_id": 2, "rating": 5, "comment": "Great"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["rating"], 5)

    def test_get_reviews_by_book_after_create_returns_list(self) -> None:
        self.client.post(
            "/reviews/",
            data={"customer_id": 3, "book_id": 9, "rating": 4, "comment": "Good"},
            content_type="application/json",
        )

        response = self.client.get("/reviews/book/9/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
