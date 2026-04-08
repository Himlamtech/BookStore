from __future__ import annotations

import os
import uuid
from typing import Any

import requests
from django.http import HttpRequest
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.services.auth_client import resolve_account
from app.services.error_mapper import BAD_GATEWAY, GATEWAY_TIMEOUT, error_response, status_text
from app.services.routing import ROUTE_CONFIGS, resolve_route
from app.services.upstream_client import build_forward_headers, send_request

INTERNAL_SERVICE_TOKEN = os.environ.get("INTERNAL_SERVICE_TOKEN", "bookstore-internal-token").strip()


def _correlation_id(request: HttpRequest) -> str:
    """Return the request correlation id."""
    incoming = request.headers.get("X-Correlation-Id", "").strip()
    return incoming or str(uuid.uuid4())


def _actor_headers(account: dict[str, Any] | None) -> dict[str, str]:
    """Build actor context headers for downstream services."""
    if not account:
        return {}

    headers: dict[str, str] = {}
    account_id = account.get("id")
    profile_id = account.get("profile_id")
    actor_type = account.get("actor_type")
    role = account.get("role")
    permissions = account.get("permissions", [])

    if account_id is not None:
        headers["X-Actor-Id"] = str(account_id)
    if profile_id is not None:
        headers["X-Actor-Profile-Id"] = str(profile_id)
    if actor_type:
        headers["X-Actor-Type"] = str(actor_type)
    if role:
        headers["X-Actor-Role"] = str(role)
    if permissions:
        headers["X-Actor-Permissions"] = ",".join(str(permission) for permission in permissions)
    return headers


def _has_admin_access(account: dict[str, Any]) -> bool:
    """Return whether the account should be allowed through admin-only routes."""
    role = str(account.get("role", "")).upper()
    permissions = {
        str(permission)
        for permission in account.get("permissions", [])
    }
    return role in {"MANAGER", "STAFF"} or "*" in permissions


class GatewayHealthView(APIView):
    """Return local health for the gateway service."""

    authentication_classes: list[type] = []
    permission_classes: list[type] = []

    def get(self, request) -> Response:
        correlation_id = _correlation_id(request)
        response = Response({"ok": True, "service": "api-gateway-service"})
        response["X-Correlation-Id"] = correlation_id
        return response


class UpstreamHealthView(APIView):
    """Check whether configured upstream services are reachable."""

    authentication_classes: list[type] = []
    permission_classes: list[type] = []

    def get(self, request) -> Response:
        correlation_id = _correlation_id(request)
        seen_services: set[str] = set()
        upstreams: list[dict[str, str | bool | int]] = []

        for route in ROUTE_CONFIGS:
            if route.service_name in seen_services:
                continue
            seen_services.add(route.service_name)
            url = f"{route.upstream_base_url.rstrip('/')}/{route.health_probe_path}"
            try:
                response = requests.get(url, timeout=2)
                upstreams.append(
                    {
                        "service": route.service_name,
                        "ok": response.status_code in route.healthy_status_codes,
                        "probe_path": route.health_probe_path,
                        "status_code": response.status_code,
                    }
                )
            except requests.RequestException:
                upstreams.append(
                    {
                        "service": route.service_name,
                        "ok": False,
                        "probe_path": route.health_probe_path,
                        "status_code": BAD_GATEWAY,
                    }
                )

        overall_ok = all(bool(item["ok"]) for item in upstreams)
        response = Response({"ok": overall_ok, "upstreams": upstreams})
        response["X-Correlation-Id"] = correlation_id
        return response


class ProxyView(APIView):
    """Proxy incoming API requests to downstream services."""

    authentication_classes: list[type] = []
    permission_classes: list[type] = []

    def _proxy(self, request, proxy_path: str) -> Response:
        correlation_id = _correlation_id(request)
        route, upstream_path = resolve_route(proxy_path, request.method)
        if route is None:
            return error_response(
                message="Route not found",
                correlation_id=correlation_id,
                status_code=status.HTTP_404_NOT_FOUND,
                code="ROUTE_NOT_FOUND",
            )

        authorization_header = request.headers.get("Authorization")
        account: dict[str, Any] | None = None
        if not route.public:
            auth_result = resolve_account(authorization_header)
            if auth_result.account is None:
                return error_response(
                    message=auth_result.error_message or "Authentication required",
                    correlation_id=correlation_id,
                    status_code=auth_result.status_code or status.HTTP_401_UNAUTHORIZED,
                    code="AUTH_FAILED",
                    service="auth-service",
                )
            account = auth_result.account
            if route.requires_admin and not _has_admin_access(account):
                return error_response(
                    message="Forbidden",
                    correlation_id=correlation_id,
                    status_code=status.HTTP_403_FORBIDDEN,
                    code="FORBIDDEN",
                )

        target_url = f"{route.upstream_base_url.rstrip('/')}/{upstream_path}"
        actor_headers = _actor_headers(account)
        headers = build_forward_headers(
            dict(request.headers),
            correlation_id=correlation_id,
            authorization_header=authorization_header,
            actor_headers=actor_headers,
        )

        try:
            upstream_result = send_request(
                method=request.method,
                url=target_url,
                params=request.GET.dict(),
                body=request.body,
                headers=headers,
            )
        except requests.Timeout:
            return error_response(
                message="Upstream request timed out",
                correlation_id=correlation_id,
                status_code=GATEWAY_TIMEOUT,
                code="UPSTREAM_TIMEOUT",
                service=route.service_name,
            )
        except requests.RequestException:
            return error_response(
                message="Upstream service unavailable",
                correlation_id=correlation_id,
                status_code=BAD_GATEWAY,
                code="UPSTREAM_UNAVAILABLE",
                service=route.service_name,
            )

        if upstream_result.status_code >= 400:
            details = upstream_result.payload if isinstance(upstream_result.payload, dict) else None
            message = status_text(upstream_result.status_code)
            if isinstance(upstream_result.payload, dict):
                error_payload = upstream_result.payload.get("error")
                if isinstance(error_payload, str):
                    message = error_payload
            elif isinstance(upstream_result.payload, str) and upstream_result.payload.strip():
                message = upstream_result.payload

            return error_response(
                message=message,
                correlation_id=correlation_id,
                status_code=upstream_result.status_code,
                code="UPSTREAM_ERROR",
                service=route.service_name,
                details=details,
            )

        response = Response(upstream_result.payload, status=upstream_result.status_code)
        response["X-Correlation-Id"] = correlation_id
        return response

    def get(self, request, proxy_path: str) -> Response:
        return self._proxy(request, proxy_path)

    def post(self, request, proxy_path: str) -> Response:
        return self._proxy(request, proxy_path)

    def put(self, request, proxy_path: str) -> Response:
        return self._proxy(request, proxy_path)

    def delete(self, request, proxy_path: str) -> Response:
        return self._proxy(request, proxy_path)
