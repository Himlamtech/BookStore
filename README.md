# BookStore Microservice System

Assignment 05 & 06 — Software Architecture and Design  
Django REST Framework · Docker Compose · MySQL per service

---

## Services

| Service | Port | Responsibility |
|---|---|---|
| `api-gateway` | 8000 | Routing, auth validation, rate limiting |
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

All services start with pre-applied migrations and a default SQLite database per service (swap to MySQL in production via `DATABASE_URL` env var).

---

## Architecture Overview

```
Client (Browser / Mobile)
        │
        ▼
  ┌─────────────┐
  │ api-gateway │  :8000   ← routing, auth (JWT A06), rate limiting
  └──────┬──────┘
         │ REST
   ┌─────┴──────────────────────────────┐
   │                                    │
   ▼                                    ▼
customer-service                  book-service
   │                                    │
   │ POST /carts/                       │ GET /books/{id}/
   ▼                                    ▼
cart-service ──── GET /books/ ──► book-service
   │
   ▼  (A05: REST  |  A06: RabbitMQ/Kafka)
order-service
   ├──► pay-service
   └──► ship-service

comment-rate-service  (reads book-service, customer-service)
recommender-ai-service (reads book-service, order history)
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
├── api-gateway/
│   ├── gateway/
│   │   ├── views.py             # proxy views
│   │   └── templates/
│   │       ├── books.html
│   │       └── cart.html
│   └── Dockerfile
└── docker-compose.yml
```

---

## Deliverables Checklist

- [ ] GitHub repository (all services)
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
| API Gateway auth | Token validation middleware |
| Observability | `/health/`, `/metrics/` endpoints + centralized logging |
