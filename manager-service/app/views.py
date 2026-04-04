from __future__ import annotations

import os
from decimal import Decimal
from typing import Any

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Manager
from app.serializers import ManagerSerializer

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000")
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")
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


def _fetch_json(url: str) -> tuple[list[dict[str, Any]], Response | None]:
    """Fetch downstream reporting data with the internal token."""
    try:
        response = requests.get(
            url,
            headers=_service_headers(),
            timeout=5,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException:
        return [], Response(
            {"error": "Reporting dependency unavailable"},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    except ValueError:
        return [], Response(
            {"error": "Reporting dependency returned invalid payload"},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    if not isinstance(payload, list):
        return [], Response(
            {"error": "Reporting dependency returned invalid payload"},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    return payload, None


class ManagerListCreate(APIView):
    """List all managers or create a new one."""

    def get(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_staff"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        managers = Manager.objects.all()
        serializer = ManagerSerializer(managers, many=True)
        return Response(serializer.data)

    def post(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_staff"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = ManagerSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ManagerDetail(APIView):
    """Retrieve, update, or delete a manager."""

    def get(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_staff"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            manager = Manager.objects.get(pk=pk)
        except Manager.DoesNotExist:
            return Response({"error": "Manager not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = ManagerSerializer(manager)
        return Response(serializer.data)

    def put(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_staff"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            manager = Manager.objects.get(pk=pk)
        except Manager.DoesNotExist:
            return Response({"error": "Manager not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = ManagerSerializer(manager, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_staff"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            manager = Manager.objects.get(pk=pk)
        except Manager.DoesNotExist:
            return Response({"error": "Manager not found"}, status=status.HTTP_404_NOT_FOUND)
        manager.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ReportOverview(APIView):
    """Return KPI aggregates owned by manager-service."""

    def get(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "view_reports"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )

        orders, error = _fetch_json(f"{ORDER_SERVICE_URL}/orders/")
        if error is not None:
            return error
        payments, error = _fetch_json(f"{PAY_SERVICE_URL}/payments/")
        if error is not None:
            return error
        shipments, error = _fetch_json(f"{SHIP_SERVICE_URL}/shipments/")
        if error is not None:
            return error

        revenue = Decimal("0")
        paid_orders = 0
        for payment in payments:
            if payment.get("status") in {"CONFIRMED", "COMPLETED"}:
                paid_orders += 1
                revenue += Decimal(str(payment.get("amount", "0")))

        shipment_statuses: dict[str, int] = {}
        for shipment in shipments:
            status_name = str(shipment.get("status", "UNKNOWN"))
            shipment_statuses[status_name] = shipment_statuses.get(status_name, 0) + 1

        order_statuses: dict[str, int] = {}
        for order in orders:
            status_name = str(order.get("status", "UNKNOWN"))
            order_statuses[status_name] = order_statuses.get(status_name, 0) + 1

        return Response(
            {
                "total_orders": len(orders),
                "paid_orders": paid_orders,
                "total_payments": len(payments),
                "total_shipments": len(shipments),
                "revenue": str(revenue),
                "order_statuses": order_statuses,
                "shipment_statuses": shipment_statuses,
            }
        )
