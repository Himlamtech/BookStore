import os
from urllib.parse import urlencode

import requests
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")
CUSTOMER_SERVICE_URL = os.environ.get("CUSTOMER_SERVICE_URL", "http://customer-service:8000")
CART_SERVICE_URL = os.environ.get("CART_SERVICE_URL", "http://cart-service:8000")
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")
PAY_SERVICE_URL = os.environ.get("PAY_SERVICE_URL", "http://pay-service:8000")
SHIP_SERVICE_URL = os.environ.get("SHIP_SERVICE_URL", "http://ship-service:8000")
STAFF_SERVICE_URL = os.environ.get("STAFF_SERVICE_URL", "http://staff-service:8000")
MANAGER_SERVICE_URL = os.environ.get("MANAGER_SERVICE_URL", "http://manager-service:8000")
CATALOG_SERVICE_URL = os.environ.get("CATALOG_SERVICE_URL", "http://catalog-service:8000")
COMMENT_RATE_SERVICE_URL = os.environ.get(
    "COMMENT_RATE_SERVICE_URL", "http://comment-rate-service:8000"
)
RECOMMENDER_SERVICE_URL = os.environ.get(
    "RECOMMENDER_SERVICE_URL", "http://recommender-ai-service:8000"
)


def _request_json(
    method: str,
    url: str,
    *,
    json_data: dict | None = None,
) -> tuple[dict | list | None, str | None]:
    """Send an upstream JSON request and return payload with an error string."""
    try:
        response = requests.request(method, url, json=json_data, timeout=5)
        response.raise_for_status()
        if response.status_code == 204:
            return {}, None
        return response.json(), None
    except requests.RequestException as exc:
        return None, str(exc)


def _safe_list(url: str) -> tuple[list, str | None]:
    """Fetch a list payload from an upstream service."""
    data, error = _request_json("GET", url)
    if error is not None:
        return [], error
    if isinstance(data, list):
        return data, None
    return [], "Unexpected upstream response"


def _safe_object(url: str) -> tuple[dict, str | None]:
    """Fetch an object payload from an upstream service."""
    data, error = _request_json("GET", url)
    if error is not None:
        return {}, error
    if isinstance(data, dict):
        return data, None
    return {}, "Unexpected upstream response"


def _ensure_cart(customer_id: int) -> tuple[dict, str | None]:
    """Fetch a customer's cart, creating one if it does not exist yet."""
    cart_data, error = _safe_object(f"{CART_SERVICE_URL}/carts/{customer_id}/")
    if not error:
        return cart_data, None

    if "404" not in error and "Cart not found" not in error:
        return {}, error

    created_cart, create_error = _request_json(
        "POST",
        f"{CART_SERVICE_URL}/carts/",
        json_data={"customer_id": customer_id},
    )
    if create_error is not None:
        return {}, create_error
    if isinstance(created_cart, dict):
        return created_cart, None
    return {}, "Unexpected cart create response"


def _int_value(raw_value: str | None, default: int = 0) -> int:
    """Parse an integer from form data."""
    if not raw_value:
        return default
    try:
        return int(raw_value)
    except (TypeError, ValueError):
        return default


def _first_id(items: list[dict]) -> int | None:
    """Return the first integer id from a list payload."""
    for item in items:
        value = item.get("id")
        if isinstance(value, int):
            return value
    return None


def _book_lookup(books: list[dict]) -> dict[int, dict]:
    """Build a lookup table for books by id."""
    return {int(book["id"]): book for book in books if "id" in book}


def _book_list_url(
    *,
    query: str = "",
    category_id: str = "",
    stock_filter: str = "",
    sort: str = "",
) -> str:
    """Build a book-service list URL with filter params."""
    params = {
        key: value
        for key, value in {
            "q": query.strip(),
            "category_id": category_id.strip(),
            "stock": stock_filter.strip(),
            "sort": sort.strip(),
        }.items()
        if value
    }
    if not params:
        return f"{BOOK_SERVICE_URL}/books/"
    return f"{BOOK_SERVICE_URL}/books/?{urlencode(params)}"


def _orders_for_customer(orders: list[dict], customer_id: int) -> list[dict]:
    """Filter orders by customer id."""
    return [order for order in orders if int(order.get("customer_id", 0)) == customer_id]


def _workflow_maps(order_ids: list[int]) -> tuple[dict[int, list], dict[int, list]]:
    """Fetch payment and shipment state for each order id."""
    payment_map: dict[int, list] = {}
    shipment_map: dict[int, list] = {}
    for order_id in order_ids:
        payments, _ = _safe_list(f"{PAY_SERVICE_URL}/payments/{order_id}/")
        shipments, _ = _safe_list(f"{SHIP_SERVICE_URL}/shipments/{order_id}/")
        payment_map[order_id] = payments
        shipment_map[order_id] = shipments
    return payment_map, shipment_map


def _attach_workflow(orders: list[dict]) -> list[dict]:
    """Attach payment and shipment lists directly to each order dict."""
    payment_map, shipment_map = _workflow_maps([int(order["id"]) for order in orders])
    enriched: list[dict] = []
    for order in orders:
        order_id = int(order["id"])
        enriched.append(
            {
                **order,
                "payments": payment_map.get(order_id, []),
                "shipments": shipment_map.get(order_id, []),
            }
        )
    return enriched


def home(request: HttpRequest) -> HttpResponse:
    """Render dashboard with real bookstore flow highlights."""
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    categories, categories_error = _safe_list(f"{CATALOG_SERVICE_URL}/categories/")
    active_customer_id = _int_value(request.GET.get("customer_id"), _first_id(customers) or 0)
    active_customer = next(
        (item for item in customers if int(item.get("id", 0)) == active_customer_id),
        customers[0] if customers else None,
    )

    customer_orders = _attach_workflow(
        sorted(
            _orders_for_customer(orders, active_customer_id),
            key=lambda item: int(item.get("id", 0)),
            reverse=True,
        )[:5]
    )
    cart_data, cart_error = _ensure_cart(active_customer_id) if active_customer_id else ({}, None)
    reco_data, reco_error = _request_json(
        "GET", f"{RECOMMENDER_SERVICE_URL}/recommendations/{active_customer_id}/"
    )

    book_map = _book_lookup(books)
    recommended_ids = reco_data.get("recommended_book_ids", []) if isinstance(reco_data, dict) else []
    recommended_books = [book_map[book_id] for book_id in recommended_ids[:4] if book_id in book_map]
    featured_books = sorted(books, key=lambda item: int(item.get("stock", 0)), reverse=True)[:6]
    latest_orders = customer_orders

    notices = [
        error
        for error in (
            books_error,
            customers_error,
            orders_error,
            categories_error,
            cart_error,
            reco_error,
        )
        if error is not None
    ]

    return render(
        request,
        "home.html",
        {
            "books": books,
            "book_count": len(books),
            "customer_count": len(customers),
            "order_count": len(orders),
            "confirmed_orders": sum(1 for item in orders if item.get("status") == "CONFIRMED"),
            "pending_orders": sum(1 for item in orders if item.get("status") == "PENDING"),
            "category_count": len(categories),
            "staff_count": len(_safe_list(f"{STAFF_SERVICE_URL}/staff/")[0]),
            "manager_count": len(_safe_list(f"{MANAGER_SERVICE_URL}/managers/")[0]),
            "active_customer": active_customer,
            "customers": customers[:10],
            "cart_item_count": len(cart_data.get("items", [])),
            "latest_orders": latest_orders,
            "recommended_books": recommended_books,
            "featured_books": featured_books,
            "notices": notices,
        },
    )


def book_list(request: HttpRequest) -> HttpResponse:
    """Render storefront plus book management actions."""
    error = None
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    active_customer_id = _int_value(request.GET.get("customer_id"), _first_id(customers) or 0)
    query = request.GET.get("q", "")
    category_id = request.GET.get("category_id", "")
    stock_filter = request.GET.get("stock", "")
    sort = request.GET.get("sort", "newest")

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create":
            payload = {
                "title": request.POST.get("title", ""),
                "author": request.POST.get("author", ""),
                "price": request.POST.get("price", "0"),
                "stock": _int_value(request.POST.get("stock")),
                "catalog_id": _int_value(request.POST.get("catalog_id"), 1),
            }
            _, error = _request_json("POST", f"{BOOK_SERVICE_URL}/books/", json_data=payload)
        elif action == "update":
            book_id = request.POST.get("book_id", "")
            payload = {
                "title": request.POST.get("title", ""),
                "author": request.POST.get("author", ""),
                "price": request.POST.get("price", "0"),
                "stock": _int_value(request.POST.get("stock")),
                "catalog_id": _int_value(request.POST.get("catalog_id"), 1),
            }
            _, error = _request_json("PUT", f"{BOOK_SERVICE_URL}/books/{book_id}/", json_data=payload)
        elif action == "delete":
            book_id = request.POST.get("book_id", "")
            _, error = _request_json("DELETE", f"{BOOK_SERVICE_URL}/books/{book_id}/")
        elif action == "add-to-cart":
            cart_data, cart_error = _ensure_cart(active_customer_id)
            if cart_error is not None:
                error = cart_error
            else:
                payload = {
                    "cart": int(cart_data["id"]),
                    "book_id": _int_value(request.POST.get("book_id")),
                    "quantity": _int_value(request.POST.get("quantity"), 1),
                }
                _, error = _request_json("POST", f"{CART_SERVICE_URL}/cart-items/", json_data=payload)
            if error is None:
                return redirect(f"/books/?customer_id={active_customer_id}")

    books, list_error = _safe_list(
        _book_list_url(
            query=query,
            category_id=category_id,
            stock_filter=stock_filter,
            sort=sort,
        )
    )
    categories, categories_error = _safe_list(f"{CATALOG_SERVICE_URL}/categories/")
    cart_data, cart_error = _ensure_cart(active_customer_id) if active_customer_id else ({}, None)
    active_customer = next(
        (item for item in customers if int(item.get("id", 0)) == active_customer_id),
        customers[0] if customers else None,
    )
    error = error or list_error or categories_error or customers_error or cart_error
    return render(
        request,
        "books.html",
        {
            "books": books,
            "categories": categories,
            "customers": customers,
            "active_customer": active_customer,
            "cart_item_count": len(cart_data.get("items", [])),
            "error": error,
            "book_count": len(books),
            "in_stock_count": sum(1 for item in books if int(item.get("stock", 0)) > 0),
            "out_of_stock_count": sum(1 for item in books if int(item.get("stock", 0)) <= 0),
            "query": query,
            "selected_category_id": category_id,
            "selected_stock": stock_filter,
            "selected_sort": sort,
        },
    )


def book_detail(request: HttpRequest, book_id: int) -> HttpResponse:
    """Render a detail page for a single book with reviews and related books."""
    error = None
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    active_customer_id = _int_value(request.GET.get("customer_id"), _first_id(customers) or 0)
    active_customer = next(
        (item for item in customers if int(item.get("id", 0)) == active_customer_id),
        customers[0] if customers else None,
    )

    if request.method == "POST" and request.POST.get("action") == "add-to-cart":
        cart_data, cart_error = _ensure_cart(active_customer_id)
        if cart_error is not None:
            error = cart_error
        else:
            payload = {
                "cart": int(cart_data["id"]),
                "book_id": book_id,
                "quantity": _int_value(request.POST.get("quantity"), 1),
            }
            _, error = _request_json("POST", f"{CART_SERVICE_URL}/cart-items/", json_data=payload)
        if error is None:
            return redirect(f"/books/{book_id}/?customer_id={active_customer_id}")

    book, book_error = _safe_object(f"{BOOK_SERVICE_URL}/books/{book_id}/")
    categories, categories_error = _safe_list(f"{CATALOG_SERVICE_URL}/categories/")
    reviews, reviews_error = _safe_list(f"{COMMENT_RATE_SERVICE_URL}/reviews/book/{book_id}/")
    all_books, all_books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    cart_data, cart_error = _ensure_cart(active_customer_id) if active_customer_id else ({}, None)

    category = next(
        (item for item in categories if int(item.get("id", 0)) == int(book.get("catalog_id", 0))),
        None,
    )
    related_books = [
        item
        for item in all_books
        if int(item.get("id", 0)) != book_id
        and _int_value(str(item.get("catalog_id") or "0"))
        == _int_value(str(book.get("catalog_id") or "0"))
    ][:4]
    average_rating = (
        sum(int(review.get("rating", 0)) for review in reviews) / len(reviews)
        if reviews
        else 0
    )

    error = error or book_error or customers_error or categories_error or reviews_error or all_books_error or cart_error
    return render(
        request,
        "book_detail.html",
        {
            "book": book,
            "category": category,
            "reviews": reviews,
            "related_books": related_books,
            "active_customer": active_customer,
            "cart_item_count": len(cart_data.get("items", [])),
            "average_rating": f"{average_rating:.1f}" if reviews else "N/A",
            "review_count": len(reviews),
            "error": error,
        },
    )


def customer_list(request: HttpRequest) -> HttpResponse:
    """Manage customers and expose customer journey entrypoints."""
    error = None
    if request.method == "POST":
        action = request.POST.get("action")
        payload = {
            "name": request.POST.get("name", ""),
            "email": request.POST.get("email", ""),
        }
        if action == "create":
            created_customer, error = _request_json(
                "POST",
                f"{CUSTOMER_SERVICE_URL}/customers/",
                json_data=payload,
            )
            if error is None and isinstance(created_customer, dict):
                _ensure_cart(int(created_customer.get("id", 0)))
        elif action == "update":
            customer_id = request.POST.get("customer_id", "")
            _, error = _request_json(
                "PUT",
                f"{CUSTOMER_SERVICE_URL}/customers/{customer_id}/",
                json_data=payload,
            )
        elif action == "delete":
            customer_id = request.POST.get("customer_id", "")
            _, error = _request_json("DELETE", f"{CUSTOMER_SERVICE_URL}/customers/{customer_id}/")

    customers, list_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    error = error or list_error
    return render(
        request,
        "customers.html",
        {"customers": customers, "error": error, "customer_count": len(customers)},
    )


def category_list(request: HttpRequest) -> HttpResponse:
    """Manage catalog categories."""
    error = None
    if request.method == "POST":
        action = request.POST.get("action")
        payload = {
            "name": request.POST.get("name", ""),
            "description": request.POST.get("description", ""),
        }
        if action == "create":
            _, error = _request_json("POST", f"{CATALOG_SERVICE_URL}/categories/", json_data=payload)
        elif action == "update":
            category_id = request.POST.get("category_id", "")
            _, error = _request_json(
                "PUT",
                f"{CATALOG_SERVICE_URL}/categories/{category_id}/",
                json_data=payload,
            )
        elif action == "delete":
            category_id = request.POST.get("category_id", "")
            _, error = _request_json("DELETE", f"{CATALOG_SERVICE_URL}/categories/{category_id}/")

    categories, list_error = _safe_list(f"{CATALOG_SERVICE_URL}/categories/")
    error = error or list_error
    return render(
        request,
        "categories.html",
        {"categories": categories, "error": error, "category_count": len(categories)},
    )


def staff_list(request: HttpRequest) -> HttpResponse:
    """Manage staff members."""
    error = None
    if request.method == "POST":
        action = request.POST.get("action")
        payload = {
            "name": request.POST.get("name", ""),
            "email": request.POST.get("email", ""),
            "role": request.POST.get("role", "EDITOR"),
        }
        if action == "create":
            _, error = _request_json("POST", f"{STAFF_SERVICE_URL}/staff/", json_data=payload)
        elif action == "update":
            staff_id = request.POST.get("staff_id", "")
            _, error = _request_json(
                "PUT",
                f"{STAFF_SERVICE_URL}/staff/{staff_id}/",
                json_data=payload,
            )
        elif action == "delete":
            staff_id = request.POST.get("staff_id", "")
            _, error = _request_json("DELETE", f"{STAFF_SERVICE_URL}/staff/{staff_id}/")

    staff_members, list_error = _safe_list(f"{STAFF_SERVICE_URL}/staff/")
    error = error or list_error
    return render(
        request,
        "staff.html",
        {"staff_members": staff_members, "error": error, "staff_count": len(staff_members)},
    )


def manager_list(request: HttpRequest) -> HttpResponse:
    """Manage managers."""
    error = None
    if request.method == "POST":
        action = request.POST.get("action")
        payload = {
            "name": request.POST.get("name", ""),
            "email": request.POST.get("email", ""),
        }
        if action == "create":
            _, error = _request_json("POST", f"{MANAGER_SERVICE_URL}/managers/", json_data=payload)
        elif action == "update":
            manager_id = request.POST.get("manager_id", "")
            _, error = _request_json(
                "PUT",
                f"{MANAGER_SERVICE_URL}/managers/{manager_id}/",
                json_data=payload,
            )
        elif action == "delete":
            manager_id = request.POST.get("manager_id", "")
            _, error = _request_json("DELETE", f"{MANAGER_SERVICE_URL}/managers/{manager_id}/")

    managers, list_error = _safe_list(f"{MANAGER_SERVICE_URL}/managers/")
    error = error or list_error
    return render(
        request,
        "managers.html",
        {"managers": managers, "error": error, "manager_count": len(managers)},
    )


def view_cart(request: HttpRequest, customer_id: int) -> HttpResponse:
    """Render cart, checkout flow, and downstream order tracking for a customer."""
    error = None
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add-item":
            cart_id = request.POST.get("cart_id", "")
            payload = {
                "cart": _int_value(cart_id),
                "book_id": _int_value(request.POST.get("book_id")),
                "quantity": _int_value(request.POST.get("quantity"), 1),
            }
            _, error = _request_json("POST", f"{CART_SERVICE_URL}/cart-items/", json_data=payload)
        elif action == "update-item":
            item_id = request.POST.get("item_id", "")
            payload = {"quantity": _int_value(request.POST.get("quantity"), 1)}
            _, error = _request_json(
                "PUT",
                f"{CART_SERVICE_URL}/cart-items/{item_id}/",
                json_data=payload,
            )
        elif action == "delete-item":
            item_id = request.POST.get("item_id", "")
            _, error = _request_json("DELETE", f"{CART_SERVICE_URL}/cart-items/{item_id}/")
        elif action == "checkout":
            cart_data, cart_error = _ensure_cart(customer_id)
            books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
            if cart_error or books_error:
                error = cart_error or books_error
            else:
                book_map = _book_lookup(books)
                items = []
                for item in cart_data.get("items", []):
                    book = book_map.get(int(item.get("book_id", 0)))
                    if book is None:
                        continue
                    items.append(
                        {
                            "book_id": int(item["book_id"]),
                            "quantity": int(item["quantity"]),
                            "unit_price": str(book.get("price", "0")),
                        }
                    )
                if not items:
                    error = "Cart is empty. Add books before checkout."
                else:
                    payload = {
                        "customer_id": customer_id,
                        "items": items,
                        "payment_method": request.POST.get("payment_method", "CARD"),
                        "shipping_address": request.POST.get("shipping_address", ""),
                    }
                    _, error = _request_json("POST", f"{ORDER_SERVICE_URL}/orders/", json_data=payload)
                    if error is None:
                        for item in cart_data.get("items", []):
                            _request_json("DELETE", f"{CART_SERVICE_URL}/cart-items/{item['id']}/")
                        return redirect(f"/orders/?customer_id={customer_id}")
        if error is None:
            return redirect(f"/cart/{customer_id}/")

    cart_data, cart_error = _ensure_cart(customer_id)
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    book_map = _book_lookup(books)
    items = cart_data.get("items", [])
    enriched_items = []
    cart_total = 0.0
    for item in items:
        book = book_map.get(int(item.get("book_id", 0)), {})
        line_total = float(book.get("price", 0) or 0) * int(item.get("quantity", 0))
        cart_total += line_total
        enriched_items.append(
            {
                **item,
                "title": book.get("title", f"Book #{item.get('book_id')}"),
                "price": book.get("price", "0"),
                "line_total": f"{line_total:.2f}",
            }
        )

    customer_orders = _attach_workflow(
        sorted(
            _orders_for_customer(orders, customer_id),
            key=lambda item: int(item.get("id", 0)),
            reverse=True,
        )[:5]
    )
    error = error or cart_error or books_error or orders_error

    return render(
        request,
        "cart.html",
        {
            "items": enriched_items,
            "books": books,
            "orders": customer_orders,
            "cart_id": cart_data.get("id", ""),
            "customer_id": customer_id,
            "error": error,
            "item_count": len(items),
            "total_quantity": sum(int(item.get("quantity", 0)) for item in items),
            "cart_total": f"{cart_total:.2f}",
        },
    )


def order_list(request: HttpRequest) -> HttpResponse:
    """Render bookstore checkout history with payment and shipment state."""
    error = None
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    selected_customer_id = _int_value(request.GET.get("customer_id"), _first_id(customers) or 0)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create":
            payload = {
                "customer_id": _int_value(request.POST.get("customer_id")),
                "items": [
                    {
                        "book_id": _int_value(request.POST.get("book_id")),
                        "quantity": _int_value(request.POST.get("quantity"), 1),
                        "unit_price": request.POST.get("unit_price", "0"),
                    }
                ],
                "payment_method": request.POST.get("payment_method", "CARD"),
                "shipping_address": request.POST.get("shipping_address", ""),
            }
            _, error = _request_json("POST", f"{ORDER_SERVICE_URL}/orders/", json_data=payload)
            selected_customer_id = int(payload["customer_id"])
        elif action == "status":
            order_id = request.POST.get("order_id", "")
            payload = {"status": request.POST.get("status", "PENDING")}
            _, error = _request_json(
                "PUT",
                f"{ORDER_SERVICE_URL}/orders/{order_id}/status/",
                json_data=payload,
            )

    orders, list_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    orders = sorted(orders, key=lambda item: int(item.get("id", 0)), reverse=True)
    if selected_customer_id:
        orders = _orders_for_customer(orders, selected_customer_id)
    orders = _attach_workflow(orders[:20])
    selected_customer = next(
        (item for item in customers if int(item.get("id", 0)) == selected_customer_id),
        customers[0] if customers else None,
    )
    error = error or list_error or customers_error or books_error
    return render(
        request,
        "orders.html",
        {
            "orders": orders,
            "customers": customers,
            "books": books,
            "selected_customer": selected_customer,
            "selected_customer_id": selected_customer_id,
            "error": error,
            "order_count": len(orders),
            "confirmed_count": sum(1 for order in orders if order.get("status") == "CONFIRMED"),
        },
    )


def payment_list(request: HttpRequest) -> HttpResponse:
    """Render visible payment workflow for a real order by default."""
    error = None
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    orders = sorted(orders, key=lambda item: int(item.get("id", 0)), reverse=True)
    queried_order_id = request.GET.get("order_id", "")
    if not queried_order_id and orders:
        queried_order_id = str(orders[0]["id"])
    payments: list = []

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "reserve":
            payload = {
                "order_id": _int_value(request.POST.get("order_id")),
                "amount": request.POST.get("amount", "0"),
                "method": request.POST.get("method", "CARD"),
            }
            _, error = _request_json("POST", f"{PAY_SERVICE_URL}/payments/reserve/", json_data=payload)
            queried_order_id = request.POST.get("order_id", "")
        elif action == "confirm":
            payment_id = request.POST.get("payment_id", "")
            _, error = _request_json("POST", f"{PAY_SERVICE_URL}/payments/{payment_id}/confirm/")
            queried_order_id = request.POST.get("order_id", "")
        elif action == "cancel":
            payment_id = request.POST.get("payment_id", "")
            _, error = _request_json("POST", f"{PAY_SERVICE_URL}/payments/{payment_id}/cancel/")
            queried_order_id = request.POST.get("order_id", "")

    selected_order = next(
        (order for order in orders if str(order.get("id")) == str(queried_order_id)),
        orders[0] if orders else None,
    )
    if selected_order and not queried_order_id:
        queried_order_id = str(selected_order["id"])

    if queried_order_id:
        payments, lookup_error = _safe_list(f"{PAY_SERVICE_URL}/payments/{queried_order_id}/")
        error = error or lookup_error

    error = error or orders_error
    return render(
        request,
        "payments.html",
        {
            "payments": payments,
            "orders": orders[:20],
            "selected_order": selected_order,
            "error": error,
            "queried_order_id": queried_order_id,
        },
    )


def shipment_list(request: HttpRequest) -> HttpResponse:
    """Render visible shipment workflow for a real order by default."""
    error = None
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    orders = sorted(orders, key=lambda item: int(item.get("id", 0)), reverse=True)
    queried_order_id = request.GET.get("order_id", "")
    if not queried_order_id and orders:
        queried_order_id = str(orders[0]["id"])
    shipments: list = []

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "reserve":
            payload = {
                "order_id": _int_value(request.POST.get("order_id")),
                "address": request.POST.get("address", ""),
            }
            _, error = _request_json("POST", f"{SHIP_SERVICE_URL}/shipments/reserve/", json_data=payload)
            queried_order_id = request.POST.get("order_id", "")
        elif action == "confirm":
            shipment_id = request.POST.get("shipment_id", "")
            _, error = _request_json("POST", f"{SHIP_SERVICE_URL}/shipments/{shipment_id}/confirm/")
            queried_order_id = request.POST.get("order_id", "")
        elif action == "cancel":
            shipment_id = request.POST.get("shipment_id", "")
            _, error = _request_json("POST", f"{SHIP_SERVICE_URL}/shipments/{shipment_id}/cancel/")
            queried_order_id = request.POST.get("order_id", "")

    selected_order = next(
        (order for order in orders if str(order.get("id")) == str(queried_order_id)),
        orders[0] if orders else None,
    )
    if selected_order and not queried_order_id:
        queried_order_id = str(selected_order["id"])

    if queried_order_id:
        shipments, lookup_error = _safe_list(f"{SHIP_SERVICE_URL}/shipments/{queried_order_id}/")
        error = error or lookup_error

    error = error or orders_error
    return render(
        request,
        "shipments.html",
        {
            "shipments": shipments,
            "orders": orders[:20],
            "selected_order": selected_order,
            "error": error,
            "queried_order_id": queried_order_id,
        },
    )


def review_list(request: HttpRequest) -> HttpResponse:
    """Render review data with a visible default book context."""
    error = None
    by = request.GET.get("by", "book")
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    target_id = request.GET.get("target_id", "")
    if not target_id:
        target_id = str(_first_id(books) if by == "book" else _first_id(customers) or "")
    reviews: list = []

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create":
            payload = {
                "customer_id": _int_value(request.POST.get("customer_id")),
                "book_id": _int_value(request.POST.get("book_id")),
                "rating": _int_value(request.POST.get("rating"), 5),
                "comment": request.POST.get("comment", ""),
            }
            _, error = _request_json("POST", f"{COMMENT_RATE_SERVICE_URL}/reviews/", json_data=payload)
            by = "book"
            target_id = request.POST.get("book_id", "")
        elif action == "delete":
            review_id = request.POST.get("review_id", "")
            _, error = _request_json("DELETE", f"{COMMENT_RATE_SERVICE_URL}/reviews/{review_id}/")
            by = request.POST.get("by", "book")
            target_id = request.POST.get("target_id", "")

    if target_id:
        reviews, lookup_error = _safe_list(f"{COMMENT_RATE_SERVICE_URL}/reviews/{by}/{target_id}/")
        error = error or lookup_error

    target_book = next(
        (book for book in books if str(book.get("id")) == str(target_id)),
        books[0] if by == "book" and books else None,
    )
    target_customer = next(
        (customer for customer in customers if str(customer.get("id")) == str(target_id)),
        customers[0] if by == "customer" and customers else None,
    )
    error = error or customers_error or books_error
    return render(
        request,
        "reviews.html",
        {
            "reviews": reviews,
            "customers": customers,
            "books": books,
            "error": error,
            "by": by,
            "target_id": target_id,
            "target_book": target_book,
            "target_customer": target_customer,
        },
    )


def recommendation_list(request: HttpRequest) -> HttpResponse:
    """Render recommendation lookup for a real customer by default."""
    error = None
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    customer_id = request.GET.get("customer_id", "")
    if not customer_id and customers:
        customer_id = str(customers[0]["id"])

    recommended_ids: list[int] = []
    if customer_id:
        data, lookup_error = _request_json(
            "GET", f"{RECOMMENDER_SERVICE_URL}/recommendations/{customer_id}/"
        )
        error = lookup_error
        if isinstance(data, dict):
            recommended_ids = data.get("recommended_book_ids", [])

    book_map = _book_lookup(books)
    recommended_books = [book_map[book_id] for book_id in recommended_ids if book_id in book_map]
    selected_customer = next(
        (customer for customer in customers if str(customer.get("id")) == str(customer_id)),
        customers[0] if customers else None,
    )
    purchased_book_ids: set[int] = set()
    for order in _orders_for_customer(orders, _int_value(customer_id)):
        for item in order.get("items", []):
            purchased_book_ids.add(int(item.get("book_id", 0)))
    purchased_books = [book_map[book_id] for book_id in purchased_book_ids if book_id in book_map]
    error = error or books_error or customers_error or orders_error
    return render(
        request,
        "recommendations.html",
        {
            "recommended_books": recommended_books,
            "customers": customers,
            "error": error,
            "customer_id": customer_id,
            "selected_customer": selected_customer,
            "purchased_books": purchased_books[:8],
        },
    )
