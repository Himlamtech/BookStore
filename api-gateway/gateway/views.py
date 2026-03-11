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


def home(request):
    """Landing page."""
    return render(request, "home.html")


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

    return render(request, "books.html", {"books": books, "error": error})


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

    return render(request, "customers.html", {"customers": customers, "error": error})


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
        {"items": items, "customer_id": customer_id, "error": error},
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

    return render(request, "orders.html", {"orders": orders, "error": error})
