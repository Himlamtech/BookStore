from __future__ import annotations

import os
from typing import Any

import requests
from django.contrib.auth.hashers import check_password, make_password
from django.core import signing
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Account
from app.serializers import AccountSerializer

CUSTOMER_SERVICE_URL = os.environ.get(
    "CUSTOMER_SERVICE_URL", "http://customer-service:8000"
)
STAFF_SERVICE_URL = os.environ.get("STAFF_SERVICE_URL", "http://staff-service:8000")
MANAGER_SERVICE_URL = os.environ.get(
    "MANAGER_SERVICE_URL", "http://manager-service:8000"
)
TOKEN_MAX_AGE_SECONDS = int(os.environ.get("AUTH_TOKEN_MAX_AGE_SECONDS", "86400"))
INTERNAL_SERVICE_TOKEN = os.environ.get(
    "INTERNAL_SERVICE_TOKEN",
    "bookstore-internal-token",
).strip()
BOOTSTRAP_MANAGER_NAME = os.environ.get(
    "BOOTSTRAP_MANAGER_NAME", "System Manager"
).strip()
BOOTSTRAP_MANAGER_EMAIL = os.environ.get("BOOTSTRAP_MANAGER_EMAIL", "").strip()
BOOTSTRAP_MANAGER_PASSWORD = os.environ.get("BOOTSTRAP_MANAGER_PASSWORD", "").strip()


def _is_internal_request(request) -> bool:
    """Return whether the request belongs to the trusted system actor."""
    token = request.headers.get("X-Internal-Token", "").strip()
    return bool(INTERNAL_SERVICE_TOKEN) and token == INTERNAL_SERVICE_TOKEN


def _request_json(
    method: str,
    url: str,
    *,
    json_data: dict[str, Any] | None = None,
) -> tuple[dict[str, Any] | list[dict[str, Any]] | None, str | None]:
    """Send an upstream JSON request and return payload with an error string."""
    headers = {"Content-Type": "application/json"}
    if INTERNAL_SERVICE_TOKEN:
        headers["X-Internal-Token"] = INTERNAL_SERVICE_TOKEN
    try:
        response = requests.request(
            method,
            url,
            json=json_data,
            headers=headers,
            timeout=5,
        )
        response.raise_for_status()
        if response.status_code == 204:
            return {}, None
        return response.json(), None
    except requests.HTTPError as exc:
        response = exc.response
        if response is None:
            return None, str(exc)

        try:
            payload = response.json()
        except ValueError:
            payload = response.text

        if isinstance(payload, dict):
            if "error" in payload:
                return None, str(payload["error"])
            return None, "; ".join(f"{key}: {value}" for key, value in payload.items())
        if isinstance(payload, list):
            return None, "; ".join(str(item) for item in payload)
        return None, str(payload)
    except requests.RequestException as exc:
        return None, str(exc)


def _profile_urls(role: str) -> tuple[str, str]:
    """Return create and list URLs for a role-backed profile service."""
    if role == Account.ROLE_CUSTOMER:
        return (
            f"{CUSTOMER_SERVICE_URL}/customers/",
            f"{CUSTOMER_SERVICE_URL}/customers/",
        )
    if role == Account.ROLE_STAFF:
        return f"{STAFF_SERVICE_URL}/staff/", f"{STAFF_SERVICE_URL}/staff/"
    if role == Account.ROLE_MANAGER:
        return f"{MANAGER_SERVICE_URL}/managers/", f"{MANAGER_SERVICE_URL}/managers/"
    raise ValueError(f"Unsupported role: {role}")


def _profile_payload(role: str, data: dict[str, Any]) -> dict[str, Any]:
    """Build the profile-service payload for a role."""
    payload = {
        "name": str(data.get("name", "")).strip(),
        "email": str(data.get("email", "")).strip(),
    }
    if role == Account.ROLE_STAFF:
        payload["role"] = str(data.get("staff_role", "EDITOR")).strip() or "EDITOR"
    return payload


def _actor_type(role: str) -> str:
    """Resolve the top-level actor type for a role."""
    if role == Account.ROLE_CUSTOMER:
        return Account.ACTOR_TYPE_USER
    if role in {Account.ROLE_STAFF, Account.ROLE_MANAGER}:
        return Account.ACTOR_TYPE_ADMIN
    return Account.ACTOR_TYPE_SYSTEM


def _issue_token(account: Account) -> str:
    """Create a signed token for an account."""
    return signing.dumps({"account_id": account.id}, salt="auth-token", compress=True)


def _extract_bearer_token(header_value: str | None) -> str | None:
    """Return the bearer token from an Authorization header."""
    if not header_value:
        return None
    prefix = "Bearer "
    if not header_value.startswith(prefix):
        return None
    token = header_value[len(prefix) :].strip()
    return token or None


def _account_from_token(token: str | None) -> Account | None:
    """Resolve an account from a signed token."""
    if token is None:
        return None

    try:
        payload = signing.loads(token, salt="auth-token", max_age=TOKEN_MAX_AGE_SECONDS)
    except (signing.BadSignature, signing.SignatureExpired):
        return None

    account_id = payload.get("account_id")
    if not isinstance(account_id, int):
        return None

    return Account.objects.filter(id=account_id).first()


def _find_existing_profile_id(role: str, email: str) -> int | None:
    """Resolve an existing profile id by email when the profile already exists."""
    _, list_url = _profile_urls(role)
    data, error = _request_json("GET", list_url)
    if error is not None or not isinstance(data, list):
        return None

    for item in data:
        if str(item.get("email", "")).strip().lower() == email.lower():
            try:
                return int(item.get("id", 0))
            except (TypeError, ValueError):
                return None
    return None


def _provision_profile(
    role: str, data: dict[str, Any]
) -> tuple[int | None, str | None]:
    """Create or resolve the profile backing an account."""
    create_url, _ = _profile_urls(role)
    payload = _profile_payload(role, data)
    created_profile, error = _request_json("POST", create_url, json_data=payload)
    if error is None and isinstance(created_profile, dict):
        try:
            return int(created_profile.get("id", 0)), None
        except (TypeError, ValueError):
            return None, "Profile service returned an invalid id"

    existing_id = _find_existing_profile_id(role, payload["email"])
    if existing_id is not None:
        return existing_id, None
    return None, error or "Unable to create profile"


def _ensure_bootstrap_manager() -> None:
    """Create a bootstrap manager account for the local demo environment."""
    if not BOOTSTRAP_MANAGER_EMAIL or not BOOTSTRAP_MANAGER_PASSWORD:
        return

    profile_id, _ = _provision_profile(
        Account.ROLE_MANAGER,
        {
            "name": BOOTSTRAP_MANAGER_NAME,
            "email": BOOTSTRAP_MANAGER_EMAIL,
        },
    )

    account, created = Account.objects.get_or_create(
        email=BOOTSTRAP_MANAGER_EMAIL,
        defaults={
            "name": BOOTSTRAP_MANAGER_NAME,
            "password_hash": make_password(BOOTSTRAP_MANAGER_PASSWORD),
            "actor_type": Account.ACTOR_TYPE_ADMIN,
            "role": Account.ROLE_MANAGER,
            "profile_id": profile_id,
        },
    )

    if created:
        return

    updated = False
    if account.name != BOOTSTRAP_MANAGER_NAME:
        account.name = BOOTSTRAP_MANAGER_NAME
        updated = True
    if account.actor_type != Account.ACTOR_TYPE_ADMIN:
        account.actor_type = Account.ACTOR_TYPE_ADMIN
        updated = True
    if account.role != Account.ROLE_MANAGER:
        account.role = Account.ROLE_MANAGER
        updated = True
    if profile_id is not None and account.profile_id != profile_id:
        account.profile_id = profile_id
        updated = True

    desired_password_hash = make_password(BOOTSTRAP_MANAGER_PASSWORD)
    if not check_password(BOOTSTRAP_MANAGER_PASSWORD, account.password_hash):
        account.password_hash = desired_password_hash
        updated = True

    if updated:
        account.save()


class RegisterView(APIView):
    """Register a new account and provision its profile."""

    def post(self, request) -> Response:
        _ensure_bootstrap_manager()

        name = str(request.data.get("name", "")).strip()
        email = str(request.data.get("email", "")).strip().lower()
        password = str(request.data.get("password", ""))
        role = str(request.data.get("role", Account.ROLE_CUSTOMER)).strip().upper()

        if not name or not email or not password:
            return Response(
                {"error": "name, email, and password are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if role not in {
            Account.ROLE_CUSTOMER,
            Account.ROLE_STAFF,
            Account.ROLE_MANAGER,
        }:
            return Response(
                {"error": "Unsupported role"}, status=status.HTTP_400_BAD_REQUEST
            )
        if Account.objects.filter(email=email).exists():
            return Response(
                {"error": "Account already exists"}, status=status.HTTP_400_BAD_REQUEST
            )
        if not _is_internal_request(request) and role != Account.ROLE_CUSTOMER:
            return Response(
                {"error": "Public registration only supports customer accounts"},
                status=status.HTTP_403_FORBIDDEN,
            )

        profile_id, profile_error = _provision_profile(
            role,
            {
                "name": name,
                "email": email,
                "staff_role": request.data.get("staff_role", "EDITOR"),
            },
        )
        if profile_error is not None:
            return Response(
                {"error": profile_error}, status=status.HTTP_502_BAD_GATEWAY
            )

        account = Account.objects.create(
            name=name,
            email=email,
            password_hash=make_password(password),
            actor_type=_actor_type(role),
            role=role,
            profile_id=profile_id,
        )
        serializer = AccountSerializer(account)
        return Response(
            {
                "token": _issue_token(account),
                "account": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """Authenticate an account and issue a signed access token."""

    def post(self, request) -> Response:
        _ensure_bootstrap_manager()

        email = str(request.data.get("email", "")).strip().lower()
        password = str(request.data.get("password", ""))
        if not email or not password:
            return Response(
                {"error": "email and password are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        account = Account.objects.filter(email=email).first()
        if account is None or not check_password(password, account.password_hash):
            return Response(
                {"error": "Invalid credentials"}, status=status.HTTP_400_BAD_REQUEST
            )

        serializer = AccountSerializer(account)
        return Response(
            {
                "token": _issue_token(account),
                "account": serializer.data,
            }
        )


class CurrentAccountView(APIView):
    """Validate the current token and return account claims."""

    def get(self, request) -> Response:
        _ensure_bootstrap_manager()

        token = _extract_bearer_token(request.headers.get("Authorization"))
        account = _account_from_token(token)
        if account is None:
            return Response(
                {"error": "Invalid or expired token"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = AccountSerializer(account)
        return Response(serializer.data)
