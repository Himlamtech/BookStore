from concurrent.futures import TimeoutError as FutureTimeoutError
from unittest.mock import Mock, patch

import requests
from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory
from django.test import TestCase

from app.ai import generate_answer
from app.clients import ServiceClientError
from app.models import RecommendationCache
from app.views import RecommendationExplain, Recommendations, RagQuery, RagStatus

INTERNAL_HEADERS = {"HTTP_X_INTERNAL_TOKEN": "bookstore-internal-token"}


class RecommendationApiTests(TestCase):
    """Tests for recommendations endpoint."""

    def setUp(self) -> None:
        self.factory = APIRequestFactory()
        self.view = Recommendations.as_view()
        self.explain_view = RecommendationExplain.as_view()
        self.rag_view = RagQuery.as_view()
        self.status_view = RagStatus.as_view()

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

    @patch("app.views.get_recommendations_payload")
    def test_get_recommendations_when_upstream_data_is_unavailable_returns_cached_payload(
        self,
        mock_get_payload: Mock,
    ) -> None:
        mock_get_payload.return_value = {
            "customer_id": 1,
            "recommended_book_ids": [7],
            "recommendations": [{"book_id": 7, "reason": "Cached match."}],
            "mode": "personalized",
            "profile_summary": "Cached profile.",
            "fallback_used": True,
            "cache_hit": True,
        }

        request = self.factory.get("/recommendations/1/", **INTERNAL_HEADERS)
        response = self.view(request, customer_id=1)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["recommended_book_ids"], [7])
        self.assertEqual(response.data["fallback_used"], True)
        self.assertEqual(response.data["cache_hit"], True)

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

    @patch("app.views.ensure_index_ready")
    def test_get_rag_status_when_index_missing_reports_not_ready(self, mock_ensure_index_ready: Mock) -> None:
        mock_ensure_index_ready.return_value = {
            "ready": False,
            "reindexed": False,
        }

        request = self.factory.get("/rag/status/")
        response = self.status_view(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["ok"], True)
        self.assertEqual(response.data["vector_index_ready"], False)


class RecommendationServiceTests(TestCase):
    """Tests for recommendation fallback behavior."""

    @patch("app.recommendation_service.generate_recommendations")
    def test_get_recommendations_payload_when_generation_fails_returns_cache(
        self,
        mock_generate: Mock,
    ) -> None:
        from app.recommendation_service import get_recommendations_payload

        RecommendationCache.objects.create(
            customer_id=9,
            mode="personalized",
            recommended_book_ids=[11],
            explanations=[{"book_id": 11, "reason": "Cached reason."}],
            scores=[{"book_id": 11, "score": 0.91}],
            profile_summary="Cached profile summary.",
        )
        mock_generate.side_effect = ServiceClientError("upstream timed out")

        payload = get_recommendations_payload(9)

        self.assertEqual(payload["recommended_book_ids"], [11])
        self.assertEqual(payload["fallback_used"], True)
        self.assertEqual(payload["cache_hit"], True)

    @patch("app.recommendation_service.generate_recommendations")
    def test_get_recommendations_payload_when_generation_fails_without_cache_returns_empty(
        self,
        mock_generate: Mock,
    ) -> None:
        from app.recommendation_service import get_recommendations_payload

        mock_generate.side_effect = ServiceClientError("upstream timed out")

        payload = get_recommendations_payload(12)

        self.assertEqual(payload["recommended_book_ids"], [])
        self.assertEqual(payload["recommendations"], [])
        self.assertEqual(payload["fallback_used"], True)
        self.assertEqual(payload["mode"], "fallback_empty")


class AiGenerationTests(SimpleTestCase):
    """Tests for AI generation fallback behavior."""

    @patch("app.ai._build_messages", return_value=["message"])
    @patch("app.ai._invoke_with_timeout", side_effect=FutureTimeoutError())
    @patch("app.ai.ChatCerebras")
    def test_generate_answer_when_model_times_out_returns_fallback_payload(
        self,
        mock_chat_cerebras: Mock,
        mock_invoke_with_timeout: Mock,
        mock_build_messages: Mock,
    ) -> None:
        mock_chat_cerebras.return_value = Mock()

        with patch("app.ai.CEREBRAS_API_KEYS", ["key"]), patch(
            "app.ai.CEREBRAS_PRIMARY_MODEL",
            "model",
        ), patch("app.ai.CEREBRAS_FALLBACK_MODEL", ""):
            payload = generate_answer("system", "user")

        self.assertEqual(payload["generated"], False)
        self.assertEqual(payload["fallback_used"], True)
        self.assertIn("timed out", payload["error"])
        self.assertEqual(mock_chat_cerebras.call_count, 1)
        self.assertEqual(mock_invoke_with_timeout.call_count, 1)
        self.assertEqual(mock_build_messages.call_count, 1)
