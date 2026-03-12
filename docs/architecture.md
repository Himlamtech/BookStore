# Architecture — BookStore Microservice

---

## 1. System Context

```
┌──────────────────────────────────────────────┐
│                   Clients                    │
│         Browser · Mobile · Postman           │
└─────────────────────┬────────────────────────┘
                      │ HTTP
                      ▼
        ┌─────────────────────────┐
        │       API Gateway       │  :8000
        │  routing · auth · logs  │
        └────────────┬────────────┘
                     │
      ┌──────────────┼──────────────────────┐
      │              │                      │
      ▼              ▼                      ▼
customer-service  book-service        catalog-service
  staff-service  manager-service
      │              │
      │              │ GET /books/{id}
      ▼              │
 cart-service ───────┘
      │
      ▼
 order-service
      ├──► pay-service
      └──► ship-service

comment-rate-service  ──► book-service (read)
                      ──► customer-service (read)

recommender-ai-service ──► book-service (read)
                       ──► order-service (read history)
```

---

## 2. Bounded Contexts (DDD)

| Bounded Context | Services |
|---|---|
| **Identity** | `customer-service`, `staff-service`, `manager-service` |
| **Catalog** | `book-service`, `catalog-service` |
| **Ordering** | `cart-service`, `order-service` |
| **Payment** | `pay-service` |
| **Shipping** | `ship-service` |
| **Review** | `comment-rate-service` |
| **Recommendation** | `recommender-ai-service` |
| **Gateway** | `api-gateway` |

---

## 3. Service Interaction Diagrams

### 3.1 Customer Registration → Cart Auto-Create

```
Client          api-gateway      customer-service    cart-service
  │                  │                  │                  │
  │  POST /customers/│                  │                  │
  │────────────────►│                  │                  │
  │                  │ POST /customers/ │                  │
  │                  │────────────────►│                  │
  │                  │                  │  POST /carts/    │
  │                  │                  │─────────────────►│
  │                  │                  │  201 Created     │
  │                  │                  │◄─────────────────│
  │                  │  201 + customer  │                  │
  │                  │◄────────────────│                  │
  │  201 response    │                  │                  │
  │◄────────────────│                  │                  │
```

### 3.2 Add Book to Cart

```
Client       cart-service     book-service
  │               │                │
  │ POST /cart-items/              │
  │──────────────►│                │
  │               │ GET /books/    │
  │               │───────────────►│
  │               │ 200 [books]    │
  │               │◄───────────────│
  │               │  validate book │
  │               │  save CartItem │
  │  201 item     │                │
  │◄──────────────│                │
```

### 3.3 Order → Payment → Shipping (Assignment 05: REST)

```
Client     order-service    pay-service    ship-service
  │              │               │               │
  │ POST /orders/│               │               │
  │─────────────►│               │               │
  │              │ POST /payments/reserve/        │
  │              │──────────────►│               │
  │              │ 200 reserved  │               │
  │              │◄──────────────│               │
  │              │               │ POST /shipments/reserve/
  │              │               │───────────────►│
  │              │               │ 200 reserved   │
  │              │               │◄───────────────│
  │              │ save order (CONFIRMED)          │
  │ 201 order    │               │               │
  │◄─────────────│               │               │
```

### 3.4 Order → Saga (Assignment 06: Event Bus)

```
order-service                 RabbitMQ / Kafka
      │    ORDER_CREATED event      │
      │────────────────────────────►│
      │                             │──► pay-service
      │                             │      │ PAYMENT_RESERVED
      │                             │◄─────│
      │                             │──► ship-service
      │                             │      │ SHIPMENT_RESERVED
      │                             │◄─────│
      │◄── ORDER_CONFIRMED ─────────│
      │
  [On any failure]
      │◄── PAYMENT_FAILED / SHIP_FAILED
      │ compensate: cancel order, refund
```

---

## 4. Data Models per Service

### customer-service
```
Customer
  id            INT PK
  name          VARCHAR(255)
  email         VARCHAR(255) UNIQUE
  created_at    DATETIME
```

### staff-service
```
Staff
  id            INT PK
  name          VARCHAR(255)
  email         VARCHAR(255) UNIQUE
  role          VARCHAR(50)   # e.g. "EDITOR", "ADMIN"
```

### book-service
```
Book
  id            INT PK
  title         VARCHAR(255)
  author        VARCHAR(255)
  price         DECIMAL(10,2)
  stock         INT
  catalog_id    INT           # reference to catalog-service (no FK)
```

### catalog-service
```
Category
  id            INT PK
  name          VARCHAR(255)
  description   TEXT
```

### cart-service
```
Cart
  id            INT PK
  customer_id   INT           # reference to customer-service

CartItem
  id            INT PK
  cart_id       INT FK → Cart
  book_id       INT           # reference to book-service
  quantity      INT
```

### order-service
```
Order
  id            INT PK
  customer_id   INT
  status        ENUM(PENDING, CONFIRMED, CANCELLED)
  created_at    DATETIME

OrderItem
  id            INT PK
  order_id      INT FK → Order
  book_id       INT
  quantity      INT
  unit_price    DECIMAL(10,2)
```

### pay-service
```
Payment
  id            INT PK
  order_id      INT
  amount        DECIMAL(10,2)
  method        VARCHAR(50)   # CARD, COD, BANKING
  status        ENUM(PENDING, RESERVED, CONFIRMED, FAILED)
```

### ship-service
```
Shipment
  id            INT PK
  order_id      INT
  address       TEXT
  status        ENUM(PENDING, RESERVED, SHIPPED, DELIVERED, FAILED)
```

### comment-rate-service
```
Review
  id            INT PK
  customer_id   INT
  book_id       INT
  rating        SMALLINT      # 1–5
  comment       TEXT
  created_at    DATETIME
```

### recommender-ai-service
```
# No persistent model required for MVP
# Reads order history + ratings from sibling services
# Returns ranked book_id list
```

---

## 5. Deployment (Docker Compose)

```
docker-compose.yml
  customer-service    → port 8001, volume: customer_db
  book-service        → port 8002, volume: book_db
  cart-service        → port 8003, volume: cart_db
  order-service       → port 8004, volume: order_db
  pay-service         → port 8005, volume: pay_db
  ship-service        → port 8006, volume: ship_db
  comment-rate-service→ port 8007, volume: comment_db
  recommender-service → port 8008, stateless
  staff-service       → port 8009, volume: staff_db
  manager-service     → port 8010, volume: manager_db
  catalog-service     → port 8011, volume: catalog_db
  api-gateway         → port 8000
  [A06] rabbitmq      → port 5672 / 15672
```

---

## 6. Assignment 06 — Added Components

```
api-gateway
  ├── JWT validation middleware (auth-service token check)
  ├── Rate limiter (django-ratelimit or nginx)
  └── Request logging

auth-service  :8012
  ├── POST /auth/login/    → returns JWT
  ├── POST /auth/refresh/
  └── GET  /auth/verify/   ← called by gateway

RabbitMQ exchanges:
  order.events      → pay-service, ship-service
  payment.events    → order-service
  shipment.events   → order-service

Saga Compensations:
  ORDER_FAILED  → publish PAYMENT_CANCEL, SHIPMENT_CANCEL
```
