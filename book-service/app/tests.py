from django.test import Client, TestCase


class BookApiTests(TestCase):
    """Tests for book CRUD endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_book_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/books/",
            data={"title": "Clean Code", "author": "Robert C. Martin", "price": "19.99", "stock": 5},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["title"], "Clean Code")

    def test_get_books_after_create_returns_list(self) -> None:
        self.client.post(
            "/books/",
            data={"title": "Django 4", "author": "Team", "price": "9.99", "stock": 10},
            content_type="application/json",
        )

        response = self.client.get("/books/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
