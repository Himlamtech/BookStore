# API Documentation — BookStore Microservice

Base URLs (via Docker Compose):

| Service | Base URL |
|---|---|
| api-gateway | `http://localhost:8000` |
| customer-service | `http://localhost:8001` |
| book-service | `http://localhost:8002` |
| cart-service | `http://localhost:8003` |
| order-service | `http://localhost:8004` |
| pay-service | `http://localhost:8005` |
| ship-service | `http://localhost:8006` |
| comment-rate-service | `http://localhost:8007` |
| recommender-ai-service | `http://localhost:8008` |
| staff-service | `http://localhost:8009` |
| manager-service | `http://localhost:8010` |
| catalog-service | `http://localhost:8011` |

All requests/responses use `Content-Type: application/json`.

---

## customer-service

### `GET /customers/`
List all customers.

**Response 200**
```json
[
  { "id": 1, "name": "Alice", "email": "alice@example.com" }
]
```

### `POST /customers/`
Register a new customer. Automatically creates a cart.

**Request body**
```json
{ "name": "Alice", "email": "alice@example.com" }
```

**Response 201**
```json
{ "id": 1, "name": "Alice", "email": "alice@example.com" }
```

**Response 400** — validation error  
**Response 502** — cart-service unreachable

### `GET /customers/{id}/`
Get customer by ID.

### `PUT /customers/{id}/`
Update customer.

### `DELETE /customers/{id}/`
Delete customer.

---

## book-service

### `GET /books/`
List all books.

**Response 200**
```json
[
  { "id": 1, "title": "Clean Code", "author": "R. Martin", "price": "29.99", "stock": 10 }
]
```

### `POST /books/`
Create a book (staff only in A06).

**Request body**
```json
{ "title": "Clean Code", "author": "R. Martin", "price": 29.99, "stock": 10, "catalog_id": 1 }
```

**Response 201**

### `GET /books/{id}/`
Get book by ID.

### `PUT /books/{id}/`
Update book.

### `DELETE /books/{id}/`
Delete book.

---

## catalog-service

### `GET /categories/`
List all categories.

### `POST /categories/`
Create a category.

**Request body**
```json
{ "name": "Programming", "description": "Software engineering books" }
```

### `GET /categories/{id}/`
### `PUT /categories/{id}/`
### `DELETE /categories/{id}/`

---

## cart-service

### `POST /carts/`
Create a cart for a customer (called internally by customer-service).

**Request body**
```json
{ "customer_id": 1 }
```

**Response 201**
```json
{ "id": 1, "customer_id": 1 }
```

### `GET /carts/{customer_id}/`
Get the cart and items for a customer.

**Response 200**
```json
{
  "id": 1,
  "customer_id": 1,
  "items": [
    { "id": 1, "book_id": 3, "quantity": 2 }
  ]
}
```

### `POST /cart-items/`
Add a book to a cart. Validates book existence via book-service.

**Request body**
```json
{ "cart_id": 1, "book_id": 3, "quantity": 2 }
```

**Response 201**  
**Response 400** — book not found

### `PUT /cart-items/{id}/`
Update item quantity.

**Request body**
```json
{ "quantity": 5 }
```

### `DELETE /cart-items/{id}/`
Remove item from cart.

---

## order-service

### `POST /orders/`
Place an order. Calls pay-service and ship-service (A05: REST; A06: events).

**Request body**
```json
{
  "customer_id": 1,
  "items": [
    { "book_id": 3, "quantity": 2, "unit_price": 29.99 }
  ],
  "payment_method": "CARD",
  "shipping_address": "123 Main St"
}
```

**Response 201**
```json
{ "id": 7, "status": "CONFIRMED", "customer_id": 1 }
```

**Response 502** — payment or shipping service failed

### `GET /orders/`
List all orders.

### `GET /orders/{id}/`
Get order by ID.

### `PUT /orders/{id}/status/`
Update order status (internal use / A06 saga).

**Request body**
```json
{ "status": "CANCELLED" }
```

---

## pay-service

### `POST /payments/reserve/`
Reserve payment for an order.

**Request body**
```json
{ "order_id": 7, "amount": 59.98, "method": "CARD" }
```

**Response 200**
```json
{ "id": 4, "order_id": 7, "status": "RESERVED" }
```

### `POST /payments/{id}/confirm/`
Confirm a reserved payment.

### `POST /payments/{id}/cancel/`
Cancel / refund a payment (saga compensation).

### `GET /payments/{order_id}/`
Get payment status for an order.

---

## ship-service

### `POST /shipments/reserve/`
Reserve shipment for an order.

**Request body**
```json
{ "order_id": 7, "address": "123 Main St" }
```

**Response 200**
```json
{ "id": 3, "order_id": 7, "status": "RESERVED" }
```

### `POST /shipments/{id}/confirm/`
Confirm shipment dispatch.

### `POST /shipments/{id}/cancel/`
Cancel shipment (saga compensation).

### `GET /shipments/{order_id}/`
Get shipment status.

---

## comment-rate-service

### `POST /reviews/`
Submit a book review.

**Request body**
```json
{ "customer_id": 1, "book_id": 3, "rating": 5, "comment": "Great book!" }
```

**Response 201**

### `GET /reviews/book/{book_id}/`
Get all reviews for a book.

**Response 200**
```json
[
  { "id": 1, "customer_id": 1, "rating": 5, "comment": "Great book!", "created_at": "..." }
]
```

### `GET /reviews/customer/{customer_id}/`
Get all reviews written by a customer.

### `DELETE /reviews/{id}/`
Delete a review.

---

## recommender-ai-service

### `GET /recommendations/{customer_id}/`
Get book recommendations for a customer.

**Response 200**
```json
{
  "customer_id": 1,
  "recommended_book_ids": [5, 12, 3, 8]
}
```

Algorithm (MVP): return top-rated books the customer has not yet purchased, based on data fetched from `comment-rate-service` and `order-service`.

---

## staff-service

### `GET /staff/`
### `POST /staff/`

**Request body**
```json
{ "name": "Bob", "email": "bob@store.com", "role": "EDITOR" }
```

### `GET /staff/{id}/`
### `PUT /staff/{id}/`
### `DELETE /staff/{id}/`

---

## manager-service

### `GET /managers/`
### `POST /managers/`

**Request body**
```json
{ "name": "Carol", "email": "carol@store.com" }
```

### `GET /managers/{id}/`
### `PUT /managers/{id}/`
### `DELETE /managers/{id}/`

---

## api-gateway (HTML views)

| Route | Template | Description |
|---|---|---|
| `GET /books/` | `books.html` | Staff book list view |
| `GET /cart/{customer_id}/` | `cart.html` | Customer cart view |

---

## Assignment 06 — auth-service

### `POST /auth/login/`
**Request body**
```json
{ "email": "alice@example.com", "password": "secret" }
```
**Response 200**
```json
{ "access": "<JWT>", "refresh": "<JWT>" }
```

### `POST /auth/refresh/`
**Request body**
```json
{ "refresh": "<JWT>" }
```

### `GET /auth/verify/`
Called by api-gateway middleware.  
**Header:** `Authorization: Bearer <token>`  
**Response 200** — token valid  
**Response 401** — invalid or expired
