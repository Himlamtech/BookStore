from __future__ import annotations

import os
from decimal import Decimal
from typing import Any

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Order, OrderItem
from app.serializers import OrderSerializer

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000")
BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")
PAY_SERVICE_URL = os.environ.get("PAY_SERVICE_URL", "http://pay-service:8000")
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


def _book_payload(book: dict, stock: int) -> dict:
    """Build an update payload for a book-service write."""
    return {
        "title": book.get("title", ""),
        "author": book.get("author", ""),
        "price": str(book.get("price", "0")),
        "stock": stock,
        "catalog_id": book.get("catalog_id"),
    }


def _restore_original_stock(book_snapshots: dict[int, dict]) -> None:
    """Restore books to their original stock snapshot after a failed reservation."""
    for book_id, book in book_snapshots.items():
        try:
            requests.put(
                f"{BOOK_SERVICE_URL}/books/{book_id}/",
                json=_book_payload(book, int(book.get("stock", 0))),
                headers=_service_headers(),
                timeout=5,
            ).raise_for_status()
        except requests.RequestException:
            continue


def _increase_stock(book_snapshots: dict[int, dict], quantities: dict[int, int]) -> None:
    """Increase stock for cancelled orders using the current book snapshot."""
    for book_id, quantity in quantities.items():
        book = book_snapshots.get(book_id)
        if book is None:
            continue
        restored_stock = int(book.get("stock", 0)) + quantity
        try:
            requests.put(
                f"{BOOK_SERVICE_URL}/books/{book_id}/",
                json=_book_payload(book, restored_stock),
                headers=_service_headers(),
                timeout=5,
            ).raise_for_status()
        except requests.RequestException:
            continue


class OrderListCreate(APIView):
    """List all orders or create a new order."""

    def get(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        orders = Order.objects.all()
        if (
            not _is_internal_request(request)
            and account.get("role") == "CUSTOMER"
            and _account_profile_id(account) is not None
        ):
            orders = orders.filter(customer_id=_account_profile_id(account))
        elif (
            not _is_internal_request(request)
            and not _has_permission(account, "manage_orders")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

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
        if _is_internal_request(request):
            customer_id = request.data.get("customer_id")
        elif account.get("role") == "CUSTOMER":
            customer_profile_id = _account_profile_id(account)
            if customer_profile_id is None:
                return Response(
                    {"error": "Customer profile is not linked to this account"},
                    status=status.HTTP_403_FORBIDDEN,
                )
            if customer_id is not None and int(customer_id) != customer_profile_id:
                return Response(
                    {"error": "Forbidden"},
                    status=status.HTTP_403_FORBIDDEN,
                )
            customer_id = customer_profile_id
        elif not _has_permission(account, "manage_orders"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )

        items_data = request.data.get("items", [])
        payment_method = request.data.get("payment_method", "CARD")
        shipping_address = request.data.get("shipping_address", "")

        if not customer_id or not items_data:
            return Response(
                {"error": "customer_id and items are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        aggregated_quantities: dict[int, int] = {}
        unit_prices: dict[int, Decimal] = {}
        book_snapshots: dict[int, dict] = {}
        total_amount = Decimal("0")

        for item in items_data:
            book_id = int(item.get("book_id", 0))
            quantity = int(item.get("quantity", 0))
            unit_price = Decimal(str(item.get("unit_price", "0")))
            if book_id <= 0 or quantity <= 0:
                return Response(
                    {"error": "Each item must include a valid book_id and positive quantity"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            try:
                book_resp = requests.get(
                    f"{BOOK_SERVICE_URL}/books/{book_id}/",
                    headers=_service_headers(),
                    timeout=5,
                )
                book_resp.raise_for_status()
                book = book_resp.json()
            except requests.RequestException:
                return Response(
                    {"error": f"Book #{book_id} not found or unavailable"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            aggregated_quantities[book_id] = aggregated_quantities.get(book_id, 0) + quantity
            unit_prices[book_id] = unit_price
            book_snapshots[book_id] = book
            total_amount += unit_price * quantity

        for book_id, quantity in aggregated_quantities.items():
            available_stock = int(book_snapshots[book_id].get("stock", 0))
            if available_stock < quantity:
                return Response(
                    {"error": f"Book #{book_id} only has {available_stock} items left in stock"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # Create order
        order = Order.objects.create(customer_id=customer_id, status="PENDING")

        for item in items_data:
            OrderItem.objects.create(
                order=order,
                book_id=item["book_id"],
                quantity=item["quantity"],
                unit_price=Decimal(str(item["unit_price"])),
            )

        for book_id, quantity in aggregated_quantities.items():
            book = book_snapshots[book_id]
            updated_stock = int(book.get("stock", 0)) - quantity
            try:
                stock_resp = requests.put(
                    f"{BOOK_SERVICE_URL}/books/{book_id}/",
                    json=_book_payload(book, updated_stock),
                    headers=_service_headers(),
                    timeout=5,
                )
                stock_resp.raise_for_status()
            except requests.RequestException:
                _restore_original_stock(book_snapshots)
                order.delete()
                return Response(
                    {"error": "Unable to reserve stock for this order"},
                    status=status.HTTP_502_BAD_GATEWAY,
                )

        # Call pay-service to reserve payment
        try:
            pay_resp = requests.post(
                f"{PAY_SERVICE_URL}/payments/reserve/",
                json={
                    "order_id": order.id,
                    "amount": str(total_amount),
                    "method": payment_method,
                },
                headers=_service_headers(),
                timeout=5,
            )
            pay_resp.raise_for_status()
        except requests.RequestException:
            _restore_original_stock(book_snapshots)
            order.status = "CANCELLED"
            order.save()
            return Response(
                {"error": "Payment service unavailable"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # Call ship-service to reserve shipment
        try:
            ship_resp = requests.post(
                f"{SHIP_SERVICE_URL}/shipments/reserve/",
                json={"order_id": order.id, "address": shipping_address},
                headers=_service_headers(),
                timeout=5,
            )
            ship_resp.raise_for_status()
        except requests.RequestException:
            _restore_original_stock(book_snapshots)
            order.status = "CANCELLED"
            order.save()
            # Compensate: cancel payment
            try:
                pay_data = pay_resp.json()
                requests.post(
                    f"{PAY_SERVICE_URL}/payments/{pay_data['id']}/cancel/",
                    headers=_service_headers(),
                    timeout=5,
                )
            except requests.RequestException:
                pass
            return Response(
                {"error": "Shipping service unavailable"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        # Toy checkout flow: payment always succeeds immediately and shipment starts right away.
        order.status = "CONFIRMED"
        order.save()

        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class OrderDetail(APIView):
    """Retrieve a single order."""

    def get(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

        if account is None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if (
            not _is_internal_request(request)
            and account.get("role") == "CUSTOMER"
            and _account_profile_id(account) != int(order.customer_id)
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        if (
            not _is_internal_request(request)
            and account.get("role") != "CUSTOMER"
            and not _has_permission(account, "manage_orders")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = OrderSerializer(order)
        return Response(serializer.data)


class OrderStatusUpdate(APIView):
    """Update order status."""

    def put(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        if not _is_internal_request(request) and not _has_permission(account, "manage_orders"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get("status")
        if new_status not in ("PENDING", "CONFIRMED", "CANCELLED"):
            return Response({"error": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)

        if order.status == "CANCELLED" and new_status != "CANCELLED":
            return Response(
                {"error": "Cancelled orders cannot move to another state"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if new_status == "CANCELLED" and order.status != "CANCELLED":
            book_quantities: dict[int, int] = {}
            book_snapshots: dict[int, dict] = {}
            for item in order.items.all():
                book_id = int(item.book_id)
                book_quantities[book_id] = book_quantities.get(book_id, 0) + int(item.quantity)
                try:
                    book_resp = requests.get(
                        f"{BOOK_SERVICE_URL}/books/{book_id}/",
                        headers=_service_headers(),
                        timeout=5,
                    )
                    book_resp.raise_for_status()
                    book_snapshots[book_id] = book_resp.json()
                except requests.RequestException:
                    continue
            _increase_stock(book_snapshots, book_quantities)

        order.status = new_status
        order.save()
        serializer = OrderSerializer(order)
        return Response(serializer.data)
