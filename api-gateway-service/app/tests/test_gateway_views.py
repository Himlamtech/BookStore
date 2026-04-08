from __future__ import annotations

from unittest.mock import Mock, patch

import requests
from django.test import Client, TestCase


class GatewayViewTests(TestCase):
    """Gateway proxy and policy tests."""

    def setUp(self) -> None:
        self.client = Client()

    def test_get_health_returns_ok(self) -> None:
        response = self.client.get("/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["ok"], True)
        self.assertIn("X-Correlation-Id", response.headers)

    @patch("app.views.requests.get")
    def test_get_upstreams_health_when_probe_statuses_match_returns_ok(
        self,
        mock_requests_get: Mock,
    ) -> None:
        def response_for_url(url: str, timeout: int) -> Mock:
            response = Mock()
            if url.endswith("/auth/login/"):
                response.status_code = 405
            elif url.endswith("/books/"):
                response.status_code = 200
            elif url.endswith("/categories/"):
                response.status_code = 200
            elif url.endswith("/customers/"):
                response.status_code = 403
            elif url.endswith("/carts/"):
                response.status_code = 401
            elif url.endswith("/orders/"):
                response.status_code = 401
            elif url.endswith("/payments/"):
                response.status_code = 401
            elif url.endswith("/shipments/"):
                response.status_code = 401
            elif url.endswith("/reviews/"):
                response.status_code = 200
            elif url.endswith("/rag/status/"):
                response.status_code = 200
            elif url.endswith("/staff/"):
                response.status_code = 403
            elif url.endswith("/managers/"):
                response.status_code = 403
            else:
                response.status_code = 404
            return response

        mock_requests_get.side_effect = response_for_url

        response = self.client.get("/health/upstreams/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["ok"], True)
        upstreams = response.json()["upstreams"]
        self.assertTrue(any(item["service"] == "auth-service" for item in upstreams))
        self.assertTrue(all("probe_path" in item for item in upstreams))

    @patch("app.views.requests.get")
    def test_get_upstreams_health_when_probe_request_fails_marks_service_unhealthy(
        self,
        mock_requests_get: Mock,
    ) -> None:
        def response_for_url(url: str, timeout: int) -> Mock:
            if url.endswith("/orders/"):
                raise requests.RequestException("order down")
            response = Mock()
            if url.endswith("/auth/login/"):
                response.status_code = 405
            elif url.endswith("/books/"):
                response.status_code = 200
            elif url.endswith("/categories/"):
                response.status_code = 200
            elif url.endswith("/customers/"):
                response.status_code = 403
            elif url.endswith("/carts/"):
                response.status_code = 401
            elif url.endswith("/payments/"):
                response.status_code = 401
            elif url.endswith("/shipments/"):
                response.status_code = 401
            elif url.endswith("/reviews/"):
                response.status_code = 200
            elif url.endswith("/rag/status/"):
                response.status_code = 200
            elif url.endswith("/staff/"):
                response.status_code = 403
            elif url.endswith("/managers/"):
                response.status_code = 403
            else:
                response.status_code = 404
            return response

        mock_requests_get.side_effect = response_for_url

        response = self.client.get("/health/upstreams/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["ok"], False)
        order_entry = next(
            item for item in response.json()["upstreams"] if item["service"] == "order-service"
        )
        self.assertEqual(order_entry["status_code"], 502)
        self.assertEqual(order_entry["probe_path"], "orders/")

    @patch("app.views.send_request")
    def test_get_public_books_route_forwards_to_downstream(
        self,
        mock_send_request: Mock,
    ) -> None:
        mock_send_request.return_value = Mock(
            status_code=200,
            payload=[{"id": 1, "title": "Clean Code"}],
            headers={},
            content_type="application/json",
        )

        response = self.client.get("/books/?q=clean")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["title"], "Clean Code")
        self.assertEqual(mock_send_request.call_args.kwargs["url"], "http://book-service:8000/books/")
        self.assertEqual(mock_send_request.call_args.kwargs["params"], {"q": "clean"})

    @patch("app.views.send_request")
    def test_get_reviews_route_without_token_forwards_to_public_review_listing(
        self,
        mock_send_request: Mock,
    ) -> None:
        mock_send_request.return_value = Mock(
            status_code=200,
            payload=[{"id": 4, "book_id": 1, "rating": 5}],
            headers={},
            content_type="application/json",
        )

        response = self.client.get("/reviews/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["rating"], 5)
        self.assertEqual(
            mock_send_request.call_args.kwargs["url"],
            "http://comment-rate-service:8000/reviews/",
        )

    @patch("app.views.send_request")
    def test_get_ai_status_without_token_forwards_to_public_status_endpoint(
        self,
        mock_send_request: Mock,
    ) -> None:
        mock_send_request.return_value = Mock(
            status_code=200,
            payload={"ok": True, "vector_index_ready": True, "recommendation_cache_count": 0},
            headers={},
            content_type="application/json",
        )

        response = self.client.get("/ai/status/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["ok"], True)
        self.assertEqual(
            mock_send_request.call_args.kwargs["url"],
            "http://recommender-ai-service:8000/rag/status/",
        )

    def test_get_customer_reviews_route_without_token_returns_unauthorized(self) -> None:
        response = self.client.get("/reviews/customer/7/")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["error"]["code"], "AUTH_FAILED")

    @patch("app.views.send_request")
    @patch("app.views.resolve_account")
    def test_post_cart_items_route_forwards_to_cart_item_downstream(
        self,
        mock_resolve_account: Mock,
        mock_send_request: Mock,
    ) -> None:
        mock_resolve_account.return_value = Mock(
            account={"id": 1, "role": "CUSTOMER", "permissions": ["manage_cart"]},
            status_code=None,
            error_message=None,
        )
        mock_send_request.return_value = Mock(
            status_code=201,
            payload={"id": 9},
            headers={},
            content_type="application/json",
        )

        response = self.client.post(
            "/carts/items/",
            data={"cart": 3, "book_id": 1, "quantity": 1},
            content_type="application/json",
            HTTP_AUTHORIZATION="Bearer token",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            mock_send_request.call_args.kwargs["url"],
            "http://cart-service:8000/cart-items/",
        )

    def test_get_protected_route_without_token_returns_unauthorized(self) -> None:
        response = self.client.get("/orders/")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["error"]["code"], "AUTH_FAILED")

    @patch("app.views.resolve_account")
    def test_get_admin_route_when_customer_role_returns_forbidden(
        self,
        mock_resolve_account: Mock,
    ) -> None:
        mock_resolve_account.return_value = Mock(
            account={"role": "CUSTOMER", "permissions": ["checkout"]},
            status_code=None,
            error_message=None,
        )

        response = self.client.get("/staff/", HTTP_AUTHORIZATION="Bearer token")

        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["error"]["code"], "FORBIDDEN")

    @patch("app.views.resolve_account")
    @patch("app.views.send_request")
    def test_get_payment_by_order_when_customer_role_proxies_successfully(
        self,
        mock_send_request: Mock,
        mock_resolve_account: Mock,
    ) -> None:
        mock_resolve_account.return_value = Mock(
            account={"id": 1, "role": "CUSTOMER", "permissions": ["view_orders"]},
            status_code=None,
            error_message=None,
        )
        mock_send_request.return_value = Mock(
            status_code=200,
            payload=[{"id": 5, "order_id": 12, "status": "CONFIRMED"}],
            headers={},
            content_type="application/json",
        )

        response = self.client.get("/payments/12/", HTTP_AUTHORIZATION="Bearer token")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["order_id"], 12)
        self.assertEqual(
            mock_send_request.call_args.kwargs["url"],
            "http://pay-service:8000/payments/12/",
        )

    @patch("app.views.resolve_account")
    @patch("app.views.send_request")
    def test_get_shipment_by_order_when_customer_role_proxies_successfully(
        self,
        mock_send_request: Mock,
        mock_resolve_account: Mock,
    ) -> None:
        mock_resolve_account.return_value = Mock(
            account={"id": 1, "role": "CUSTOMER", "permissions": ["view_orders"]},
            status_code=None,
            error_message=None,
        )
        mock_send_request.return_value = Mock(
            status_code=200,
            payload=[{"id": 8, "order_id": 12, "status": "SHIPPED"}],
            headers={},
            content_type="application/json",
        )

        response = self.client.get("/shipments/12/", HTTP_AUTHORIZATION="Bearer token")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["status"], "SHIPPED")
        self.assertEqual(
            mock_send_request.call_args.kwargs["url"],
            "http://ship-service:8000/shipments/12/",
        )

    @patch("app.views.resolve_account")
    @patch("app.views.send_request")
    def test_get_admin_report_when_manager_role_proxies_successfully(
        self,
        mock_send_request: Mock,
        mock_resolve_account: Mock,
    ) -> None:
        mock_resolve_account.return_value = Mock(
            account={"id": 2, "role": "MANAGER", "permissions": ["view_reports"]},
            status_code=None,
            error_message=None,
        )
        mock_send_request.return_value = Mock(
            status_code=200,
            payload={"orders": 10},
            headers={},
            content_type="application/json",
        )

        response = self.client.get("/managers/reports/overview/", HTTP_AUTHORIZATION="Bearer admin")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["orders"], 10)
        self.assertEqual(
            mock_send_request.call_args.kwargs["url"],
            "http://manager-service:8000/reports/overview/",
        )

    @patch("app.views.resolve_account")
    @patch("app.views.send_request", side_effect=requests.Timeout)
    def test_get_orders_when_upstream_times_out_returns_gateway_timeout(
        self,
        mock_send_request: Mock,
        mock_resolve_account: Mock,
    ) -> None:
        mock_resolve_account.return_value = Mock(
            account={"id": 1, "role": "CUSTOMER", "permissions": ["checkout"]},
            status_code=None,
            error_message=None,
        )

        response = self.client.get("/orders/", HTTP_AUTHORIZATION="Bearer token")

        self.assertEqual(response.status_code, 504)
        self.assertEqual(response.json()["error"]["code"], "UPSTREAM_TIMEOUT")
        self.assertEqual(mock_send_request.call_count, 1)

    @patch("app.views.send_request")
    def test_get_route_when_unknown_prefix_returns_not_found(
        self,
        mock_send_request: Mock,
    ) -> None:
        response = self.client.get("/unknown/")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["error"]["code"], "ROUTE_NOT_FOUND")
        self.assertEqual(mock_send_request.call_count, 0)

    @patch("app.views.resolve_account")
    @patch("app.views.send_request")
    def test_get_orders_when_upstream_returns_error_maps_payload(
        self,
        mock_send_request: Mock,
        mock_resolve_account: Mock,
    ) -> None:
        mock_resolve_account.return_value = Mock(
            account={"id": 1, "role": "CUSTOMER", "permissions": ["checkout"]},
            status_code=None,
            error_message=None,
        )
        mock_send_request.return_value = Mock(
            status_code=502,
            payload={"error": "Order service unavailable"},
            headers={},
            content_type="application/json",
        )

        response = self.client.get("/orders/", HTTP_AUTHORIZATION="Bearer token")

        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.json()["error"]["message"], "Order service unavailable")
