from __future__ import annotations

import os
from uuid import uuid4
from typing import Any

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Payment
from app.serializers import PaymentSerializer

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000")
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")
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


def _account_profile_id(account: dict[str, Any]) -> int | None:
    """Return the linked customer profile id from the auth payload."""
    profile_id = account.get("profile_id")
    if isinstance(profile_id, int):
        return profile_id
    return None


def _fetch_order(order_id: int) -> tuple[dict[str, Any] | None, Response | None]:
    """Fetch an order snapshot from order-service."""
    try:
        response = requests.get(
            f"{ORDER_SERVICE_URL}/orders/{order_id}/",
            headers=_service_headers(),
            timeout=5,
        )
        if response.status_code == status.HTTP_404_NOT_FOUND:
            return None, Response(
                {"error": "Order not found"},
                status=status.HTTP_404_NOT_FOUND,
            )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException:
        return None, Response(
            {"error": "Order service unavailable"},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    except ValueError:
        return None, Response(
            {"error": "Order service returned invalid payload"},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    if not isinstance(payload, dict):
        return None, Response(
            {"error": "Order service returned invalid payload"},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    return payload, None


def _require_order_owner_or_admin(
    request,
    account: dict[str, Any],
    order_id: int,
) -> Response | None:
    """Allow admins or the customer who owns the order."""
    if _is_internal_request(request):
        return None
    if _has_permission(account, "manage_orders") or _has_permission(
        account, "confirm_payments"
    ):
        return None
    if account.get("role") != "CUSTOMER":
        return Response(
            {"error": "Forbidden"},
            status=status.HTTP_403_FORBIDDEN,
        )

    profile_id = _account_profile_id(account)
    if profile_id is None:
        return Response(
            {"error": "Forbidden"},
            status=status.HTTP_403_FORBIDDEN,
        )

    order, error = _fetch_order(order_id)
    if error is not None:
        return error
    if order is None or int(order.get("customer_id", 0)) != profile_id:
        return Response(
            {"error": "Forbidden"},
            status=status.HTTP_403_FORBIDDEN,
        )
    return None


class PaymentList(APIView):
    """List payments with optional filters."""

    def get(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or (
            not _has_permission(account, "manage_orders")
            and not _has_permission(account, "confirm_payments")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        payments = Payment.objects.all().order_by("-created_at")
        status_filter = request.GET.get("status", "").strip().upper()
        order_id = request.GET.get("order_id", "").strip()

        if status_filter:
            payments = payments.filter(status=status_filter)
        if order_id:
            payments = payments.filter(order_id=order_id)

        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)


class PaymentReserve(APIView):
    """Reserve a payment for an order."""

    def post(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _is_internal_request(request):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        order_id = request.data.get("order_id")
        amount = request.data.get("amount")
        method = request.data.get("method", "CARD")

        if not order_id or not amount:
            return Response(
                {"error": "order_id and amount are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment = Payment.objects.create(
            order_id=order_id,
            amount=amount,
            method=method,
            status="COMPLETED",
            invoice_number=f"INV-{order_id}-{uuid4().hex[:12].upper()}",
            invoice_status="ISSUED",
        )
        serializer = PaymentSerializer(payment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PaymentConfirm(APIView):
    """Confirm a reserved payment."""

    def post(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or (
            not _has_permission(account, "confirm_payments")
            and not _has_permission(account, "manage_orders")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            payment = Payment.objects.get(pk=pk)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)
        if payment.status not in ("RESERVED", "PENDING"):
            return Response(
                {"error": "Only pending or reserved payments can be confirmed"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        payment.status = "CONFIRMED"
        payment.save()
        serializer = PaymentSerializer(payment)
        return Response(serializer.data)


class PaymentComplete(APIView):
    """Mark a confirmed payment as completed."""

    def post(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or (
            not _has_permission(account, "confirm_payments")
            and not _has_permission(account, "manage_orders")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            payment = Payment.objects.get(pk=pk)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)
        if payment.status != "CONFIRMED":
            return Response(
                {"error": "Only confirmed payments can be completed"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        payment.status = "COMPLETED"
        payment.save()
        serializer = PaymentSerializer(payment)
        return Response(serializer.data)


class PaymentCancel(APIView):
    """Cancel a payment (saga compensation)."""

    def post(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or (
            not _is_internal_request(request)
            and not _has_permission(account, "confirm_payments")
            and not _has_permission(account, "manage_orders")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            payment = Payment.objects.get(pk=pk)
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)
        payment.status = "CANCELLED"
        payment.save()
        serializer = PaymentSerializer(payment)
        return Response(serializer.data)


class PaymentByOrder(APIView):
    """Get payment for an order."""

    def get(self, request, order_id: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None:
            return Response(
                {"error": "Authentication required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        access_error = _require_order_owner_or_admin(request, account, order_id)
        if access_error is not None:
            return access_error
        payments = Payment.objects.filter(order_id=order_id)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)
