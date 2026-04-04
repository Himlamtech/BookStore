from __future__ import annotations

from typing import Any

import requests

from app.config import (
    BOOK_SERVICE_URL,
    CATALOG_SERVICE_URL,
    COMMENT_RATE_SERVICE_URL,
    INTERNAL_SERVICE_TOKEN,
    ORDER_SERVICE_URL,
)


class ServiceClientError(RuntimeError):
    """Raised when a downstream service request fails."""


def service_headers() -> dict[str, str]:
    """Return headers for trusted service-to-service calls."""
    if not INTERNAL_SERVICE_TOKEN:
        return {}
    return {"X-Internal-Token": INTERNAL_SERVICE_TOKEN}


def fetch_json(url: str, timeout: int = 10) -> Any:
    """Fetch JSON data from a downstream service."""
    try:
        response = requests.get(
            url,
            headers=service_headers(),
            timeout=timeout,
        )
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as exc:
        raise ServiceClientError(str(exc)) from exc


def fetch_books() -> list[dict[str, Any]]:
    """Fetch all books from book-service."""
    data = fetch_json(f"{BOOK_SERVICE_URL}/books/")
    return data if isinstance(data, list) else []


def fetch_book(book_id: int) -> dict[str, Any] | None:
    """Fetch a single book by id."""
    data = fetch_json(f"{BOOK_SERVICE_URL}/books/{book_id}/")
    return data if isinstance(data, dict) else None


def fetch_categories() -> list[dict[str, Any]]:
    """Fetch all categories from catalog-service."""
    data = fetch_json(f"{CATALOG_SERVICE_URL}/categories/")
    return data if isinstance(data, list) else []


def fetch_reviews_for_book(book_id: int) -> list[dict[str, Any]]:
    """Fetch all reviews for a single book."""
    data = fetch_json(f"{COMMENT_RATE_SERVICE_URL}/reviews/book/{book_id}/")
    return data if isinstance(data, list) else []


def fetch_reviews() -> list[dict[str, Any]]:
    """Fetch all reviews."""
    data = fetch_json(f"{COMMENT_RATE_SERVICE_URL}/reviews/")
    return data if isinstance(data, list) else []


def fetch_orders() -> list[dict[str, Any]]:
    """Fetch all orders."""
    data = fetch_json(f"{ORDER_SERVICE_URL}/orders/")
    return data if isinstance(data, list) else []
