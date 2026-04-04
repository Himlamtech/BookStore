from __future__ import annotations

import os
from typing import Any

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Review
from app.serializers import ReviewSerializer

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000")
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")
SHIP_SERVICE_URL = os.environ.get("SHIP_SERVICE_URL", "http://ship-service:8000")
INTERNAL_SERVICE_TOKEN = os.environ.get(
    "INTERNAL_SERVICE_TOKEN",
    "bookstore-internal-token",
).strip()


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


def _has_delivered_purchase(customer_id: int, book_id: int) -> tuple[bool, str | None]:
    """Check whether a customer received the given book in a delivered order."""
    try:
        resp = requests.get(
            f"{ORDER_SERVICE_URL}/orders/",
            headers=_service_headers(),
            timeout=5,
        )
        resp.raise_for_status()
    except requests.RequestException:
        return False, "Order service unavailable"

    for order in resp.json():
        if int(order.get("customer_id", 0)) != customer_id:
            continue

        has_book = any(int(item.get("book_id", 0)) == book_id for item in order.get("items", []))
        if not has_book:
            continue

        try:
            shipment_resp = requests.get(
                f"{SHIP_SERVICE_URL}/shipments/{int(order.get('id', 0))}/",
                headers=_service_headers(),
                timeout=5,
            )
            shipment_resp.raise_for_status()
        except requests.RequestException:
            return False, "Shipment service unavailable"

        shipments = shipment_resp.json()
        if any(shipment.get("status") == "DELIVERED" for shipment in shipments):
            return True, None

    return False, None


class ReviewList(APIView):
    """List all reviews with optional filters."""

    def get(self, request) -> Response:
        reviews = Review.objects.all().order_by("-created_at")
        customer_id = request.GET.get("customer_id", "").strip()
        book_id = request.GET.get("book_id", "").strip()

        if customer_id:
            reviews = reviews.filter(customer_id=customer_id)
        if book_id:
            reviews = reviews.filter(book_id=book_id)

        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class ReviewCreate(APIView):
    """Submit a new review."""

    def post(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        customer_id = request.data.get("customer_id")
        book_id = request.data.get("book_id")
        if not book_id:
            return Response(
                {"error": "book_id is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if _is_internal_request(request):
            if not customer_id:
                return Response(
                    {"error": "customer_id and book_id are required"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            if account.get("role") != "CUSTOMER" or not _has_permission(account, "review_books"):
                return Response(
                    {"error": "Forbidden"},
                    status=status.HTTP_403_FORBIDDEN,
                )
            profile_id = _account_profile_id(account)
            if profile_id is None:
                return Response(
                    {"error": "Customer profile is not linked to this account"},
                    status=status.HTTP_403_FORBIDDEN,
                )
            if customer_id is not None and int(customer_id) != profile_id:
                return Response(
                    {"error": "Forbidden"},
                    status=status.HTTP_403_FORBIDDEN,
                )
            customer_id = profile_id

        delivered, error = _has_delivered_purchase(int(customer_id), int(book_id))
        if error is not None:
            return Response({"error": error}, status=status.HTTP_502_BAD_GATEWAY)
        if not delivered:
            return Response(
                {"error": "Customer can only review books from delivered orders"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if Review.objects.filter(customer_id=customer_id, book_id=book_id).exists():
            return Response(
                {"error": "Customer has already reviewed this book"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        review_payload = dict(request.data)
        review_payload["customer_id"] = customer_id
        serializer = ReviewSerializer(data=review_payload)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReviewsByBook(APIView):
    """Get all reviews for a book."""

    def get(self, request, book_id: int) -> Response:
        reviews = Review.objects.filter(book_id=book_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class ReviewsByCustomer(APIView):
    """Get all reviews by a customer."""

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
        if (
            not _is_internal_request(request)
            and account.get("role") != "CUSTOMER"
            and not _has_permission(account, "view_customers")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        reviews = Review.objects.filter(customer_id=customer_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class ReviewDelete(APIView):
    """Update or delete a review."""

    def put(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({"error": "Review not found"}, status=status.HTTP_404_NOT_FOUND)
        if account is None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if (
            not _is_internal_request(request)
            and account.get("role") == "CUSTOMER"
            and _account_profile_id(account) != int(review.customer_id)
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        if (
            not _is_internal_request(request)
            and account.get("role") != "CUSTOMER"
            and not _has_permission(account, "view_customers")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = ReviewSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        try:
            review = Review.objects.get(pk=pk)
        except Review.DoesNotExist:
            return Response({"error": "Review not found"}, status=status.HTTP_404_NOT_FOUND)
        if account is None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if (
            not _is_internal_request(request)
            and account.get("role") == "CUSTOMER"
            and _account_profile_id(account) != int(review.customer_id)
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        if (
            not _is_internal_request(request)
            and account.get("role") != "CUSTOMER"
            and not _has_permission(account, "view_customers")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
