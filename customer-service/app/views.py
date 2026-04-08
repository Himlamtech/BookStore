from __future__ import annotations

import os
from typing import Any

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Customer
from app.serializers import CustomerSerializer

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000")
CART_SERVICE_URL = os.environ.get("CART_SERVICE_URL", "http://cart-service:8000")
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


def _require_customer_or_admin(
    request,
    customer_id: int,
) -> tuple[dict[str, Any] | None, Response | None]:
    """Allow either the owner customer or an admin with customer-view permission."""
    account, error = _current_account(request)
    if error is not None:
        return None, error
    if account is None:
        return None, Response(
            {"error": "Authentication required"},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    if _has_permission(account, "view_customers"):
        return account, None

    if account.get("role") == "CUSTOMER" and _account_profile_id(account) == customer_id:
        return account, None

    return None, Response(
        {"error": "Forbidden"},
        status=status.HTTP_403_FORBIDDEN,
    )


class CustomerListCreate(APIView):
    """List all customers or create a new customer."""

    def get(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "view_customers"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        customers = Customer.objects.all()
        serializer = CustomerSerializer(customers, many=True)
        return Response(serializer.data)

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

        serializer = CustomerSerializer(data=request.data)
        if serializer.is_valid():
            customer = serializer.save()
            try:
                resp = requests.post(
                    f"{CART_SERVICE_URL}/carts/",
                    json={"customer_id": customer.id},
                    headers=_service_headers(),
                    timeout=5,
                )
                if resp.status_code == status.HTTP_400_BAD_REQUEST:
                    try:
                        error_payload = resp.json()
                    except ValueError:
                        error_payload = {}
                    if isinstance(error_payload, dict) and "customer_id" in str(
                        error_payload.get("customer_id", "")
                    ):
                        return Response(serializer.data, status=status.HTTP_201_CREATED)
                resp.raise_for_status()
            except requests.RequestException:
                customer.delete()
                return Response(
                    {"error": "Unable to create cart for customer"},
                    status=status.HTTP_502_BAD_GATEWAY,
                )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CustomerDetail(APIView):
    """Retrieve, update, or delete a customer."""

    def get(self, request, pk: int) -> Response:
        _, error = _require_customer_or_admin(request, pk)
        if error is not None:
            return error
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = CustomerSerializer(customer)
        return Response(serializer.data)

    def put(self, request, pk: int) -> Response:
        _, error = _require_customer_or_admin(request, pk)
        if error is not None:
            return error
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = CustomerSerializer(customer, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk: int) -> Response:
        _, error = _require_customer_or_admin(request, pk)
        if error is not None:
            return error
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found"}, status=status.HTTP_404_NOT_FOUND)
        customer.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
