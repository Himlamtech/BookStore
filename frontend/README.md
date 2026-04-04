# Bookstore Frontend

React SPA based on the exported Stitch screens for:
- customer storefront and checkout
- staff operations dashboard
- manager KPI, funnel, and workflow monitoring

## Local development

```bash
npm install
npm run dev
```

The app runs on `http://localhost:8000` and proxies `/api/*` calls to the backend services.

## Build

```bash
npm run build
```

## Routes

- `/` global actor router
- `/customer/login`, `/customer/register`
- `/books`, `/books/:bookId`
- `/customer`, `/cart`, `/orders`, `/orders/:orderId`, `/reviews`
- `/admin/login`
- `/admin/staff`
- `/admin/manager`, `/admin/funnel`, `/admin/workflows`

Legacy compatibility redirects remain for `/login`, `/register`, `/staff`, and `/manager*`.

## API contract

The frontend never calls raw service ports from browser code. It uses these proxy prefixes:

- `/api/auth`
- `/api/books`
- `/api/customers`
- `/api/carts`
- `/api/orders`
- `/api/payments`
- `/api/shipments`
- `/api/staff`
- `/api/managers`
- `/api/catalog`
- `/api/reviews`
- `/api/recommendations`
