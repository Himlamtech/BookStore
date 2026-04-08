from __future__ import annotations

from http import HTTPStatus
from typing import Any

from rest_framework import status
from rest_framework.response import Response


def error_response(
    *,
    message: str,
    correlation_id: str,
    status_code: int,
    code: str,
    service: str | None = None,
    details: Any | None = None,
) -> Response:
    """Build a standardized gateway error response."""
    payload: dict[str, Any] = {
        "error": {
            "code": code,
            "message": message,
            "correlation_id": correlation_id,
        }
    }
    if service is not None:
        payload["error"]["service"] = service
    if details is not None:
        payload["error"]["details"] = details
    return Response(payload, status=status_code)


def status_text(status_code: int) -> str:
    """Return the default human-readable status text."""
    try:
        return HTTPStatus(status_code).phrase
    except ValueError:
        return "Request failed"


BAD_GATEWAY = status.HTTP_502_BAD_GATEWAY
GATEWAY_TIMEOUT = status.HTTP_504_GATEWAY_TIMEOUT
