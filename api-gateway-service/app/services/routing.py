from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class RouteConfig:
    """Configuration for one proxied route prefix."""

    public: bool
    requires_admin: bool
    service_name: str
    upstream_base_url: str
    upstream_prefix: str
    incoming_prefix: str
    health_probe_path: str
    healthy_status_codes: tuple[int, ...]
    methods: tuple[str, ...] | None = None


ROUTE_CONFIGS: tuple[RouteConfig, ...] = (
    RouteConfig(
        public=True,
        requires_admin=False,
        service_name="auth-service",
        upstream_base_url=os.environ.get("AUTH_SERVICE_URL", "http://auth-service:8000"),
        upstream_prefix="auth/",
        incoming_prefix="auth/",
        health_probe_path="auth/login/",
        healthy_status_codes=(400, 405),
    ),
    RouteConfig(
        public=True,
        requires_admin=False,
        service_name="book-service",
        upstream_base_url=os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000"),
        upstream_prefix="books/",
        incoming_prefix="books/",
        health_probe_path="books/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        public=True,
        requires_admin=False,
        service_name="catalog-service",
        upstream_base_url=os.environ.get("CATALOG_SERVICE_URL", "http://catalog-service:8000"),
        upstream_prefix="categories/",
        incoming_prefix="catalog/",
        health_probe_path="categories/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        public=False,
        requires_admin=False,
        service_name="customer-service",
        upstream_base_url=os.environ.get(
            "CUSTOMER_SERVICE_URL",
            "http://customer-service:8000",
        ),
        upstream_prefix="customers/",
        incoming_prefix="customers/",
        health_probe_path="customers/",
        healthy_status_codes=(401, 403),
    ),
    RouteConfig(
        public=False,
        requires_admin=False,
        service_name="cart-service",
        upstream_base_url=os.environ.get("CART_SERVICE_URL", "http://cart-service:8000"),
        upstream_prefix="cart-items/",
        incoming_prefix="carts/items/",
        health_probe_path="carts/",
        healthy_status_codes=(401, 403, 400),
    ),
    RouteConfig(
        public=False,
        requires_admin=False,
        service_name="cart-service",
        upstream_base_url=os.environ.get("CART_SERVICE_URL", "http://cart-service:8000"),
        upstream_prefix="carts/",
        incoming_prefix="carts/",
        health_probe_path="carts/",
        healthy_status_codes=(401, 403, 400),
    ),
    RouteConfig(
        public=False,
        requires_admin=False,
        service_name="order-service",
        upstream_base_url=os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000"),
        upstream_prefix="orders/",
        incoming_prefix="orders/",
        health_probe_path="orders/",
        healthy_status_codes=(401,),
    ),
    RouteConfig(
        public=False,
        requires_admin=False,
        service_name="pay-service",
        upstream_base_url=os.environ.get("PAY_SERVICE_URL", "http://pay-service:8000"),
        upstream_prefix="payments/",
        incoming_prefix="payments/",
        health_probe_path="payments/",
        healthy_status_codes=(401,),
    ),
    RouteConfig(
        public=False,
        requires_admin=False,
        service_name="ship-service",
        upstream_base_url=os.environ.get("SHIP_SERVICE_URL", "http://ship-service:8000"),
        upstream_prefix="shipments/",
        incoming_prefix="shipments/",
        health_probe_path="shipments/",
        healthy_status_codes=(401,),
    ),
    RouteConfig(
        methods=("GET",),
        public=True,
        requires_admin=False,
        service_name="comment-rate-service",
        upstream_base_url=os.environ.get(
            "COMMENT_RATE_SERVICE_URL",
            "http://comment-rate-service:8000",
        ),
        upstream_prefix="reviews/",
        incoming_prefix="reviews/",
        health_probe_path="reviews/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        public=True,
        requires_admin=False,
        service_name="comment-rate-service",
        upstream_base_url=os.environ.get(
            "COMMENT_RATE_SERVICE_URL",
            "http://comment-rate-service:8000",
        ),
        upstream_prefix="reviews/book/",
        incoming_prefix="reviews/book/",
        health_probe_path="reviews/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        methods=("POST",),
        public=False,
        requires_admin=False,
        service_name="comment-rate-service",
        upstream_base_url=os.environ.get(
            "COMMENT_RATE_SERVICE_URL",
            "http://comment-rate-service:8000",
        ),
        upstream_prefix="reviews/create/",
        incoming_prefix="reviews/create/",
        health_probe_path="reviews/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        methods=("GET",),
        public=False,
        requires_admin=False,
        service_name="comment-rate-service",
        upstream_base_url=os.environ.get(
            "COMMENT_RATE_SERVICE_URL",
            "http://comment-rate-service:8000",
        ),
        upstream_prefix="reviews/customer/",
        incoming_prefix="reviews/customer/",
        health_probe_path="reviews/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        methods=("DELETE",),
        public=False,
        requires_admin=False,
        service_name="comment-rate-service",
        upstream_base_url=os.environ.get(
            "COMMENT_RATE_SERVICE_URL",
            "http://comment-rate-service:8000",
        ),
        upstream_prefix="reviews/",
        incoming_prefix="reviews/",
        health_probe_path="reviews/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        methods=("GET",),
        public=True,
        requires_admin=False,
        service_name="recommender-ai-service",
        upstream_base_url=os.environ.get(
            "RECOMMENDER_AI_SERVICE_URL",
            "http://recommender-ai-service:8000",
        ),
        upstream_prefix="rag/status/",
        incoming_prefix="ai/status/",
        health_probe_path="rag/status/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        public=False,
        requires_admin=False,
        service_name="recommender-ai-service",
        upstream_base_url=os.environ.get(
            "RECOMMENDER_AI_SERVICE_URL",
            "http://recommender-ai-service:8000",
        ),
        upstream_prefix="recommendations/",
        incoming_prefix="recommendations/",
        health_probe_path="rag/status/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        public=False,
        requires_admin=False,
        service_name="recommender-ai-service",
        upstream_base_url=os.environ.get(
            "RECOMMENDER_AI_SERVICE_URL",
            "http://recommender-ai-service:8000",
        ),
        upstream_prefix="rag/",
        incoming_prefix="ai/",
        health_probe_path="rag/status/",
        healthy_status_codes=(200,),
    ),
    RouteConfig(
        public=False,
        requires_admin=True,
        service_name="staff-service",
        upstream_base_url=os.environ.get("STAFF_SERVICE_URL", "http://staff-service:8000"),
        upstream_prefix="staff/",
        incoming_prefix="staff/",
        health_probe_path="staff/",
        healthy_status_codes=(401, 403),
    ),
    RouteConfig(
        public=False,
        requires_admin=True,
        service_name="manager-service",
        upstream_base_url=os.environ.get("MANAGER_SERVICE_URL", "http://manager-service:8000"),
        upstream_prefix="reports/",
        incoming_prefix="managers/reports/",
        health_probe_path="managers/",
        healthy_status_codes=(401, 403),
    ),
    RouteConfig(
        public=False,
        requires_admin=True,
        service_name="manager-service",
        upstream_base_url=os.environ.get("MANAGER_SERVICE_URL", "http://manager-service:8000"),
        upstream_prefix="managers/",
        incoming_prefix="managers/",
        health_probe_path="managers/",
        healthy_status_codes=(401, 403),
    ),
)


def resolve_route(path_value: str, method: str) -> tuple[RouteConfig | None, str]:
    """Resolve an incoming gateway path to an upstream route."""
    normalized_path = path_value.lstrip("/")
    normalized_method = method.upper()
    best_route: RouteConfig | None = None

    for route in ROUTE_CONFIGS:
        if not normalized_path.startswith(route.incoming_prefix):
            continue
        if route.methods is not None and normalized_method not in route.methods:
            continue

        if best_route is None:
            best_route = route
            continue

        current_prefix_length = len(route.incoming_prefix)
        best_prefix_length = len(best_route.incoming_prefix)
        if current_prefix_length > best_prefix_length:
            best_route = route
            continue
        if current_prefix_length == best_prefix_length:
            current_method_specificity = 1 if route.methods is not None else 0
            best_method_specificity = 1 if best_route.methods is not None else 0
            if current_method_specificity > best_method_specificity:
                best_route = route

    if best_route is None:
        return None, normalized_path

    suffix = normalized_path[len(best_route.incoming_prefix) :]
    upstream_path = f"{best_route.upstream_prefix}{suffix}"
    return best_route, upstream_path
