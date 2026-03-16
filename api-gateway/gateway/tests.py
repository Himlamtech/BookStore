from unittest.mock import Mock, patch

import requests
from django.test import RequestFactory, TestCase

from gateway.views import book_list, customer_list, home, order_list


class GatewayTemplateTests(TestCase):
    """Tests for gateway-rendered frontend pages."""

    def setUp(self) -> None:
        self.factory = RequestFactory()

    def test_get_home_returns_ok(self) -> None:
        request = self.factory.get("/")

        response = home(request)

        self.assertEqual(response.status_code, 200)
        self.assertIn("BookStore", response.content.decode())

    @patch("gateway.views.requests.get")
    def test_get_books_page_renders_rows(self, mock_get: Mock) -> None:
        response_get = Mock()
        response_get.raise_for_status.return_value = None
        response_get.json.return_value = [
            {"id": 1, "title": "B", "author": "A", "price": "10.00", "stock": 1}
        ]
        mock_get.return_value = response_get

        request = self.factory.get("/books/")
        response = book_list(request)

        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertIn("Book Management", content)
        self.assertIn("B", content)

    @patch("gateway.views.requests.get")
    @patch("gateway.views.requests.post")
    def test_post_customers_page_creates_and_renders(self, mock_post: Mock, mock_get: Mock) -> None:
        response_post = Mock()
        response_post.raise_for_status.return_value = None
        mock_post.return_value = response_post

        response_get = Mock()
        response_get.raise_for_status.return_value = None
        response_get.json.return_value = [{"id": 1, "name": "Alice", "email": "alice@example.com"}]
        mock_get.return_value = response_get

        request = self.factory.post("/customers/", data={"name": "Alice", "email": "alice@example.com"})
        response = customer_list(request)

        self.assertEqual(response.status_code, 200)
        self.assertIn("alice@example.com", response.content.decode())

    @patch("gateway.views.requests.get")
    def test_get_orders_when_upstream_error_shows_error_box(self, mock_get: Mock) -> None:
        mock_get.side_effect = requests.RequestException("order service down")

        request = self.factory.get("/orders/")
        response = order_list(request)

        self.assertEqual(response.status_code, 200)
        self.assertIn("order service down", response.content.decode())
