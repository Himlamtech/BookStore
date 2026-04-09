from __future__ import annotations

from typing import Any

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.config import AUTH_SERVICE_URL, INTERNAL_SERVICE_TOKEN
from app.models import RecommendationCache
from app.rag_service import answer_catalog_question, ensure_index_ready, reindex_catalog
from app.recommendation_service import (
    explain_recommendation,
    get_recommendations_payload,
)


def _is_internal_request(request) -> bool:
    """Return whether the request belongs to the trusted system actor."""
    token = request.headers.get("X-Internal-Token", "").strip()
    return bool(INTERNAL_SERVICE_TOKEN) and token == INTERNAL_SERVICE_TOKEN


def _service_headers() -> dict[str, str]:
    """Return headers for internal service-to-service calls."""
    if not INTERNAL_SERVICE_TOKEN:
        return {}
    return {"X-Internal-Token": INTERNAL_SERVICE_TOKEN}


def _current_account(request) -> tuple[dict[str, Any] | None, Response | None]:
    """Resolve the current actor from auth-service or the internal token."""
    if _is_internal_request(request):
        return {"role": "SYSTEM", "permissions": ["*"]}, None

    authorization = request.headers.get("Authorization", "").strip()
    if not authorization:
        return None, Response(
            {"error": "Authentication required"},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    try:
        response = requests.get(
            f"{AUTH_SERVICE_URL}/auth/me/",
            headers={"Authorization": authorization},
            timeout=5,
        )
        if response.status_code == status.HTTP_401_UNAUTHORIZED:
            return None, Response(
                {"error": "Invalid or expired token"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException:
        return None, Response(
            {"error": "Auth service unavailable"},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    except ValueError:
        return None, Response(
            {"error": "Auth service returned invalid payload"},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    if not isinstance(payload, dict):
        return None, Response(
            {"error": "Auth service returned invalid payload"},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    return payload, None


def _has_permission(account: dict[str, Any], permission: str) -> bool:
    """Return whether the resolved account has the requested permission."""
    permissions = account.get("permissions", [])
    return "*" in permissions or permission in permissions


def _account_profile_id(account: dict[str, Any]) -> int | None:
    """Return the customer profile id from the auth payload when present."""
    profile_id = account.get("profile_id")
    if isinstance(profile_id, int):
        return profile_id
    return None


class Recommendations(APIView):
    """Get AI-based book recommendations for a customer."""

    def get(self, request, customer_id: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if (
            not _is_internal_request(request)
            and account.get("role") == "CUSTOMER"
            and _account_profile_id(account) != customer_id
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        if not _is_internal_request(request) and account.get("role") != "CUSTOMER":
            if not _has_permission(account, "view_customers"):
                return Response(
                    {"error": "Forbidden"},
                    status=status.HTTP_403_FORBIDDEN,
                )

        payload = get_recommendations_payload(customer_id)
        return Response(payload)


class RecommendationExplain(APIView):
    """Explain why a book was recommended to a customer."""

    def post(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        customer_id = int(request.data.get("customer_id", 0))
        book_id = int(request.data.get("book_id", 0))
        if customer_id <= 0 or book_id <= 0:
            return Response(
                {"error": "customer_id and book_id are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if (
            not _is_internal_request(request)
            and account.get("role") == "CUSTOMER"
            and _account_profile_id(account) != customer_id
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        if not _is_internal_request(request) and account.get("role") != "CUSTOMER":
            if not _has_permission(account, "view_customers"):
                return Response(
                    {"error": "Forbidden"},
                    status=status.HTTP_403_FORBIDDEN,
                )
        return Response(explain_recommendation(customer_id, book_id))


class RagQuery(APIView):
    """Answer a natural-language bookstore question with RAG."""

    def post(self, request) -> Response:
        question = str(request.data.get("question", "")).strip()
        if not question:
            return Response(
                {"error": "question is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        customer_id_raw = request.data.get("customer_id")
        customer_id = int(customer_id_raw) if str(customer_id_raw or "").isdigit() else None
        book_id_raw = request.data.get("book_id")
        book_id = int(book_id_raw) if str(book_id_raw or "").isdigit() else None

        account: dict[str, Any] | None = None
        authorization = request.headers.get("Authorization", "").strip()
        if _is_internal_request(request) or authorization:
            account, error = _current_account(request)
            if error is not None:
                return error
        elif customer_id is not None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if account is not None and customer_id is not None:
            if (
                not _is_internal_request(request)
                and account.get("role") == "CUSTOMER"
                and _account_profile_id(account) != customer_id
            ):
                return Response(
                    {"error": "Forbidden"},
                    status=status.HTTP_403_FORBIDDEN,
                )

        payload = answer_catalog_question(
            question=question,
            customer_id=customer_id,
            book_id=book_id,
        )
        return Response(payload)


class RagReindex(APIView):
    """Rebuild the RAG index from live service data."""

    def post(self, request) -> Response:
        if not _is_internal_request(request):
            account, error = _current_account(request)
            if error is not None:
                return error
            if account is None or not _has_permission(account, "manage_books"):
                return Response(
                    {"error": "Forbidden"},
                    status=status.HTTP_403_FORBIDDEN,
                )
        payload = reindex_catalog()
        status_code = status.HTTP_200_OK if payload.get("ok") else status.HTTP_502_BAD_GATEWAY
        return Response(payload, status=status_code)


class RagStatus(APIView):
    """Report AI cache status for observability and frontend health checks."""

    def get(self, request) -> Response:
        index_status = ensure_index_ready()
        cache_count = RecommendationCache.objects.count()
        return Response(
            {
                "ok": True,
                "vector_index_ready": bool(index_status["ready"]),
                "recommendation_cache_count": cache_count,
            }
        )
