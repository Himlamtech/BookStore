from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import requests

AUTH_SERVICE_URL = os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000")
AUTH_TIMEOUT_SECONDS = float(os.environ.get("GATEWAY_AUTH_TIMEOUT_SECONDS", "3"))


@dataclass(frozen=True)
class AuthResult:
    """Authentication lookup result."""

    account: dict[str, Any] | None
    status_code: int | None = None
    error_message: str | None = None


def resolve_account(authorization_header: str | None) -> AuthResult:
    """Resolve the current account from auth-service."""
    if not authorization_header:
        return AuthResult(account=None, status_code=401, error_message="Authentication required")

    try:
        response = requests.get(
            f"{AUTH_SERVICE_URL}/auth/me/",
            headers={"Authorization": authorization_header},
            timeout=AUTH_TIMEOUT_SECONDS,
        )
    except requests.Timeout:
        return AuthResult(account=None, status_code=502, error_message="Auth service unavailable")
    except requests.RequestException:
        return AuthResult(account=None, status_code=502, error_message="Auth service unavailable")

    if response.status_code == 401:
        return AuthResult(account=None, status_code=401, error_message="Invalid or expired token")

    try:
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException:
        return AuthResult(account=None, status_code=502, error_message="Auth service unavailable")
    except ValueError:
        return AuthResult(
            account=None,
            status_code=502,
            error_message="Auth service returned invalid payload",
        )

    if not isinstance(payload, dict):
        return AuthResult(
            account=None,
            status_code=502,
            error_message="Auth service returned invalid payload",
        )

    return AuthResult(account=payload)
