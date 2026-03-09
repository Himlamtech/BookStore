# AGENTS.md — BookStore Microservice

Coding agent instructions for this repository.  
Read this file before making any changes.

---

## Repository Layout

```
bookstore-microservice/
├── <service-name>/
│   ├── <service_name>/      # Django project (settings.py, urls.py, wsgi.py)
│   ├── app/                 # Single Django app per service
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── requirements.txt
│   └── Dockerfile
├── api-gateway/
│   ├── gateway/
│   │   ├── views.py         # Proxy / template views only — no business logic
│   │   └── templates/
│   └── Dockerfile
└── docker-compose.yml
```

---

## Architecture Rules

1. **No shared database.** Every service owns its own DB. Never add a ForeignKey that crosses service boundaries — use integer IDs to reference remote resources.
2. **No shared code.** Do not create a common `utils/` package imported by multiple services. Duplicate if necessary.
3. **No business logic in the gateway.** `api-gateway` only proxies requests and renders templates.
4. **REST for A05, events for A06.** Assignment 05 uses synchronous `requests` calls. Assignment 06 replaces them with RabbitMQ messages.
5. **One Django app per service** (`app/`). Do not add a second app unless explicitly requested.

---

## Coding Conventions

- Python 3.11 (match the Dockerfile base image).
- PEP 8, max line length 99 chars (`ruff` enforced).
- All public functions and classes must have type hints.
- Google-style docstrings on all public classes and functions.
- No wildcard imports. No relative imports.
- No hardcoded secrets — use `os.environ.get(...)`.

### Naming

| Element | Convention | Example |
|---|---|---|
| Model | `PascalCase` | `CartItem` |
| Serializer | `<Model>Serializer` | `CartItemSerializer` |
| View (APIView) | `<Resource><Action>` | `CartItemCreate` |
| URL pattern | `kebab-case` | `cart-items/` |
| Environment constant | `UPPER_SNAKE_CASE` | `BOOK_SERVICE_URL` |

---

## Adding a New Service

1. Create `<service-name>/` at the root.
2. Inside, run:
   ```
   django-admin startproject <service_name> .
   python manage.py startapp app
   ```
3. Add to `INSTALLED_APPS`: `rest_framework`, `app`.
4. Define models in `app/models.py`.
5. Define serializers in `app/serializers.py`.
6. Define `APIView` subclasses in `app/views.py`.
7. Wire URLs in `app/urls.py` and include in `<service_name>/urls.py`.
8. Add `Dockerfile` (see existing services as reference).
9. Add service to `docker-compose.yml` with a dedicated port.
10. Update `docs/api.md` with new endpoints.

---

## Inter-Service Calls (Assignment 05)

Use `requests` library. Always read the base URL from an environment variable:

```python
import os
import requests

CART_SERVICE_URL = os.environ.get("CART_SERVICE_URL", "http://cart-service:8000")

# inside a view:
resp = requests.post(f"{CART_SERVICE_URL}/carts/", json={"customer_id": customer.id}, timeout=5)
resp.raise_for_status()
```

**Never** hardcode service hostnames as string literals inside view logic.

---

## Error Handling

- Always call `.raise_for_status()` on inter-service HTTP responses.
- Return `Response({"error": "..."}, status=400)` for client errors.
- Return `Response({"error": "..."}, status=502)` when an upstream service call fails.
- Do not swallow exceptions silently.

---

## Testing

- Place tests at `app/tests/test_<model_or_view>.py`.
- Name pattern: `test_<method>_<scenario>_<expected_result>`.
- Mock inter-service HTTP calls with `unittest.mock.patch("app.views.requests.post")`.
- Run: `python manage.py test app`.

---

## Docker

Every service Dockerfile follows this pattern:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python manage.py migrate --no-input
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

---

## What NOT to Do

- Do NOT add authentication logic inside individual services (A05). That belongs in `api-gateway` (A06: `auth-service`).
- Do NOT add pagination, filtering, or search unless the task explicitly asks for it.
- Do NOT modify `docker-compose.yml` service ports without updating `README.md` and `docs/api.md`.
- Do NOT commit `db.sqlite3` or `*.pyc` files.
