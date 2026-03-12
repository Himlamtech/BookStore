# Implementation Plan — BookStore Microservice

> Goal: finish Assignment 05 first (REST-based microservices), then layer Assignment 06 on top.
> Each phase is independently testable via `docker-compose up`.

---

## Phase 0 — Scaffold (≈ 30 min)

- [ ] Create root folder `bookstore-microservice/`
- [ ] Create `docker-compose.yml` stub (empty services)
- [ ] Create `.gitignore` (Python + Django defaults)
- [ ] `git init` + initial commit

```
bookstore-microservice/
└── docker-compose.yml   ← stub
```

---

## Phase 1 — Core Services (≈ 3–4 h)

Build the 3 services that form the backbone of every other flow.

### 1.1 `book-service`
- [ ] Django project + app
- [ ] `Book` model (title, author, price, stock, catalog_id)
- [ ] `BookSerializer`
- [ ] `BookListCreate` + `BookDetail` views
- [ ] URLs: `GET/POST /books/`, `GET/PUT/DELETE /books/{id}/`
- [ ] Dockerfile + add to docker-compose (port 8002)
- [ ] Manual test: `curl http://localhost:8002/books/`

### 1.2 `customer-service`
- [ ] Django project + app
- [ ] `Customer` model (name, email)
- [ ] `CustomerSerializer`
- [ ] `CustomerListCreate` + `CustomerDetail` views
- [ ] On `POST /customers/` → call `cart-service POST /carts/`
- [ ] URLs: `GET/POST /customers/`, `GET/PUT/DELETE /customers/{id}/`
- [ ] Dockerfile + docker-compose (port 8001)

### 1.3 `cart-service`
- [ ] Django project + app
- [ ] `Cart`, `CartItem` models
- [ ] Serializers for both
- [ ] `CartCreate` view → `POST /carts/`
- [ ] `AddCartItem` view → `POST /cart-items/` (validates book via book-service)
- [ ] `ViewCart` view → `GET /carts/{customer_id}/`
- [ ] `UpdateCartItem` → `PUT /cart-items/{id}/`
- [ ] `DeleteCartItem` → `DELETE /cart-items/{id}/`
- [ ] Dockerfile + docker-compose (port 8003)

**Phase 1 checkpoint:** Register customer → cart auto-created. Add book to cart.

---

## Phase 2 — Catalog, Staff, Manager (≈ 2 h)

### 2.1 `catalog-service`
- [ ] `Category` model (name, description)
- [ ] Full CRUD endpoints `/categories/`
- [ ] Dockerfile + docker-compose (port 8011)

### 2.2 `staff-service`
- [ ] `Staff` model (name, email, role)
- [ ] Full CRUD endpoints `/staff/`
- [ ] Dockerfile + docker-compose (port 8009)

### 2.3 `manager-service`
- [ ] `Manager` model (name, email)
- [ ] Full CRUD endpoints `/managers/`
- [ ] Dockerfile + docker-compose (port 8010)

---

## Phase 3 — Order, Payment, Shipping (≈ 3 h)

### 3.1 `order-service`
- [ ] `Order`, `OrderItem` models
- [ ] `POST /orders/` → save order + call pay-service + call ship-service
- [ ] `GET /orders/`, `GET /orders/{id}/`
- [ ] `PUT /orders/{id}/status/`
- [ ] Dockerfile + docker-compose (port 8004)

### 3.2 `pay-service`
- [ ] `Payment` model (order_id, amount, method, status)
- [ ] `POST /payments/reserve/`
- [ ] `POST /payments/{id}/confirm/`
- [ ] `POST /payments/{id}/cancel/`
- [ ] `GET /payments/{order_id}/`
- [ ] Dockerfile + docker-compose (port 8005)

### 3.3 `ship-service`
- [ ] `Shipment` model (order_id, address, status)
- [ ] `POST /shipments/reserve/`
- [ ] `POST /shipments/{id}/confirm/`
- [ ] `POST /shipments/{id}/cancel/`
- [ ] `GET /shipments/{order_id}/`
- [ ] Dockerfile + docker-compose (port 8006)

**Phase 3 checkpoint:** Full order flow: POST /orders/ → payment reserved → shipment reserved → order CONFIRMED.

---

## Phase 4 — Reviews & Recommendations (≈ 2 h)

### 4.1 `comment-rate-service`
- [ ] `Review` model (customer_id, book_id, rating 1–5, comment)
- [ ] `POST /reviews/`
- [ ] `GET /reviews/book/{book_id}/`
- [ ] `GET /reviews/customer/{customer_id}/`
- [ ] `DELETE /reviews/{id}/`
- [ ] Dockerfile + docker-compose (port 8007)

### 4.2 `recommender-ai-service`
- [ ] Stateless service (no DB migration needed)
- [ ] `GET /recommendations/{customer_id}/`
  - Fetches purchased book IDs from order-service
  - Fetches top-rated books from comment-rate-service
  - Returns books not yet purchased, sorted by avg rating
- [ ] Dockerfile + docker-compose (port 8008)

---

## Phase 5 — API Gateway (≈ 1.5 h)

- [ ] Django project (no `app/` needed, just a `gateway/` module)
- [ ] `book_list` view: proxies `GET /books/` → renders `books.html`
- [ ] `view_cart` view: proxies `GET /carts/{customer_id}/` → renders `cart.html`
- [ ] `books.html` template
- [ ] `cart.html` template
- [ ] URLs wired in gateway's `urls.py`
- [ ] Dockerfile + docker-compose (port 8000)

---

## Phase 6 — Polish & Deliverables (≈ 2 h)

- [ ] Final `docker-compose up --build` — all 12 services green
- [ ] Verify each inter-service flow end-to-end:
  - Customer registration → cart created
  - Book added to cart
  - Order created → payment + shipping confirmed
  - Review posted
  - Recommendation returned
- [ ] Architecture diagram finalized (`docs/architecture.md`)
- [ ] API docs finalized (`docs/api.md`)
- [ ] Record 10-minute demo video
- [ ] Write technical report (use architecture + API docs as base)

---

## Phase 7 — Assignment 06 Upgrades (≈ 6–8 h)

### 7.1 `auth-service`
- [ ] New Django project with `djangorestframework-simplejwt`
- [ ] `User` model (email, password_hash, role: CUSTOMER | STAFF | MANAGER)
- [ ] `POST /auth/login/` → returns JWT pair
- [ ] `POST /auth/refresh/`
- [ ] `GET /auth/verify/` → validate token (called by gateway)
- [ ] Add to docker-compose (port 8012)

### 7.2 JWT Middleware in api-gateway
- [ ] Custom middleware: extract Bearer token → call auth-service `/auth/verify/`
- [ ] Deny 401 if invalid
- [ ] Pass decoded `user_id` + `role` as headers to downstream services

### 7.3 RabbitMQ + Saga
- [ ] Add `rabbitmq` service to docker-compose
- [ ] Add `pika` to order-service, pay-service, ship-service requirements
- [ ] Replace REST calls in order-service with event publishing
- [ ] pay-service: consume `ORDER_CREATED` → publish `PAYMENT_RESERVED` or `PAYMENT_FAILED`
- [ ] ship-service: consume `PAYMENT_RESERVED` → publish `SHIPMENT_RESERVED` or `SHIPMENT_FAILED`
- [ ] order-service: consume final event → confirm or compensate order

### 7.4 API Gateway Enhancements
- [ ] Rate limiting (`django-ratelimit`: 100 req/hour per IP)
- [ ] Request/response logging middleware
- [ ] Centralized log format: `timestamp | method | path | status | latency_ms`

### 7.5 Observability
- [ ] `GET /health/` endpoint on every service → `{"status": "ok", "service": "<name>"}`
- [ ] `GET /metrics/` endpoint → request count, error count (simple in-memory counter)

---

## Effort Estimate Summary

| Phase | Content | Est. Time |
|---|---|---|
| 0 | Scaffold | 30 min |
| 1 | book, customer, cart | 3–4 h |
| 2 | catalog, staff, manager | 2 h |
| 3 | order, pay, ship | 3 h |
| 4 | comment-rate, recommender | 2 h |
| 5 | api-gateway | 1.5 h |
| 6 | Polish + deliverables | 2 h |
| **A05 Total** | | **~14–15 h** |
| 7 | A06 upgrades | 6–8 h |
| **A06 Total** | | **~21–23 h** |

---

## Key Rules to Remember

1. Every service has its own database — no shared DB, no cross-service FK.
2. Use `os.environ.get("SERVICE_URL", "http://service:8000")` for all service URLs.
3. Call `.raise_for_status()` on every inter-service HTTP call.
4. Test each phase end-to-end before moving to the next.
5. Commit after each phase: `git commit -m "feat(phase-N): ..."`.
