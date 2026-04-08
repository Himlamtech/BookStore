# BookStore Microservice System

Assignment 05 & 06 — Software Architecture and Design  
Django REST Framework · React · Docker Compose · MySQL per service

The legacy Django-rendered frontend has been replaced by a React SPA in `frontend/`. The
browser entrypoint now runs on port `8000` and proxies `/api/*` traffic to a dedicated backend
`api-gateway-service`, which then routes requests to the backend microservices.

---

## Services

| Service | Port | Responsibility |
|---|---|---|
| `frontend` | 8000 | React SPA for customer, staff, and manager flows |
| `api-gateway-service` | 8013 | Backend API gateway, auth-aware routing, error normalization |
| `customer-service` | 8001 | Customer registration, profile |
| `book-service` | 8002 | Book CRUD, stock management |
| `cart-service` | 8003 | Cart creation, cart items |
| `order-service` | 8004 | Order lifecycle |
| `pay-service` | 8005 | Payment reservation & confirmation |
| `ship-service` | 8006 | Shipping reservation & tracking |
| `comment-rate-service` | 8007 | Book ratings and reviews |
| `recommender-ai-service` | 8008 | Book recommendations |
| `staff-service` | 8009 | Staff management |
| `manager-service` | 8010 | Manager / admin operations |
| `catalog-service` | 8011 | Book categories and catalog |

---

## Quick Start

```bash
git clone <repo-url>
cd bookstore-microservice
docker-compose up --build
```

Open `http://localhost:8000` for the React frontend. The frontend now reaches backend APIs through
the gateway on port `8013`. Downstream service ports remain exposed in local development for direct
inspection and service-to-service verification.

All services start with pre-applied migrations and are configured to use MySQL per service in
`docker-compose.yml`.

### Seed demo data (recommended)

After all containers are healthy, run:

```bash
python3 scripts/seed_data.py
```

This seeds categories, books, customers, carts, orders, reviews, staff, and managers for local
service testing.

You can override target API URLs when your ports/domains differ:

```bash
BOOK_API_URL=http://localhost:8002 \
CUSTOMER_API_URL=http://localhost:8001 \
CART_API_URL=http://localhost:8003 \
ORDER_API_URL=http://localhost:8004 \
REVIEW_API_URL=http://localhost:8007 \
CATALOG_API_URL=http://localhost:8011 \
python3 scripts/seed_data.py
```

---

## Smoke Test

Run the end-to-end smoke suite through the API gateway:

```bash
python3 scripts/smoke_test.py
```

The script defaults to `http://localhost:8013/api/*`, so it validates the same browser-to-gateway
route that the React frontend uses in Docker Compose.

## Architecture Overview

```
The React frontend is the primary browser entrypoint. It runs as a Vite server and uses
same-origin `/api/*` proxy routes to reach `api-gateway-service`, which then forwards traffic to
the backend services.

frontend (React SPA, port 8000)
api-gateway-service
auth-service
customer-service
book-service
cart-service
order-service
pay-service
ship-service
comment-rate-service
recommender-ai-service
```

---

## Inter-Service Communication

**Assignment 05** — synchronous REST (`requests` library)  
**Assignment 06** — async event bus (RabbitMQ or Kafka) + Saga orchestration

---

## Environment Variables (per service)

```dotenv
SECRET_KEY=<django-secret>
DEBUG=1
DATABASE_URL=sqlite:///db.sqlite3     # or mysql://user:pass@host/db
CART_SERVICE_URL=http://cart-service:8000
BOOK_SERVICE_URL=http://book-service:8000
ORDER_SERVICE_URL=http://order-service:8000
PAY_SERVICE_URL=http://pay-service:8000
SHIP_SERVICE_URL=http://ship-service:8000
GATEWAY_REQUEST_TIMEOUT_SECONDS=10
GATEWAY_AUTH_TIMEOUT_SECONDS=3
```

---

## Database Login / Password

This repository now runs MySQL per service (one DB container per microservice).

| Service | MySQL Host (inside Docker) | Host Port | Database | User | Password | Root Password |
|---|---|---:|---|---|---|---|
| customer-service | `customer-db` | 33061 | `customer_db` | `customer_user` | `customer_pass` | `customer_root_pass` |
| book-service | `book-db` | 33062 | `book_db` | `book_user` | `book_pass` | `book_root_pass` |
| cart-service | `cart-db` | 33063 | `cart_db` | `cart_user` | `cart_pass` | `cart_root_pass` |
| order-service | `order-db` | 33064 | `order_db` | `order_user` | `order_pass` | `order_root_pass` |
| pay-service | `pay-db` | 33065 | `pay_db` | `pay_user` | `pay_pass` | `pay_root_pass` |
| ship-service | `ship-db` | 33066 | `ship_db` | `ship_user` | `ship_pass` | `ship_root_pass` |
| comment-rate-service | `comment-rate-db` | 33067 | `comment_rate_db` | `comment_rate_user` | `comment_rate_pass` | `comment_rate_root_pass` |
| recommender-ai-service | `recommender-db` | 33068 | `recommender_db` | `recommender_user` | `recommender_pass` | `recommender_root_pass` |
| staff-service | `staff-db` | 33069 | `staff_db` | `staff_user` | `staff_pass` | `staff_root_pass` |
| manager-service | `manager-db` | 33070 | `manager_db` | `manager_user` | `manager_pass` | `manager_root_pass` |
| catalog-service | `catalog-db` | 33071 | `catalog_db` | `catalog_user` | `catalog_pass` | `catalog_root_pass` |
Example login from host machine:

```bash
mysql -h 127.0.0.1 -P 33062 -u book_user -pbook_pass book_db
```

---

## Project Structure

```
bookstore-microservice/
├── customer-service/
│   ├── customer_service/        # Django project settings
│   ├── app/                     # models, views, serializers, urls
│   ├── Dockerfile
│   └── requirements.txt
├── api-gateway-service/
├── book-service/
├── cart-service/
├── order-service/
├── pay-service/
├── ship-service/
├── comment-rate-service/
├── recommender-ai-service/
├── staff-service/
├── manager-service/
├── catalog-service/
└── docker-compose.yml
```

---

## Deliverables Checklist

<!-- Temporarily disabled: GitHub repository (all services) -->
- [ ] Architecture diagram (`docs/architecture.md`)
- [ ] API documentation (`docs/api.md`)
- [ ] 10-minute demo video
- [ ] Technical report (8–12 pages)

---

## Assignment 06 Additions

| Feature | Tool |
|---|---|
| JWT Auth | `djangorestframework-simplejwt` |
| Saga orchestration | Choreography via RabbitMQ |
| Event bus | RabbitMQ (`pika`) or Kafka (`confluent-kafka`) |
| Browser entrypoint | React + Vite (`frontend/`) |
| Observability | `/health/`, `/metrics/` endpoints + centralized logging |
