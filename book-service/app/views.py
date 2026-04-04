from __future__ import annotations

import os
from typing import Any

import requests
from django.db.models import Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Book
from app.serializers import BookSerializer

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000")
INTERNAL_SERVICE_TOKEN = os.environ.get(
    "INTERNAL_SERVICE_TOKEN",
    "bookstore-internal-token",
).strip()


def _is_internal_request(request) -> bool:
    """Return whether the request belongs to the trusted system actor."""
    token = request.headers.get("X-Internal-Token", "").strip()
    return bool(INTERNAL_SERVICE_TOKEN) and token == INTERNAL_SERVICE_TOKEN


def _current_account(request) -> tuple[dict[str, Any] | None, Response | None]:
    """Resolve the current actor from auth-service or the internal token."""
    if _is_internal_request(request):
        return {"permissions": ["*"]}, None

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


class BookListCreate(APIView):
    """List all books or create a new book."""

    def get(self, request) -> Response:
        books = Book.objects.all()
        query = request.GET.get("q", "").strip()
        category_id = request.GET.get("category_id", "").strip()
        stock_filter = request.GET.get("stock", "").strip()
        sort = request.GET.get("sort", "").strip()

        if query:
            books = books.filter(Q(title__icontains=query) | Q(author__icontains=query))
        if category_id:
            books = books.filter(catalog_id=category_id)
        if stock_filter == "in":
            books = books.filter(stock__gt=0)
        elif stock_filter == "out":
            books = books.filter(stock__lte=0)

        sort_map = {
            "price-asc": "price",
            "price-desc": "-price",
            "title-asc": "title",
            "title-desc": "-title",
            "newest": "-created_at",
            "stock-desc": "-stock",
        }
        books = books.order_by(sort_map.get(sort, "-created_at"))
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

    def post(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_books"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = BookSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BookDetail(APIView):
    """Retrieve, update, or delete a book."""

    def get(self, request, pk: int) -> Response:
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({"error": "Book not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = BookSerializer(book)
        return Response(serializer.data)

    def put(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_books"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({"error": "Book not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = BookSerializer(book, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_books"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({"error": "Book not found"}, status=status.HTTP_404_NOT_FOUND)
        book.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
