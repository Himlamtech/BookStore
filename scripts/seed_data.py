#!/usr/bin/env python3
"""Seed BookStore microservices with demo data via REST APIs."""

from __future__ import annotations

import json
import os
import random
import time
import urllib.error
import urllib.request
from typing import Any

RANDOM = random.Random(20260316)
INTERNAL_SERVICE_TOKEN = os.environ.get(
    "INTERNAL_SERVICE_TOKEN",
    "bookstore-internal-token",
).strip()

SERVICES = {
    "auth": os.environ.get("AUTH_API_URL", "http://localhost:8012"),
    "book": os.environ.get("BOOK_API_URL", "http://localhost:8002"),
    "customer": os.environ.get("CUSTOMER_API_URL", "http://localhost:8001"),
    "cart": os.environ.get("CART_API_URL", "http://localhost:8003"),
    "order": os.environ.get("ORDER_API_URL", "http://localhost:8004"),
    "pay": os.environ.get("PAY_API_URL", "http://localhost:8005"),
    "ship": os.environ.get("SHIP_API_URL", "http://localhost:8006"),
    "review": os.environ.get("REVIEW_API_URL", "http://localhost:8007"),
    "staff": os.environ.get("STAFF_API_URL", "http://localhost:8009"),
    "manager": os.environ.get("MANAGER_API_URL", "http://localhost:8010"),
    "catalog": os.environ.get("CATALOG_API_URL", "http://localhost:8011"),
}

TARGETS = {
    "categories": 10,
    "books": 50,
    "customers": 30,
    "staff": 8,
    "managers": 4,
    "orders": 36,
    "reviews": 150,
    "cart_items": 60,
}


def request_json(url: str, method: str = "GET", payload: dict[str, Any] | None = None) -> Any:
    """Send JSON request and parse JSON response."""
    data = None
    headers = {"Content-Type": "application/json"}
    if INTERNAL_SERVICE_TOKEN:
        headers["X-Internal-Token"] = INTERNAL_SERVICE_TOKEN
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=8) as response:
        body = response.read().decode("utf-8")
        if not body:
            return None
        return json.loads(body)


def safe_get_list(url: str) -> list[dict[str, Any]]:
    """Best-effort list fetch."""
    try:
        data = request_json(url)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def wait_for_service(
    name: str,
    url: str,
    retries: int = 40,
    accept_http_error: bool = False,
) -> None:
    """Wait until endpoint returns successfully."""
    for _ in range(retries):
        try:
            request_json(url)
            print(f"[ready] {name}")
            return
        except urllib.error.HTTPError:
            if accept_http_error:
                print(f"[ready] {name}")
                return
            time.sleep(2)
        except Exception:
            time.sleep(2)
    raise RuntimeError(f"Service {name} not ready at {url}")


def seed_categories() -> list[dict[str, Any]]:
    """Seed catalog categories."""
    base = f"{SERVICES['catalog']}/categories/"
    categories = safe_get_list(base)
    existing = {item.get("name") for item in categories}

    names = [
        "Technology", "Science", "Business", "Self Help", "History",
        "Fantasy", "Education", "Art & Design", "Psychology", "Finance",
    ]

    for name in names:
        if len(categories) >= TARGETS["categories"]:
            break
        if name in existing:
            continue
        payload = {"name": name, "description": f"{name} books collection"}
        try:
            created = request_json(base, method="POST", payload=payload)
            categories.append(created)
            existing.add(name)
        except urllib.error.HTTPError:
            continue

    print(f"[seed] categories={len(categories)}")
    return categories


def seed_books(categories: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Seed book catalog."""
    base = f"{SERVICES['book']}/books/"
    books = safe_get_list(base)

    titles = [
        "Clean Architecture", "Domain-Driven Design", "Refactoring", "Designing Data-Intensive Apps",
        "Pragmatic Programmer", "The Staff Engineer Path", "Python Microservices", "API Design Patterns",
        "Distributed Systems 101", "Reliable Engineering", "Cloud Native Handbook", "Event Driven Systems",
        "Leadership for Tech", "Product Engineering", "Data Pipelines in Practice", "Scaling Startups",
        "Modern Django", "Advanced REST APIs", "Secure Coding Guide", "UX for Engineers",
        "Machine Learning Basics", "Prompt Engineering Playbook", "AI Product Strategy", "System Design Interview",
        "Algorithms Deep Dive", "Testing in Production", "Observability Handbook", "Performance Tuning",
        "SQL Masterclass", "NoSQL Patterns", "Kubernetes in Action", "Docker from Zero",
        "Gateway Patterns", "Saga Transactions", "Resilient Architecture", "CQRS by Example",
        "Event Sourcing Journey", "Building Recommenders", "Human-Centered Design", "Lean Analytics",
        "Behavioral Economics", "The Creative Habit", "Thinking in Systems", "Decision Making",
        "Communication for Teams", "Negotiation for PMs", "Roadmap Strategy", "Engineering Metrics",
    ]

    while len(books) < TARGETS["books"]:
        index = len(books) % len(titles)
        cat = RANDOM.choice(categories) if categories else None
        category_name = cat.get("name", "General") if cat else "General"
        title = f"{titles[index]} #{len(books) + 1}"
        payload = {
            "title": title,
            "author": f"Author {RANDOM.randint(1, 40)}",
            "summary": (
                f"{title} is a {category_name.lower()} title for bookstore readers. "
                f"It focuses on practical lessons, modern ideas, and actionable insights "
                f"that can help readers apply the topic quickly."
            ),
            "price": str(round(RANDOM.uniform(8, 60), 2)),
            "stock": RANDOM.randint(0, 90),
            "catalog_id": cat.get("id") if cat else None,
        }
        created = request_json(base, method="POST", payload=payload)
        books.append(created)

    print(f"[seed] books={len(books)}")
    return books


def seed_customers() -> list[dict[str, Any]]:
    """Seed customers via the internal customer-service contract."""
    base = f"{SERVICES['customer']}/customers/"
    customers = safe_get_list(base)

    first_names = [
        "Alex", "Jamie", "Morgan", "Taylor", "Casey", "Jordan", "Riley", "Sam", "Drew", "Avery",
        "Quinn", "Skyler", "Reese", "Cameron", "Parker", "Elliot", "Hayden", "Rowan", "Dakota", "Emerson",
        "Phoenix", "Kai", "Noel", "Harper", "River", "Sage", "Charlie", "Milan", "Indigo", "Robin",
    ]
    last_names = [
        "Nguyen", "Tran", "Le", "Pham", "Hoang", "Vo", "Bui", "Do", "Ngo", "Dinh",
        "Luu", "Pham", "Vu", "Dang", "Truong", "Huynh", "Ta", "Mai", "Cao", "Ton",
    ]

    existing_emails = {item.get("email", "") for item in customers}

    i = len(customers)
    while len(customers) < TARGETS["customers"]:
        first = first_names[i % len(first_names)]
        last = last_names[(i * 3) % len(last_names)]
        email = f"{first.lower()}.{last.lower()}.{i}@seed.bookstore.dev"
        if email in existing_emails:
            i += 1
            continue
        payload = {"name": f"{first} {last}", "email": email}
        created = request_json(base, method="POST", payload=payload)
        customers.append(created)
        existing_emails.add(email)
        i += 1

    print(f"[seed] customers={len(customers)}")
    return customers


def seed_people(endpoint: str, key: str, target: int) -> None:
    """Seed staff/manager people entities."""
    base = f"{SERVICES[key]}/{endpoint}/"
    items = safe_get_list(base)
    existing_emails = {item.get("email", "") for item in items}

    idx = len(items)
    while len(items) < target:
        email = f"{endpoint}.{idx}@seed.bookstore.dev"
        if email in existing_emails:
            idx += 1
            continue

        payload: dict[str, Any] = {
            "name": f"{endpoint.capitalize()} {idx}",
            "email": email,
        }
        if endpoint == "staff":
            payload["role"] = RANDOM.choice(["EDITOR", "OPS", "ADMIN"])

        created = request_json(base, method="POST", payload=payload)
        items.append(created)
        existing_emails.add(email)
        idx += 1

    print(f"[seed] {endpoint}={len(items)}")


def seed_orders(customers: list[dict[str, Any]], books: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Seed order data and trigger payment/shipment chain."""
    base = f"{SERVICES['order']}/orders/"
    orders = safe_get_list(base)

    while len(orders) < TARGETS["orders"] and customers and books:
        customer = RANDOM.choice(customers)
        chosen = RANDOM.sample(books, k=RANDOM.randint(1, min(3, len(books))))
        items = []
        for book in chosen:
            items.append(
                {
                    "book_id": book["id"],
                    "quantity": RANDOM.randint(1, 3),
                    "unit_price": str(book["price"]),
                }
            )

        payload = {
            "customer_id": customer["id"],
            "items": items,
            "payment_method": RANDOM.choice(["CARD", "COD", "BANKING"]),
            "shipping_address": f"{RANDOM.randint(10, 999)} Demo Street, HCMC",
        }
        try:
            request_json(base, method="POST", payload=payload)
        except urllib.error.HTTPError:
            pass
        orders = safe_get_list(base)

    print(f"[seed] orders={len(orders)}")
    return orders


def enrich_order_workflow(orders: list[dict[str, Any]]) -> None:
    """Make order, payment, and shipment status data more realistic and visible."""
    if not orders:
        print("[seed] workflow skipped (missing orders)")
        return

    touched = 0
    for index, order in enumerate(orders[:18]):
        order_id = int(order["id"])

        if index % 6 == 0:
            try:
                request_json(
                    f"{SERVICES['order']}/orders/{order_id}/status/",
                    method="PUT",
                    payload={"status": "CANCELLED"},
                )
            except urllib.error.HTTPError:
                pass

        try:
            payments = safe_get_list(f"{SERVICES['pay']}/payments/{order_id}/")
            for payment in payments:
                payment_id = int(payment["id"])
                if index % 6 == 0:
                    request_json(
                        f"{SERVICES['pay']}/payments/{payment_id}/cancel/",
                        method="POST",
                    )
                else:
                    request_json(
                        f"{SERVICES['pay']}/payments/{payment_id}/confirm/",
                        method="POST",
                    )
        except urllib.error.HTTPError:
            pass

        try:
            shipments = safe_get_list(f"{SERVICES['ship']}/shipments/{order_id}/")
            for shipment in shipments:
                shipment_id = int(shipment["id"])
                if index % 6 == 0:
                    request_json(
                        f"{SERVICES['ship']}/shipments/{shipment_id}/cancel/",
                        method="POST",
                    )
                else:
                    for next_status in ("PROCESSING", "SHIPPED", "DELIVERED"):
                        request_json(
                            f"{SERVICES['ship']}/shipments/{shipment_id}/status/",
                            method="POST",
                            payload={"status": next_status},
                        )
        except urllib.error.HTTPError:
            pass

        touched += 1

    print(f"[seed] workflow_orders~={touched}")


def seed_reviews(customers: list[dict[str, Any]], books: list[dict[str, Any]]) -> None:
    """Seed review/rating data."""
    if not customers or not books:
        print("[seed] reviews skipped (missing books/customers)")
        return

    delivered_pairs: list[tuple[int, int]] = []
    for order in safe_get_list(f"{SERVICES['order']}/orders/"):
        order_id = int(order.get("id", 0))
        shipments = safe_get_list(f"{SERVICES['ship']}/shipments/{order_id}/")
        if not any(row.get("status") == "DELIVERED" for row in shipments):
            continue

        customer_id = int(order.get("customer_id", 0))
        for item in order.get("items", []):
            delivered_pairs.append((customer_id, int(item.get("book_id", 0))))

    pairs: set[tuple[int, int]] = set()
    for book in books[:20]:
        existing = safe_get_list(f"{SERVICES['review']}/reviews/book/{book['id']}/")
        for row in existing:
            pairs.add((int(row["customer_id"]), int(row["book_id"])))

    eligible_pairs = list({pair for pair in delivered_pairs if pair not in pairs and pair[1] > 0})
    RANDOM.shuffle(eligible_pairs)

    for customer_id, book_id in eligible_pairs[: TARGETS["reviews"]]:
        payload = {
            "customer_id": customer_id,
            "book_id": book_id,
            "rating": RANDOM.randint(3, 5),
            "comment": RANDOM.choice(
                [
                    "Great readability and practical insights.",
                    "Useful examples, easy to follow.",
                    "Solid content for beginners and intermediates.",
                    "Would recommend for engineering teams.",
                    "Excellent reference for day-to-day work.",
                ]
            ),
        }

        try:
            request_json(
                f"{SERVICES['review']}/reviews/create/",
                method="POST",
                payload=payload,
            )
            pairs.add((customer_id, book_id))
        except urllib.error.HTTPError:
            continue

    print(f"[seed] reviews~={len(pairs)}")


def seed_cart_items(customers: list[dict[str, Any]], books: list[dict[str, Any]]) -> None:
    """Seed cart items for first customers."""
    if not customers or not books:
        print("[seed] cart_items skipped (missing books/customers)")
        return

    created = 0
    for customer in customers[: min(18, len(customers))]:
        try:
            cart = request_json(f"{SERVICES['cart']}/carts/{customer['id']}/")
        except urllib.error.HTTPError:
            continue

        cart_id = cart.get("id")
        existing_pairs = {(row.get("book_id"), row.get("quantity")) for row in cart.get("items", [])}
        desired = RANDOM.randint(2, 4)
        tries = 0

        while len(existing_pairs) < desired and created < TARGETS["cart_items"] and tries < 20:
            tries += 1
            book = RANDOM.choice(books)
            quantity = RANDOM.randint(1, 3)
            pair = (book["id"], quantity)
            if pair in existing_pairs:
                continue

            payload = {"cart": cart_id, "book_id": book["id"], "quantity": quantity}
            try:
                request_json(f"{SERVICES['cart']}/cart-items/", method="POST", payload=payload)
                existing_pairs.add(pair)
                created += 1
            except urllib.error.HTTPError:
                continue

    print(f"[seed] cart_items+={created}")


def main() -> None:
    """Seed all demo data."""
    print("[seed] waiting for services...")
    wait_for_service("catalog", f"{SERVICES['catalog']}/categories/")
    wait_for_service("book", f"{SERVICES['book']}/books/")
    wait_for_service("customer", f"{SERVICES['customer']}/customers/")
    wait_for_service("order", f"{SERVICES['order']}/orders/")
    wait_for_service(
        "review",
        f"{SERVICES['review']}/reviews/book/1/",
        accept_http_error=True,
    )
    wait_for_service("staff", f"{SERVICES['staff']}/staff/")
    wait_for_service("manager", f"{SERVICES['manager']}/managers/")
    wait_for_service(
        "cart",
        f"{SERVICES['cart']}/carts/999999/",
        accept_http_error=True,
    )

    categories = seed_categories()
    books = seed_books(categories)
    customers = seed_customers()
    seed_people("staff", "staff", TARGETS["staff"])
    seed_people("managers", "manager", TARGETS["managers"])
    orders = seed_orders(customers, books)
    enrich_order_workflow(orders)
    seed_reviews(customers, books)
    seed_cart_items(customers, books)

    print("[seed] done")


if __name__ == "__main__":
    main()
