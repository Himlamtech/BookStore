from unittest.mock import Mock, patch

import requests
from rest_framework.test import APIRequestFactory
from django.test import TestCase

from app.views import RecommendationExplain, Recommendations, RagQuery

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class RecommendationApiTests(TestCase):
    """Tests for recommendations endpoint."""

    def setUp(self) -> None:
        self.factory = APIRequestFactory()
        self.view = Recommendations.as_view()
        self.explain_view = RecommendationExplain.as_view()
        self.rag_view = RagQuery.as_view()

    @patch("app.views.generate_recommendations")
    def test_get_recommendations_returns_ai_payload(self, mock_generate: Mock) -> None:
        mock_generate.return_value = {
            "customer_id": 1,
            "recommended_book_ids": [2, 3],
            "recommendations": [{"book_id": 2, "reason": "Matched."}],
            "mode": "personalized",
            "profile_summary": "Profile summary.",
        }
        request = self.factory.get("/recommendations/1/", **INTERNAL_HEADERS)
        response = self.view(request, customer_id=1)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["recommended_book_ids"], [2, 3])
        self.assertEqual(response.data["mode"], "personalized")

    @patch("app.views.explain_recommendation")
    def test_post_explain_returns_reason(self, mock_explain: Mock) -> None:
        mock_explain.return_value = {
            "customer_id": 1,
            "book_id": 7,
            "profile_summary": "Profile summary.",
            "explanation": "Matched your reading taste.",
            "mode": "personalized",
        }
        request = self.factory.post(
            "/recommendations/explain/",
            {"customer_id": 1, "book_id": 7},
            format="json",
            **INTERNAL_HEADERS,
        )
        response = self.explain_view(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["book_id"], 7)
        self.assertEqual(response.data["explanation"], "Matched your reading taste.")

    @patch("app.views.answer_catalog_question")
    def test_post_rag_query_returns_answer(self, mock_answer: Mock) -> None:
        mock_answer.return_value = {
            "answer": "Bạn có thể thử cuốn Clean Architecture.",
            "sources": [{"book_id": 1, "title": "Clean Architecture"}],
            "matched_books": [1],
            "citations": [{"book_id": 1, "title": "Clean Architecture"}],
            "model_used": "llama3.1-8b",
            "fallback_used": True,
            "grounded": True,
        }
        request = self.factory.post(
            "/rag/query/",
            {"question": "Sach nao hop voi toi?"},
            format="json",
        )
        response = self.rag_view(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["matched_books"], [1])
        self.assertEqual(response.data["grounded"], True)
