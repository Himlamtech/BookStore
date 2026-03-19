import os
from collections import Counter, defaultdict
from decimal import Decimal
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
    except requests.HTTPError as exc:
        response = exc.response
        if response is not None:
            try:
                error_payload = response.json()
            except ValueError:
                error_payload = response.text

            if isinstance(error_payload, dict):
                if "error" in error_payload:
                    return None, str(error_payload["error"])
                return None, "; ".join(
                    f"{key}: {value}" for key, value in error_payload.items()
                )
            if isinstance(error_payload, list):
                return None, "; ".join(str(item) for item in error_payload)
            if error_payload:
                return None, str(error_payload)
        return None, str(exc)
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


def _int_value(raw_value: str | None, default: int = 0) -> int:
    """Parse an integer from query string or form data."""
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


def _attach_book_details(orders: list[dict], books: list[dict]) -> list[dict]:
    """Attach title and totals to order items for UI rendering."""
    book_map = _book_lookup(books)
    enriched_orders: list[dict] = []
    for order in orders:
        total_amount = Decimal("0")
        enriched_items: list[dict] = []
        for item in order.get("items", []):
            unit_price = Decimal(str(item.get("unit_price", "0")))
            quantity = int(item.get("quantity", 0))
            line_total = unit_price * quantity
            total_amount += line_total
            book = book_map.get(int(item.get("book_id", 0)), {})
            enriched_items.append(
                {
                    **item,
                    "title": book.get("title", f"Book #{item.get('book_id')}"),
                    "author": book.get("author", "Unknown author"),
                    "line_total": f"{line_total:.2f}",
                }
            )
        enriched_orders.append(
            {
                **order,
                "items": enriched_items,
                "total_amount": f"{total_amount:.2f}",
            }
        )
    return enriched_orders


def _active_customer(request: HttpRequest, customers: list[dict]) -> dict | None:
    """Resolve the active customer from the request."""
    customer_id = _int_value(request.GET.get("customer_id"), _first_id(customers) or 0)
    return next(
        (item for item in customers if int(item.get("id", 0)) == customer_id),
        customers[0] if customers else None,
    )


def _collect_errors(*errors: str | None) -> list[str]:
    """Remove empty error messages and preserve ordering."""
    return [error for error in errors if error is not None]


def _payment_summary(payments: list[dict]) -> dict[str, int]:
    """Count payments by status."""
    return dict(Counter(payment.get("status", "UNKNOWN") for payment in payments))


def _shipment_summary(shipments: list[dict]) -> dict[str, int]:
    """Count shipments by status."""
    return dict(Counter(shipment.get("status", "UNKNOWN") for shipment in shipments))


def _top_books(orders: list[dict], books: list[dict], limit: int = 5) -> list[dict]:
    """Compute top-selling books from order items."""
    quantities: defaultdict[int, int] = defaultdict(int)
    for order in orders:
        for item in order.get("items", []):
            quantities[int(item.get("book_id", 0))] += int(item.get("quantity", 0))

    book_map = _book_lookup(books)
    ranking = sorted(quantities.items(), key=lambda item: item[1], reverse=True)[:limit]
    return [
        {
            "book_id": book_id,
            "title": book_map.get(book_id, {}).get("title", f"Book #{book_id}"),
            "quantity": quantity,
        }
        for book_id, quantity in ranking
    ]


def home(request: HttpRequest) -> HttpResponse:
    """Render the global landing page for all actors."""
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    payments, payments_error = _safe_list(f"{PAY_SERVICE_URL}/payments/")
    shipments, shipments_error = _safe_list(f"{SHIP_SERVICE_URL}/shipments/")
    staff_members, staff_error = _safe_list(f"{STAFF_SERVICE_URL}/staff/")
    managers, manager_error = _safe_list(f"{MANAGER_SERVICE_URL}/managers/")
    categories, categories_error = _safe_list(f"{CATALOG_SERVICE_URL}/categories/")

    recent_orders = _attach_book_details(_attach_workflow(orders[:5]), books)
    notices = _collect_errors(
        books_error,
        customers_error,
        orders_error,
        payments_error,
        shipments_error,
        staff_error,
        manager_error,
        categories_error,
    )
    payment_summary = _payment_summary(payments)
    shipment_summary = _shipment_summary(shipments)

    return render(
        request,
        "home.html",
        {
            "actor": "home",
            "book_count": len(books),
            "category_count": len(categories),
            "customer_count": len(customers),
            "order_count": len(orders),
            "staff_count": len(staff_members),
            "manager_count": len(managers),
            "reserved_payments": payment_summary.get("RESERVED", 0),
            "confirmed_payments": payment_summary.get("CONFIRMED", 0)
            + payment_summary.get("COMPLETED", 0),
            "pending_shipments": shipment_summary.get("PENDING", 0)
            + shipment_summary.get("PROCESSING", 0),
            "delivered_shipments": shipment_summary.get("DELIVERED", 0),
            "recent_orders": recent_orders,
            "notices": notices,
        },
    )


def customer_register(request: HttpRequest) -> HttpResponse:
    """Render customer registration flow."""
    error = None
    if request.method == "POST":
        payload = {
            "name": request.POST.get("name", ""),
            "email": request.POST.get("email", ""),
        }
        created_customer, error = _request_json(
            "POST",
            f"{CUSTOMER_SERVICE_URL}/customers/",
            json_data=payload,
        )
        if error is None and isinstance(created_customer, dict):
            return redirect(f"/customer/?customer_id={created_customer['id']}")

    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    return render(
        request,
        "register.html",
        {
            "actor": "customer",
            "error": error or customers_error,
            "customers": customers[:8],
        },
    )


def customer_dashboard(request: HttpRequest) -> HttpResponse:
    """Render customer-focused dashboard and next actions."""
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    active_customer = _active_customer(request, customers)
    active_customer_id = int(active_customer.get("id", 0)) if active_customer else 0
    cart_data, cart_error = _ensure_cart(active_customer_id) if active_customer_id else ({}, None)
    reco_data, reco_error = _request_json(
        "GET", f"{RECOMMENDER_SERVICE_URL}/recommendations/{active_customer_id}/"
    )

    customer_orders = _attach_book_details(
        _attach_workflow(
            sorted(
                _orders_for_customer(orders, active_customer_id),
                key=lambda item: int(item.get("id", 0)),
                reverse=True,
            )[:4]
        ),
        books,
    )
    book_map = _book_lookup(books)
    recommended_ids = reco_data.get("recommended_book_ids", []) if isinstance(reco_data, dict) else []
    recommended_books = [book_map[book_id] for book_id in recommended_ids[:4] if book_id in book_map]

    notices = _collect_errors(customers_error, books_error, orders_error, cart_error, reco_error)
    return render(
        request,
        "customer_dashboard.html",
        {
            "actor": "customer",
            "customers": customers,
            "active_customer": active_customer,
            "cart_item_count": len(cart_data.get("items", [])),
            "book_count": len(books),
            "latest_orders": customer_orders,
            "recommended_books": recommended_books,
            "featured_books": books[:6],
            "notices": notices,
        },
    )


def staff_dashboard(request: HttpRequest) -> HttpResponse:
    """Render staff operations dashboard."""
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    categories, categories_error = _safe_list(f"{CATALOG_SERVICE_URL}/categories/")
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    payments, payments_error = _safe_list(f"{PAY_SERVICE_URL}/payments/")
    shipments, shipments_error = _safe_list(f"{SHIP_SERVICE_URL}/shipments/")
    order_cards = _attach_book_details(_attach_workflow(orders[:6]), books)
    notices = _collect_errors(
        books_error,
        categories_error,
        customers_error,
        orders_error,
        payments_error,
        shipments_error,
    )
    payment_summary = _payment_summary(payments)
    shipment_summary = _shipment_summary(shipments)

    return render(
        request,
        "staff_dashboard.html",
        {
            "actor": "staff",
            "book_count": len(books),
            "category_count": len(categories),
            "customer_count": len(customers),
            "order_count": len(orders),
            "reserved_payments": payment_summary.get("RESERVED", 0),
            "pending_shipments": shipment_summary.get("PENDING", 0)
            + shipment_summary.get("PROCESSING", 0),
            "recent_orders": order_cards,
            "notices": notices,
        },
    )


def manager_dashboard(request: HttpRequest) -> HttpResponse:
    """Render manager KPI dashboard."""
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    payments, payments_error = _safe_list(f"{PAY_SERVICE_URL}/payments/")
    staff_members, staff_error = _safe_list(f"{STAFF_SERVICE_URL}/staff/")
    payment_summary = _payment_summary(payments)
    confirmed_revenue = sum(
        Decimal(str(payment.get("amount", "0")))
        for payment in payments
        if payment.get("status") in {"CONFIRMED", "COMPLETED"}
    )
    notices = _collect_errors(books_error, customers_error, orders_error, payments_error, staff_error)

    return render(
        request,
        "manager_dashboard.html",
        {
            "actor": "manager",
            "book_count": len(books),
            "customer_count": len(customers),
            "order_count": len(orders),
            "staff_count": len(staff_members),
            "confirmed_revenue": f"{confirmed_revenue:.2f}",
            "pending_orders": sum(1 for order in orders if order.get("status") == "PENDING"),
            "pending_payments": payment_summary.get("RESERVED", 0),
            "top_books": _top_books(orders, books),
            "notices": notices,
        },
    )


def book_list(request: HttpRequest) -> HttpResponse:
    """Render customer storefront page."""
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    active_customer = _active_customer(request, customers)
    active_customer_id = int(active_customer.get("id", 0)) if active_customer else 0
    query = request.GET.get("q", "")
    category_id = request.GET.get("category_id", "")
    stock_filter = request.GET.get("stock", "")
    sort = request.GET.get("sort", "newest")
    error = None

    if request.method == "POST" and request.POST.get("action") == "add-to-cart":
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
    reviews, reviews_error = _safe_list(f"{COMMENT_RATE_SERVICE_URL}/reviews/")
    cart_data, cart_error = _ensure_cart(active_customer_id) if active_customer_id else ({}, None)
    ratings: defaultdict[int, list[int]] = defaultdict(list)
    for review in reviews:
        ratings[int(review.get("book_id", 0))].append(int(review.get("rating", 0)))

    enriched_books = []
    for book in books:
        score_list = ratings.get(int(book.get("id", 0)), [])
        enriched_books.append(
            {
                **book,
                "avg_rating": f"{(sum(score_list) / len(score_list)):.1f}" if score_list else "N/A",
                "review_count": len(score_list),
            }
        )

    return render(
        request,
        "books.html",
        {
            "actor": "customer",
            "books": enriched_books,
            "categories": categories,
            "customers": customers,
            "active_customer": active_customer,
            "cart_item_count": len(cart_data.get("items", [])),
            "error": error or list_error or categories_error or customers_error or cart_error or reviews_error,
            "book_count": len(enriched_books),
            "query": query,
            "selected_category_id": category_id,
            "selected_stock": stock_filter,
            "selected_sort": sort,
        },
    )


def book_detail(request: HttpRequest, book_id: int) -> HttpResponse:
    """Render a single book with cart and review actions."""
    error = None
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    active_customer = _active_customer(request, customers)
    active_customer_id = int(active_customer.get("id", 0)) if active_customer else 0

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add-to-cart":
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
        elif action == "create-review":
            payload = {
                "customer_id": active_customer_id,
                "book_id": book_id,
                "rating": _int_value(request.POST.get("rating"), 5),
                "comment": request.POST.get("comment", ""),
            }
            _, error = _request_json(
                "POST",
                f"{COMMENT_RATE_SERVICE_URL}/reviews/create/",
                json_data=payload,
            )
        elif action == "delete-review":
            review_id = request.POST.get("review_id", "")
            _, error = _request_json("DELETE", f"{COMMENT_RATE_SERVICE_URL}/reviews/{review_id}/")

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

    return render(
        request,
        "book_detail.html",
        {
            "actor": "customer",
            "book": book,
            "category": category,
            "reviews": reviews,
            "related_books": related_books,
            "active_customer": active_customer,
            "cart_item_count": len(cart_data.get("items", [])),
            "average_rating": f"{average_rating:.1f}" if reviews else "N/A",
            "review_count": len(reviews),
            "error": error or book_error or customers_error or categories_error or reviews_error or all_books_error or cart_error,
        },
    )


def view_cart(request: HttpRequest, customer_id: int) -> HttpResponse:
    """Render cart and checkout flow for a customer."""
    error = None
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add-item":
            payload = {
                "cart": _int_value(request.POST.get("cart_id")),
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
                    created_order, error = _request_json(
                        "POST",
                        f"{ORDER_SERVICE_URL}/orders/",
                        json_data=payload,
                    )
                    if error is None and isinstance(created_order, dict):
                        for item in cart_data.get("items", []):
                            _request_json("DELETE", f"{CART_SERVICE_URL}/cart-items/{item['id']}/")
                        return redirect(
                            f"/orders/{created_order['id']}/?customer_id={customer_id}"
                        )
        if error is None:
            return redirect(f"/cart/{customer_id}/")

    cart_data, cart_error = _ensure_cart(customer_id)
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    book_map = _book_lookup(books)
    items = cart_data.get("items", [])
    enriched_items = []
    cart_total = Decimal("0")
    for item in items:
        book = book_map.get(int(item.get("book_id", 0)), {})
        line_total = Decimal(str(book.get("price", 0) or 0)) * int(item.get("quantity", 0))
        cart_total += line_total
        enriched_items.append(
            {
                **item,
                "title": book.get("title", f"Book #{item.get('book_id')}"),
                "price": book.get("price", "0"),
                "line_total": f"{line_total:.2f}",
            }
        )

    customer_orders = _attach_book_details(
        _attach_workflow(
            sorted(
                _orders_for_customer(orders, customer_id),
                key=lambda item: int(item.get("id", 0)),
                reverse=True,
            )[:5]
        ),
        books,
    )
    return render(
        request,
        "cart.html",
        {
            "actor": "customer",
            "items": enriched_items,
            "books": books,
            "orders": customer_orders,
            "cart_id": cart_data.get("id", ""),
            "customer_id": customer_id,
            "error": error or cart_error or books_error or orders_error,
            "item_count": len(items),
            "total_quantity": sum(int(item.get("quantity", 0)) for item in items),
            "cart_total": f"{cart_total:.2f}",
        },
    )


def order_list(request: HttpRequest) -> HttpResponse:
    """Render customer order history page."""
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    active_customer = _active_customer(request, customers)
    active_customer_id = int(active_customer.get("id", 0)) if active_customer else 0
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    customer_orders = _attach_book_details(
        _attach_workflow(
            sorted(
                _orders_for_customer(orders, active_customer_id),
                key=lambda item: int(item.get("id", 0)),
                reverse=True,
            )
        ),
        books,
    )

    return render(
        request,
        "orders.html",
        {
            "actor": "customer",
            "orders": customer_orders,
            "customers": customers,
            "active_customer": active_customer,
            "error": customers_error or books_error or orders_error,
        },
    )


def order_detail(request: HttpRequest, order_id: int) -> HttpResponse:
    """Render detailed lifecycle page for one order."""
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    order, order_error = _safe_object(f"{ORDER_SERVICE_URL}/orders/{order_id}/")
    payments, payments_error = _safe_list(f"{PAY_SERVICE_URL}/payments/{order_id}/")
    shipments, shipments_error = _safe_list(f"{SHIP_SERVICE_URL}/shipments/{order_id}/")
    active_customer = _active_customer(request, customers)
    book_map = _book_lookup(books)
    total_amount = Decimal("0")
    items = []
    for item in order.get("items", []):
        unit_price = Decimal(str(item.get("unit_price", "0")))
        quantity = int(item.get("quantity", 0))
        line_total = unit_price * quantity
        total_amount += line_total
        book = book_map.get(int(item.get("book_id", 0)), {})
        items.append(
            {
                **item,
                "title": book.get("title", f"Book #{item.get('book_id')}"),
                "author": book.get("author", "Unknown author"),
                "line_total": f"{line_total:.2f}",
            }
        )

    return render(
        request,
        "order_detail.html",
        {
            "actor": "customer",
            "order": order,
            "items": items,
            "payments": payments,
            "shipments": shipments,
            "active_customer": active_customer,
            "total_amount": f"{total_amount:.2f}",
            "error": order_error or payments_error or shipments_error or customers_error or books_error,
        },
    )


def staff_book_list(request: HttpRequest) -> HttpResponse:
    """Render staff book management page."""
    error = None
    if request.method == "POST":
        action = request.POST.get("action")
        payload = {
            "title": request.POST.get("title", ""),
            "author": request.POST.get("author", ""),
            "price": request.POST.get("price", "0"),
            "stock": _int_value(request.POST.get("stock")),
            "catalog_id": _int_value(request.POST.get("catalog_id"), 1),
        }
        if action == "create":
            _, error = _request_json("POST", f"{BOOK_SERVICE_URL}/books/", json_data=payload)
        elif action == "update":
            book_id = request.POST.get("book_id", "")
            _, error = _request_json("PUT", f"{BOOK_SERVICE_URL}/books/{book_id}/", json_data=payload)
        elif action == "delete":
            book_id = request.POST.get("book_id", "")
            _, error = _request_json("DELETE", f"{BOOK_SERVICE_URL}/books/{book_id}/")
        if error is None:
            return redirect("/staff/books/")

    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    categories, categories_error = _safe_list(f"{CATALOG_SERVICE_URL}/categories/")
    return render(
        request,
        "staff_books.html",
        {
            "actor": "staff",
            "books": books,
            "categories": categories,
            "error": error or books_error or categories_error,
        },
    )


def category_list(request: HttpRequest) -> HttpResponse:
    """Render staff category management page."""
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
        if error is None:
            return redirect("/staff/categories/")

    categories, categories_error = _safe_list(f"{CATALOG_SERVICE_URL}/categories/")
    return render(
        request,
        "categories.html",
        {
            "actor": "staff",
            "categories": categories,
            "error": error or categories_error,
        },
    )


def customer_list(request: HttpRequest) -> HttpResponse:
    """Render staff customer page."""
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    customers_with_stats = []
    for customer in customers:
        customer_orders = _orders_for_customer(orders, int(customer.get("id", 0)))
        total_spent = Decimal("0")
        for order in customer_orders:
            for item in order.get("items", []):
                total_spent += Decimal(str(item.get("unit_price", "0"))) * int(item.get("quantity", 0))
        customers_with_stats.append(
            {
                **customer,
                "order_count": len(customer_orders),
                "total_spent": f"{total_spent:.2f}",
            }
        )

    return render(
        request,
        "customers.html",
        {
            "actor": "staff",
            "customers": customers_with_stats,
            "error": customers_error or orders_error,
        },
    )


def staff_order_list(request: HttpRequest) -> HttpResponse:
    """Render staff order management page."""
    error = None
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "status":
            order_id = request.POST.get("order_id", "")
            payload = {"status": request.POST.get("status", "PENDING")}
            _, error = _request_json(
                "PUT",
                f"{ORDER_SERVICE_URL}/orders/{order_id}/status/",
                json_data=payload,
            )
        if error is None:
            return redirect("/staff/orders/")

    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    orders = _attach_book_details(
        _attach_workflow(sorted(orders, key=lambda item: int(item["id"]), reverse=True)),
        books,
    )
    return render(
        request,
        "staff_orders.html",
        {
            "actor": "staff",
            "orders": orders,
            "error": error or orders_error or books_error,
        },
    )


def _payment_page(request: HttpRequest, actor: str) -> HttpResponse:
    """Render payment workflow page for staff or manager."""
    error = None
    status_filter = request.GET.get("status", "")
    url = f"{PAY_SERVICE_URL}/payments/"
    if status_filter:
        url = f"{url}?{urlencode({'status': status_filter})}"

    if request.method == "POST":
        action = request.POST.get("action")
        payment_id = request.POST.get("payment_id", "")
        if action == "confirm":
            _, error = _request_json("POST", f"{PAY_SERVICE_URL}/payments/{payment_id}/confirm/")
        elif action == "complete":
            _, error = _request_json("POST", f"{PAY_SERVICE_URL}/payments/{payment_id}/complete/")
        elif action == "cancel":
            _, error = _request_json("POST", f"{PAY_SERVICE_URL}/payments/{payment_id}/cancel/")
        if error is None:
            target = "/manager/payments/" if actor == "manager" else "/staff/payments/"
            if status_filter:
                target = f"{target}?{urlencode({'status': status_filter})}"
            return redirect(target)

    payments, payments_error = _safe_list(url)
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    order_map = {int(order["id"]): order for order in orders if "id" in order}
    enriched_payments = []
    for payment in payments:
        order = order_map.get(int(payment.get("order_id", 0)), {})
        enriched_payments.append({**payment, "customer_id": order.get("customer_id", "-")})

    return render(
        request,
        "payments.html",
        {
            "actor": actor,
            "payments": enriched_payments,
            "selected_status": status_filter,
            "error": error or payments_error or orders_error,
        },
    )


def staff_payment_list(request: HttpRequest) -> HttpResponse:
    """Render staff payment view."""
    return _payment_page(request, "staff")


def manager_payment_list(request: HttpRequest) -> HttpResponse:
    """Render manager payment view."""
    return _payment_page(request, "manager")


def shipment_list(request: HttpRequest) -> HttpResponse:
    """Render staff shipment workflow page."""
    error = None
    status_filter = request.GET.get("status", "")
    url = f"{SHIP_SERVICE_URL}/shipments/"
    if status_filter:
        url = f"{url}?{urlencode({'status': status_filter})}"

    if request.method == "POST":
        action = request.POST.get("action")
        shipment_id = request.POST.get("shipment_id", "")
        if action == "status":
            payload = {"status": request.POST.get("status", "PENDING")}
            _, error = _request_json(
                "PUT",
                f"{SHIP_SERVICE_URL}/shipments/{shipment_id}/status/",
                json_data=payload,
            )
        elif action == "cancel":
            _, error = _request_json("POST", f"{SHIP_SERVICE_URL}/shipments/{shipment_id}/cancel/")
        if error is None:
            target = "/staff/shipments/"
            if status_filter:
                target = f"{target}?{urlencode({'status': status_filter})}"
            return redirect(target)

    shipments, shipments_error = _safe_list(url)
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    order_map = {int(order["id"]): order for order in orders if "id" in order}
    enriched_shipments = []
    for shipment in shipments:
        order = order_map.get(int(shipment.get("order_id", 0)), {})
        enriched_shipments.append({**shipment, "customer_id": order.get("customer_id", "-")})

    return render(
        request,
        "shipments.html",
        {
            "actor": "staff",
            "shipments": enriched_shipments,
            "selected_status": status_filter,
            "error": error or shipments_error or orders_error,
        },
    )


def review_list(request: HttpRequest) -> HttpResponse:
    """Render customer review center."""
    error = None
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    active_customer = _active_customer(request, customers)
    active_customer_id = int(active_customer.get("id", 0)) if active_customer else 0

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create":
            payload = {
                "customer_id": active_customer_id,
                "book_id": _int_value(request.POST.get("book_id")),
                "rating": _int_value(request.POST.get("rating"), 5),
                "comment": request.POST.get("comment", ""),
            }
            _, error = _request_json(
                "POST",
                f"{COMMENT_RATE_SERVICE_URL}/reviews/create/",
                json_data=payload,
            )
        elif action == "delete":
            review_id = request.POST.get("review_id", "")
            _, error = _request_json("DELETE", f"{COMMENT_RATE_SERVICE_URL}/reviews/{review_id}/")
        if error is None:
            return redirect(f"/reviews/?customer_id={active_customer_id}")

    reviews, reviews_error = _safe_list(f"{COMMENT_RATE_SERVICE_URL}/reviews/?customer_id={active_customer_id}")
    return render(
        request,
        "reviews.html",
        {
            "actor": "customer",
            "reviews": reviews,
            "customers": customers,
            "books": books,
            "active_customer": active_customer,
            "error": error or customers_error or books_error or reviews_error,
        },
    )


def recommendation_list(request: HttpRequest) -> HttpResponse:
    """Render customer recommendation page."""
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    active_customer = _active_customer(request, customers)
    active_customer_id = int(active_customer.get("id", 0)) if active_customer else 0

    recommended_ids: list[int] = []
    data, lookup_error = _request_json(
        "GET", f"{RECOMMENDER_SERVICE_URL}/recommendations/{active_customer_id}/"
    )
    if isinstance(data, dict):
        recommended_ids = data.get("recommended_book_ids", [])

    book_map = _book_lookup(books)
    recommended_books = [book_map[book_id] for book_id in recommended_ids if book_id in book_map]
    purchased_book_ids: set[int] = set()
    for order in _orders_for_customer(orders, active_customer_id):
        for item in order.get("items", []):
            purchased_book_ids.add(int(item.get("book_id", 0)))
    purchased_books = [book_map[book_id] for book_id in purchased_book_ids if book_id in book_map]

    return render(
        request,
        "recommendations.html",
        {
            "actor": "customer",
            "recommended_books": recommended_books,
            "customers": customers,
            "active_customer": active_customer,
            "purchased_books": purchased_books,
            "error": customers_error or books_error or orders_error or lookup_error,
        },
    )


def staff_list(request: HttpRequest) -> HttpResponse:
    """Render manager staff management page."""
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
        if error is None:
            return redirect("/manager/staff/")

    staff_members, staff_error = _safe_list(f"{STAFF_SERVICE_URL}/staff/")
    return render(
        request,
        "staff.html",
        {
            "actor": "manager",
            "staff_members": staff_members,
            "error": error or staff_error,
        },
    )


def manager_list(request: HttpRequest) -> HttpResponse:
    """Render manager directory page."""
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
        if error is None:
            return redirect("/managers/")

    managers, manager_error = _safe_list(f"{MANAGER_SERVICE_URL}/managers/")
    return render(
        request,
        "managers.html",
        {
            "actor": "manager",
            "managers": managers,
            "error": error or manager_error,
        },
    )
