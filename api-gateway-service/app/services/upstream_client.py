from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import requests

REQUEST_TIMEOUT_SECONDS = float(os.environ.get("GATEWAY_REQUEST_TIMEOUT_SECONDS", "10"))
HOP_BY_HOP_HEADERS = {
    "connection",
    "content-length",
    "host",
    "transfer-encoding",
}


@dataclass(frozen=True)
class UpstreamResult:
    """Proxy result from one downstream request."""

    status_code: int
    payload: Any
    headers: dict[str, str]
    content_type: str


def build_forward_headers(
    incoming_headers: dict[str, str],
    *,
    correlation_id: str,
    authorization_header: str | None,
    actor_headers: dict[str, str],
) -> dict[str, str]:
    """Build a safe header set for downstream forwarding."""
    forwarded_headers = {
        "Accept": incoming_headers.get("Accept", "application/json"),
        "X-Correlation-Id": correlation_id,
    }
    if authorization_header:
        forwarded_headers["Authorization"] = authorization_header
    content_type = incoming_headers.get("Content-Type")
    if content_type:
        forwarded_headers["Content-Type"] = content_type
    forwarded_headers.update(actor_headers)
    return forwarded_headers


def send_request(
    *,
    method: str,
    url: str,
    params: dict[str, str],
    body: bytes,
    headers: dict[str, str],
) -> UpstreamResult:
    """Send one request to a downstream service."""
    response = requests.request(
        method=method,
        url=url,
        params=params,
        data=body or None,
        headers=headers,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    content_type = response.headers.get("Content-Type", "application/json")
    parsed_payload: Any
    if response.status_code == 204:
        parsed_payload = None
    elif "application/json" in content_type:
        try:
            parsed_payload = response.json()
        except ValueError:
            parsed_payload = {"error": "Upstream returned invalid JSON"}
    else:
        parsed_payload = response.text

    filtered_headers = {
        key: value
        for key, value in response.headers.items()
        if key.lower() not in HOP_BY_HOP_HEADERS
    }
    return UpstreamResult(
        status_code=response.status_code,
        payload=parsed_payload,
        headers=filtered_headers,
        content_type=content_type,
    )
