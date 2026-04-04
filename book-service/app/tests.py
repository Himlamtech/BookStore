from django.test import Client, TestCase

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class BookApiTests(TestCase):
    """Tests for book CRUD endpoints."""

    def setUp(self) -> None:
        self.client = Client()

    def test_post_book_valid_payload_returns_created(self) -> None:
        response = self.client.post(
            "/books/",
            data={
                "title": "Clean Code",
                "author": "Robert C. Martin",
                "summary": "A practical guide to writing maintainable software.",
                "price": "19.99",
                "stock": 5,
            },
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["title"], "Clean Code")
        self.assertEqual(
            response.json()["summary"],
            "A practical guide to writing maintainable software.",
        )

    def test_get_books_after_create_returns_list(self) -> None:
        self.client.post(
            "/books/",
            data={
                "title": "Django 4",
                "author": "Team",
                "summary": "A concise primer for Django developers.",
                "price": "9.99",
                "stock": 10,
            },
            content_type="application/json",
            **INTERNAL_HEADERS,
        )

        response = self.client.get("/books/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_post_book_without_auth_returns_unauthorized(self) -> None:
        response = self.client.post(
            "/books/",
            data={
                "title": "Unauthorized",
                "author": "Anon",
                "summary": "Hidden from anonymous users.",
                "price": "9.99",
                "stock": 1,
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 401)
