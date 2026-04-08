#!/usr/bin/env python3
"""Run backend smoke tests against the local BookStore service stack."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

GATEWAY_BASE_URL = os.environ.get("API_GATEWAY_URL", "http://localhost:8013")

SERVICES = {
    "auth": os.environ.get("AUTH_API_URL", f"{GATEWAY_BASE_URL}/auth"),
    "book": os.environ.get("BOOK_API_URL", f"{GATEWAY_BASE_URL}/books"),
    "customer": os.environ.get("CUSTOMER_API_URL", f"{GATEWAY_BASE_URL}/customers"),
    "cart": os.environ.get("CART_API_URL", f"{GATEWAY_BASE_URL}/carts"),
    "order": os.environ.get("ORDER_API_URL", f"{GATEWAY_BASE_URL}/orders"),
    "pay": os.environ.get("PAY_API_URL", f"{GATEWAY_BASE_URL}/payments"),
    "ship": os.environ.get("SHIP_API_URL", f"{GATEWAY_BASE_URL}/shipments"),
    "review": os.environ.get("REVIEW_API_URL", f"{GATEWAY_BASE_URL}/reviews"),
    "recommend": os.environ.get(
        "RECOMMENDER_API_URL",
        f"{GATEWAY_BASE_URL}/recommendations",
    ),
    "staff": os.environ.get("STAFF_API_URL", f"{GATEWAY_BASE_URL}/staff"),
    "manager": os.environ.get("MANAGER_API_URL", f"{GATEWAY_BASE_URL}/managers"),
    "catalog": os.environ.get("CATALOG_API_URL", f"{GATEWAY_BASE_URL}/catalog"),
}

BOOTSTRAP_MANAGER_EMAIL = os.environ.get("BOOTSTRAP_MANAGER_EMAIL", "manager@example.com")
BOOTSTRAP_MANAGER_PASSWORD = os.environ.get("BOOTSTRAP_MANAGER_PASSWORD", "manager123")


class SmokeTestError(RuntimeError):
    """Raised when the smoke test detects a broken flow."""


def request_json(
    url: str,
    *,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    token: str | None = None,
    internal: bool = False,
) -> Any:
    """Send a JSON request and parse the JSON response."""
    headers = {"Content-Type": "application/json"}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    if internal and INTERNAL_SERVICE_TOKEN:
        headers["X-Internal-Token"] = INTERNAL_SERVICE_TOKEN

    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read().decode("utf-8")
        if not body:
            return None
        return json.loads(body)


def wait_for_service(name: str, url: str, retries: int = 40) -> None:
    """Wait until a service endpoint responds successfully."""
    for _ in range(retries):
        try:
            request_json(url)
            print(f"[ready] {name}")
            return
        except urllib.error.HTTPError as exc:
            if exc.code < 500:
                print(f"[ready] {name}")
                return
        except OSError:
            pass
        time.sleep(2)

    raise SmokeTestError(f"Service {name} not ready at {url}")


def assert_list_size(name: str, url: str, minimum: int) -> list[dict[str, Any]]:
    """Assert that a list endpoint returns at least the expected number of rows."""
    payload = request_json(url)
    if not isinstance(payload, list):
        raise SmokeTestError(f"{name} did not return a list")
    if len(payload) < minimum:
        raise SmokeTestError(f"{name} expected at least {minimum} rows but got {len(payload)}")
    print(f"[ok] {name}={len(payload)}")
    return payload


def assert_list_size_with_token(
    name: str,
    url: str,
    minimum: int,
    token: str,
) -> list[dict[str, Any]]:
    """Assert that a protected list endpoint returns at least the expected number of rows."""
    payload = request_json(url, token=token)
    if not isinstance(payload, list):
        raise SmokeTestError(f"{name} did not return a list")
    if len(payload) < minimum:
        raise SmokeTestError(f"{name} expected at least {minimum} rows but got {len(payload)}")
    print(f"[ok] {name}={len(payload)}")
    return payload


def login_bootstrap_manager() -> str:
    """Authenticate the bootstrap manager and return its token."""
    payload = request_json(
        f"{SERVICES['auth']}/login/",
        method="POST",
        payload={
            "email": BOOTSTRAP_MANAGER_EMAIL,
            "password": BOOTSTRAP_MANAGER_PASSWORD,
        },
    )
    if not isinstance(payload, dict):
        raise SmokeTestError("auth login did not return an object")
    token = payload.get("token")
    if not isinstance(token, str) or not token:
        raise SmokeTestError("auth login did not return a token")
    print("[ok] auth login")
    return token


def register_customer_account() -> str:
    """Register a unique customer account and return its token."""
    timestamp = int(time.time())
    payload = request_json(
        f"{SERVICES['auth']}/register/",
        method="POST",
        payload={
            "name": f"Smoke Customer {timestamp}",
            "email": f"smoke.customer.{timestamp}@bookstore.dev",
            "password": "smoke-pass-123",
            "role": "CUSTOMER",
        },
    )
    if not isinstance(payload, dict):
        raise SmokeTestError("auth register did not return an object")
    token = payload.get("token")
    if not isinstance(token, str) or not token:
        raise SmokeTestError("auth register did not return a token")
    print("[ok] auth register")
    return token


def assert_current_account(token: str, expected_role: str) -> dict[str, Any]:
    """Assert that `/auth/me/` returns the expected role for the current token."""
    payload = request_json(f"{SERVICES['auth']}/me/", token=token)
    if not isinstance(payload, dict):
        raise SmokeTestError("auth me did not return an object")
    role = payload.get("role")
    if role != expected_role:
        raise SmokeTestError(f"auth me expected role {expected_role} but got {role}")
    print(f"[ok] auth me role={role}")
    return payload


def assert_http_error(
    name: str,
    url: str,
    expected_status: int,
    *,
    method: str = "GET",
    payload: dict[str, Any] | None = None,
    token: str | None = None,
) -> None:
    """Assert that an endpoint rejects the request with the expected HTTP status."""
    try:
        request_json(url, method=method, payload=payload, token=token)
    except urllib.error.HTTPError as exc:
        if exc.code != expected_status:
            raise SmokeTestError(
                f"{name} expected HTTP {expected_status} but got {exc.code}"
            ) from exc
        print(f"[ok] {name} blocked={expected_status}")
        return
    raise SmokeTestError(f"{name} unexpectedly succeeded")


def pick_in_stock_book(books: list[dict[str, Any]]) -> dict[str, Any]:
    """Return a book that has stock available for checkout."""
    for book in books:
        if int(book.get("stock", 0)) > 0:
            return book
    raise SmokeTestError("no in-stock book available for checkout smoke")


def create_order_as_customer(token: str, book: dict[str, Any]) -> dict[str, Any]:
    """Create an order as a customer without providing a spoofable customer id."""
    payload = request_json(
        f"{SERVICES['order']}/orders/",
        method="POST",
        payload={
            "items": [
                {
                    "book_id": int(book["id"]),
                    "quantity": 1,
                    "unit_price": str(book["price"]),
                }
            ],
            "payment_method": "CARD",
            "shipping_address": "123 Smoke Test Street, HCMC",
        },
        token=token,
    )
    if not isinstance(payload, dict):
        raise SmokeTestError("customer order create did not return an object")
    if payload.get("status") != "PENDING":
        raise SmokeTestError(f"customer order expected PENDING but got {payload.get('status')}")
    print(f"[ok] customer checkout order={payload.get('id')}")
    return payload


def confirm_order_delivery(order_id: int, token: str) -> None:
    """Advance payment and shipment state so the customer becomes review-eligible."""
    payments = request_json(f"{SERVICES['pay']}/payments/{order_id}/", token=token)
    if not isinstance(payments, list) or not payments:
        raise SmokeTestError(f"order {order_id} does not have a reserved payment")
    request_json(
        f"{SERVICES['pay']}/payments/{int(payments[0]['id'])}/confirm/",
        method="POST",
        token=token,
    )

    shipments = request_json(f"{SERVICES['ship']}/shipments/{order_id}/", token=token)
    if not isinstance(shipments, list) or not shipments:
        raise SmokeTestError(f"order {order_id} does not have a reserved shipment")
    shipment_id = int(shipments[0]["id"])
    for next_status in ("PROCESSING", "SHIPPED", "DELIVERED"):
        request_json(
            f"{SERVICES['ship']}/shipments/{shipment_id}/status/",
            method="POST",
            payload={"status": next_status},
            token=token,
        )
    print(f"[ok] order delivery advanced={order_id}")


def assert_customer_boundaries(
    customer_token: str,
    customer_profile_id: int,
    foreign_customer_id: int,
    foreign_order_id: int,
    book: dict[str, Any],
    manager_token: str,
) -> None:
    """Assert that protected flows derive identity from the token rather than payload ids."""
    assert_http_error("guest orders list", f"{SERVICES['order']}/orders/", 401)
    assert_http_error(
        "customer foreign profile",
        f"{SERVICES['customer']}/customers/{foreign_customer_id}/",
        403,
        token=customer_token,
    )
    assert_http_error(
        "customer foreign cart",
        f"{SERVICES['cart']}/carts/{foreign_customer_id}/",
        403,
        token=customer_token,
    )
    assert_http_error(
        "customer foreign order detail",
        f"{SERVICES['order']}/orders/{foreign_order_id}/",
        403,
        token=customer_token,
    )
    assert_http_error(
        "customer spoofed checkout",
        f"{SERVICES['order']}/orders/",
        403,
        method="POST",
        payload={
            "customer_id": foreign_customer_id,
            "items": [
                {
                    "book_id": int(book["id"]),
                    "quantity": 1,
                    "unit_price": str(book["price"]),
                }
            ],
            "payment_method": "CARD",
            "shipping_address": "999 Forbidden Lane, HCMC",
        },
        token=customer_token,
    )
    assert_http_error(
        "customer spoofed review",
        f"{SERVICES['review']}/reviews/create/",
        403,
        method="POST",
        payload={
            "customer_id": foreign_customer_id,
            "book_id": int(book["id"]),
            "rating": 1,
            "comment": "spoof",
        },
        token=customer_token,
    )

    order = create_order_as_customer(customer_token, book)
    order_customer_id = int(order.get("customer_id", 0))
    if order_customer_id != customer_profile_id:
        raise SmokeTestError(
            f"checkout expected customer_id {customer_profile_id} but got {order_customer_id}"
        )

    own_orders = request_json(f"{SERVICES['order']}/orders/", token=customer_token)
    if not isinstance(own_orders, list):
        raise SmokeTestError("customer orders did not return a list")
    if any(int(item.get("customer_id", 0)) != customer_profile_id for item in own_orders):
        raise SmokeTestError("customer order list leaked another customer's order")
    request_json(f"{SERVICES['order']}/orders/{int(order['id'])}/", token=customer_token)

    confirm_order_delivery(int(order["id"]), manager_token)
    review = request_json(
        f"{SERVICES['review']}/reviews/create/",
        method="POST",
        payload={
            "book_id": int(book["id"]),
            "rating": 5,
            "comment": "Smoke verified review flow",
        },
        token=customer_token,
    )
    if not isinstance(review, dict):
        raise SmokeTestError("review create did not return an object")
    if int(review.get("customer_id", 0)) != customer_profile_id:
        raise SmokeTestError("review create did not derive customer id from the token")
    print("[ok] customer ownership and review flow")


def assert_recommendations(customer_id: int, token: str) -> None:
    """Assert that the recommendation endpoint returns a list payload."""
    payload = request_json(
        f"{SERVICES['recommend']}/recommendations/{customer_id}/",
        token=token,
    )
    if not isinstance(payload, dict):
        raise SmokeTestError("recommendations did not return an object")
    book_ids = payload.get("recommended_book_ids")
    if not isinstance(book_ids, list):
        raise SmokeTestError("recommendations missing recommended_book_ids")
    print(f"[ok] recommendations={len(book_ids)}")


def assert_customer_cannot_create_category(token: str) -> None:
    """Assert that customer tokens cannot use admin-only category writes."""
    timestamp = int(time.time())
    try:
        request_json(
            f"{SERVICES['catalog']}/categories/",
            method="POST",
            payload={"name": f"Forbidden {timestamp}", "description": "Nope"},
            token=token,
        )
    except urllib.error.HTTPError as exc:
        if exc.code == 403:
            print("[ok] category write blocked for customer")
            return
        raise
    raise SmokeTestError("customer token unexpectedly created a category")


def assert_manager_reports(token: str) -> None:
    """Assert that manager-service exposes owned KPI reporting."""
    payload = request_json(f"{SERVICES['manager']}/reports/overview/", internal=True)
    if not isinstance(payload, dict):
        raise SmokeTestError("reports overview did not return an object")
    for key in ("total_orders", "paid_orders", "revenue", "order_statuses", "shipment_statuses"):
        if key not in payload:
            raise SmokeTestError(f"reports overview missing {key}")
    print("[ok] manager reports")


def main() -> None:
    """Run the end-to-end smoke suite."""
    wait_for_service("catalog", f"{SERVICES['catalog']}/")
    wait_for_service("book", f"{SERVICES['book']}/")
    wait_for_service("customer", f"{SERVICES['customer']}/")
    wait_for_service("order", f"{SERVICES['order']}/")
    wait_for_service("pay", f"{SERVICES['pay']}/")
    wait_for_service("ship", f"{SERVICES['ship']}/")
    wait_for_service("review", f"{SERVICES['review']}/")
    wait_for_service("staff", f"{SERVICES['staff']}/")
    wait_for_service("manager", f"{SERVICES['manager']}/")
    wait_for_service("auth", f"{SERVICES['auth']}/login/")
    wait_for_service("recommend", f"{SERVICES['recommend']}/1/")

    manager_token = login_bootstrap_manager()

    assert_list_size("categories", f"{SERVICES['catalog']}/", 10)
    books = assert_list_size("books", f"{SERVICES['book']}/", 50)
    customers = assert_list_size_with_token(
        "customers",
        f"{SERVICES['customer']}/",
        30,
        manager_token,
    )
    orders = assert_list_size_with_token("orders", f"{SERVICES['order']}/", 10, manager_token)
    assert_list_size_with_token("payments", f"{SERVICES['pay']}/", 10, manager_token)
    assert_list_size_with_token("shipments", f"{SERVICES['ship']}/", 10, manager_token)
    assert_list_size_with_token("reviews", f"{SERVICES['review']}/", 10, manager_token)
    assert_list_size_with_token("staff", f"{SERVICES['staff']}/", 8, manager_token)
    assert_list_size_with_token("managers", f"{SERVICES['manager']}/", 4, manager_token)

    assert_current_account(manager_token, "MANAGER")
    assert_manager_reports(manager_token)

    customer_token = register_customer_account()
    customer_account = assert_current_account(customer_token, "CUSTOMER")
    assert_customer_cannot_create_category(customer_token)

    customer_profile_id = int(customer_account["profile_id"])
    first_customer_id = int(customers[0]["id"])
    if first_customer_id == customer_profile_id and len(customers) > 1:
        first_customer_id = int(customers[1]["id"])
    first_order_id = int(orders[0]["id"])
    assert_recommendations(first_customer_id, manager_token)
    assert_customer_boundaries(
        customer_token,
        customer_profile_id,
        first_customer_id,
        first_order_id,
        pick_in_stock_book(books),
        manager_token,
    )
    print("[smoke] passed")


if __name__ == "__main__":
    main()
