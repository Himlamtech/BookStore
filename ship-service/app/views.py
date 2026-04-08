from __future__ import annotations

import os
from typing import Any

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Shipment
from app.serializers import ShipmentSerializer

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
    if _has_permission(account, "manage_shipments"):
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


class ShipmentList(APIView):
    """List shipments with optional filters."""

    def get(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_shipments"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        shipments = Shipment.objects.all().order_by("-created_at")
        status_filter = request.GET.get("status", "").strip().upper()
        order_id = request.GET.get("order_id", "").strip()

        if status_filter:
            shipments = shipments.filter(status=status_filter)
        if order_id:
            shipments = shipments.filter(order_id=order_id)

        serializer = ShipmentSerializer(shipments, many=True)
        return Response(serializer.data)


class ShipmentReserve(APIView):
    """Reserve a shipment for an order."""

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
        address = request.data.get("address", "")

        if not order_id:
            return Response(
                {"error": "order_id is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        shipment = Shipment.objects.create(order_id=order_id, address=address, status="PROCESSING")
        serializer = ShipmentSerializer(shipment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ShipmentStatusUpdate(APIView):
    """Advance or set shipment workflow status."""

    def post(self, request, pk: int) -> Response:
        return self.put(request, pk)

    def put(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_shipments"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({"error": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get("status", "").strip().upper()
        transitions = {
            "PENDING": {"PROCESSING"},
            "PROCESSING": {"SHIPPED"},
            "SHIPPED": {"DELIVERED"},
            "DELIVERED": set(),
            "CANCELLED": set(),
            "FAILED": set(),
        }
        if new_status not in transitions:
            return Response({"error": "Invalid shipment status"}, status=status.HTTP_400_BAD_REQUEST)
        if new_status != shipment.status and new_status not in transitions.get(shipment.status, set()):
            return Response(
                {"error": f"Cannot move shipment from {shipment.status} to {new_status}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        shipment.status = new_status
        shipment.save()
        serializer = ShipmentSerializer(shipment)
        return Response(serializer.data)


class ShipmentCancel(APIView):
    """Cancel a shipment (saga compensation)."""

    def post(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or (
            not _is_internal_request(request) and not _has_permission(account, "manage_shipments")
        ):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({"error": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)
        shipment.status = "CANCELLED"
        shipment.save()
        serializer = ShipmentSerializer(shipment)
        return Response(serializer.data)


class ShipmentByOrder(APIView):
    """Get shipment status for an order."""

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
        shipments = Shipment.objects.filter(order_id=order_id)
        serializer = ShipmentSerializer(shipments, many=True)
        return Response(serializer.data)
