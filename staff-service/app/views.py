from __future__ import annotations

import os
from typing import Any

import requests
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Staff
from app.serializers import StaffSerializer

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


class StaffListCreate(APIView):
    """List all staff or create a new staff member."""

    def get(self, request) -> Response:
        account, error = _current_account(request)
        if error is not None:
            return error
        if account is None or not _has_permission(account, "manage_staff"):
            return Response(
                {"error": "Forbidden"},
                status=status.HTTP_403_FORBIDDEN,
            )
        staff = Staff.objects.all()
        serializer = StaffSerializer(staff, many=True)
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
        serializer = StaffSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class StaffDetail(APIView):
    """Retrieve, update, or delete a staff member."""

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
            member = Staff.objects.get(pk=pk)
        except Staff.DoesNotExist:
            return Response({"error": "Staff not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = StaffSerializer(member)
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
            member = Staff.objects.get(pk=pk)
        except Staff.DoesNotExist:
            return Response({"error": "Staff not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = StaffSerializer(member, data=request.data)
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
            member = Staff.objects.get(pk=pk)
        except Staff.DoesNotExist:
            return Response({"error": "Staff not found"}, status=status.HTTP_404_NOT_FOUND)
        member.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
