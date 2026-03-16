import os

import requests
from django.shortcuts import render

BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")
CUSTOMER_SERVICE_URL = os.environ.get("CUSTOMER_SERVICE_URL", "http://customer-service:8000")
CART_SERVICE_URL = os.environ.get("CART_SERVICE_URL", "http://cart-service:8000")
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")
STAFF_SERVICE_URL = os.environ.get("STAFF_SERVICE_URL", "http://staff-service:8000")
CATALOG_SERVICE_URL = os.environ.get("CATALOG_SERVICE_URL", "http://catalog-service:8000")
COMMENT_RATE_SERVICE_URL = os.environ.get(
    "COMMENT_RATE_SERVICE_URL", "http://comment-rate-service:8000"
)
RECOMMENDER_SERVICE_URL = os.environ.get(
    "RECOMMENDER_SERVICE_URL", "http://recommender-ai-service:8000"
)


def _safe_list(url: str) -> tuple[list, str | None]:
    """Fetch a list payload from an upstream service."""
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list):
            return data, None
        return [], "Unexpected upstream response"
    except requests.RequestException as exc:
        return [], str(exc)


def home(request):
    """Landing page with cross-service summary metrics."""
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")

    confirmed_orders = sum(1 for item in orders if item.get("status") == "CONFIRMED")
    pending_orders = sum(1 for item in orders if item.get("status") == "PENDING")

    notices = [
        error for error in (books_error, customers_error, orders_error) if error is not None
    ]

    return render(
        request,
        "home.html",
        {
            "book_count": len(books),
            "customer_count": len(customers),
            "order_count": len(orders),
            "confirmed_orders": confirmed_orders,
            "pending_orders": pending_orders,
            "notices": notices,
        },
    )


def book_list(request):
    """Staff book management: list and create books."""
    error = None
    if request.method == "POST":
        data = {
            "title": request.POST.get("title", ""),
            "author": request.POST.get("author", ""),
            "price": request.POST.get("price", "0"),
            "stock": request.POST.get("stock", "0"),
        }
        try:
            resp = requests.post(f"{BOOK_SERVICE_URL}/books/", json=data, timeout=5)
            resp.raise_for_status()
        except requests.RequestException as exc:
            error = str(exc)

    books = []
    try:
        resp = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
        resp.raise_for_status()
        books = resp.json()
    except requests.RequestException as exc:
        error = str(exc)

    return render(
        request,
        "books.html",
        {
            "books": books,
            "error": error,
            "book_count": len(books),
            "in_stock_count": sum(1 for item in books if int(item.get("stock", 0)) > 0),
            "out_of_stock_count": sum(
                1 for item in books if int(item.get("stock", 0)) <= 0
            ),
        },
    )


def customer_list(request):
    """Customer management: list and register customers."""
    error = None
    if request.method == "POST":
        data = {
            "name": request.POST.get("name", ""),
            "email": request.POST.get("email", ""),
        }
        try:
            resp = requests.post(
                f"{CUSTOMER_SERVICE_URL}/customers/", json=data, timeout=5
            )
            resp.raise_for_status()
        except requests.RequestException as exc:
            error = str(exc)

    customers = []
    try:
        resp = requests.get(f"{CUSTOMER_SERVICE_URL}/customers/", timeout=5)
        resp.raise_for_status()
        customers = resp.json()
    except requests.RequestException as exc:
        error = str(exc)

    return render(
        request,
        "customers.html",
        {"customers": customers, "error": error, "customer_count": len(customers)},
    )


def view_cart(request, customer_id: int):
    """Customer cart view."""
    error = None
    items = []
    try:
        resp = requests.get(f"{CART_SERVICE_URL}/carts/{customer_id}/", timeout=5)
        resp.raise_for_status()
        cart_data = resp.json()
        items = cart_data.get("items", [])
    except requests.RequestException as exc:
        error = str(exc)

    return render(
        request,
        "cart.html",
        {
            "items": items,
            "customer_id": customer_id,
            "error": error,
            "item_count": len(items),
            "total_quantity": sum(int(item.get("quantity", 0)) for item in items),
        },
    )


def order_list(request):
    """View all orders."""
    error = None
    orders = []
    try:
        resp = requests.get(f"{ORDER_SERVICE_URL}/orders/", timeout=5)
        resp.raise_for_status()
        orders = resp.json()
    except requests.RequestException as exc:
        error = str(exc)

    return render(
        request,
        "orders.html",
        {
            "orders": orders,
            "error": error,
            "order_count": len(orders),
            "confirmed_count": sum(1 for order in orders if order.get("status") == "CONFIRMED"),
        },
    )
