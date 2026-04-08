from __future__ import annotations

import os
from typing import Any

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Cart, CartItem
from app.serializers import CartItemSerializer, CartSerializer

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000")
BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")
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


def _require_cart_owner_or_admin(
    request,
    customer_id: int,
) -> tuple[dict[str, Any] | None, Response | None]:
    """Allow either the owner customer or an admin to access a cart."""
    account, error = _current_account(request)
    if error is not None:
        return None, error
    if account is None:
        return None, Response(
            {"error": "Authentication required"},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    if _has_permission(account, "manage_orders") or _has_permission(account, "view_customers"):
        return account, None
    if account.get("role") == "CUSTOMER" and _account_profile_id(account) == customer_id:
        return account, None
    return None, Response(
        {"error": "Forbidden"},
        status=status.HTTP_403_FORBIDDEN,
    )


def _fetch_book(book_id: int) -> tuple[dict | None, str | None]:
    """Fetch a book snapshot from book-service."""
    try:
        resp = requests.get(
            f"{BOOK_SERVICE_URL}/books/{book_id}/",
            headers=_service_headers(),
            timeout=5,
        )
        resp.raise_for_status()
        return resp.json(), None
    except requests.RequestException:
        return None, "Book not found or book-service unavailable"


class CartCreate(APIView):
    """Create a cart for a customer."""

    def post(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or (
            not _is_internal_request(request) and not _has_permission(account, "view_customers")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        customer_id = request.data.get("customer_id")
        if customer_id in (None, ""):
            return Response(
                {"customer_id": ["This field is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            customer_id_int = int(customer_id)
        except (TypeError, ValueError):
            return Response(
                {"customer_id": ["A valid integer is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart, created = Cart.objects.get_or_create(customer_id=customer_id_int)
        response_serializer = CartSerializer(cart)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class CartDetail(APIView):
    """Get the cart for a customer."""

    def get(self, request, customer_id: int) -> Response:
        _, error = _require_cart_owner_or_admin(request, customer_id)
        if error is not None:
            return error
        try:
            cart = Cart.objects.get(customer_id=customer_id)
        except Cart.DoesNotExist:
            return Response({"error": "Cart not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = CartSerializer(cart)
        return Response(serializer.data)


class CartItemCreate(APIView):
    """Add an item to a cart. Validates book via book-service."""

    def post(self, request) -> Response:
        book_id = int(request.data.get("book_id", 0) or 0)
        quantity = int(request.data.get("quantity", 0) or 0)
        cart_id = int(request.data.get("cart", 0) or 0)

        if not book_id:
            return Response({"error": "book_id is required"}, status=status.HTTP_400_BAD_REQUEST)
        if not cart_id:
            return Response({"error": "cart is required"}, status=status.HTTP_400_BAD_REQUEST)
        if quantity <= 0:
            return Response({"error": "quantity must be greater than 0"}, status=status.HTTP_400_BAD_REQUEST)

        book, error = _fetch_book(book_id)
        if error is not None or book is None:
            return Response(
                {"error": error},
                status=status.HTTP_400_BAD_REQUEST,
            )

        available_stock = int(book.get("stock", 0))
        try:
            cart = Cart.objects.get(pk=cart_id)
        except Cart.DoesNotExist:
            return Response({"error": "Cart not found"}, status=status.HTTP_404_NOT_FOUND)
        _, error = _require_cart_owner_or_admin(request, int(cart.customer_id))
        if error is not None:
            return error

        existing_item = CartItem.objects.filter(cart=cart, book_id=book_id).first()
        requested_quantity = quantity + (existing_item.quantity if existing_item else 0)
        if requested_quantity > available_stock:
            return Response(
                {"error": f"Only {available_stock} items left in stock"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if existing_item:
            existing_item.quantity = requested_quantity
            existing_item.save(update_fields=["quantity"])
            serializer = CartItemSerializer(existing_item)
            return Response(serializer.data)

        serializer = CartItemSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CartItemDetail(APIView):
    """Update or delete a cart item."""

    def put(self, request, pk: int) -> Response:
        try:
            item = CartItem.objects.get(pk=pk)
        except CartItem.DoesNotExist:
            return Response({"error": "Cart item not found"}, status=status.HTTP_404_NOT_FOUND)
        _, error = _require_cart_owner_or_admin(request, int(item.cart.customer_id))
        if error is not None:
            return error

        quantity = int(request.data.get("quantity", 0) or 0)
        if quantity <= 0:
            return Response({"error": "quantity must be greater than 0"}, status=status.HTTP_400_BAD_REQUEST)

        book, error = _fetch_book(int(item.book_id))
        if error is not None or book is None:
            return Response({"error": error}, status=status.HTTP_400_BAD_REQUEST)

        available_stock = int(book.get("stock", 0))
        if quantity > available_stock:
            return Response(
                {"error": f"Only {available_stock} items left in stock"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = CartItemSerializer(item, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int) -> Response:
        try:
            item = CartItem.objects.get(pk=pk)
        except CartItem.DoesNotExist:
            return Response({"error": "Cart item not found"}, status=status.HTTP_404_NOT_FOUND)
        _, error = _require_cart_owner_or_admin(request, int(item.cart.customer_id))
        if error is not None:
            return error
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
