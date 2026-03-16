from unittest.mock import Mock, patch

import requests
from rest_framework.test import APIRequestFactory
from django.test import TestCase

from app.views import Recommendations


class RecommendationApiTests(TestCase):
    """Tests for recommendations endpoint."""

    def setUp(self) -> None:
        self.factory = APIRequestFactory()
        self.view = Recommendations.as_view()

    @patch("app.views.requests.get")
    def test_get_recommendations_when_book_service_available_returns_ids(self, mock_get: Mock) -> None:
        orders_response = Mock()
        orders_response.raise_for_status.return_value = None
        orders_response.json.return_value = [{"customer_id": 1, "items": [{"book_id": 1}]}]
        orders_response.status_code = 200

        books_response = Mock()
        books_response.raise_for_status.return_value = None
        books_response.json.return_value = [{"id": 1, "title": "A"}, {"id": 2, "title": "B"}]
        books_response.status_code = 200

        review_response_book1 = Mock()
        review_response_book1.status_code = 200
        review_response_book1.json.return_value = [{"rating": 5}]

        review_response_book2 = Mock()
        review_response_book2.status_code = 200
        review_response_book2.json.return_value = [{"rating": 4}, {"rating": 5}]

        mock_get.side_effect = [
            orders_response,
            books_response,
            review_response_book1,
            review_response_book2,
        ]

        request = self.factory.get("/recommendations/1/")
        response = self.view(request, customer_id=1)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["recommended_book_ids"], [2])

    @patch("app.views.requests.get")
    def test_get_recommendations_when_book_service_down_returns_bad_gateway(self, mock_get: Mock) -> None:
        orders_response = Mock()
        orders_response.raise_for_status.return_value = None
        orders_response.json.return_value = []
        orders_response.status_code = 200

        books_response = Mock()
        books_response.raise_for_status.side_effect = requests.RequestException("book down")

        mock_get.side_effect = [orders_response, books_response]

        request = self.factory.get("/recommendations/1/")
        response = self.view(request, customer_id=1)

        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.data["error"], "Book service unavailable")
