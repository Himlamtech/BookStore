# Backend API Gateway Implementation Plan

## 1. Overview

### What is being built

Thêm một backend `api-gateway-service` làm cổng chung duy nhất giữa frontend và toàn bộ
microservice nghiệp vụ hiện có.

### Why it exists now

Repo hiện có đầy đủ nhiều backend service và frontend React, nhưng lớp entry hiện tại vẫn đang là
frontend Vite proxy trực tiếp đến từng service. Cách này chưa đáp ứng yêu cầu backend API Gateway
 tập trung cho khách hàng và chưa tạo được một identity boundary nhất quán.

### Business value

- Giảm coupling giữa frontend và topology backend.
- Chuẩn hóa auth, permission gate, error contract, timeout, tracing tại một điểm vào chung.
- Giảm rủi ro frontend gọi sai service, sai route, hoặc bypass policy.
- Tạo nền cho hardening production, observability, và rollout sang event-driven về sau.

### Scope boundary

In scope:

- Thêm service mới `api-gateway-service`.
- Route toàn bộ `/api/*` từ frontend qua gateway.
- Xác thực token bằng `auth-service`.
- Chuẩn hóa request forwarding, correlation id, timeout, và error response.
- Bổ sung health endpoint và test cho gateway.

Out of scope:

- Refactor toàn bộ downstream services theo DDD/Clean Architecture.
- Chuyển synchronous REST sang RabbitMQ/Kafka.
- Dời business logic checkout, review eligibility, reporting ownership khỏi service hiện tại.
- Thêm auth refresh token hoặc IAM phức tạp hơn current scope.

### Assumption

- Pha này ưu tiên một gateway có thể đưa vào dev/staging nhanh, không phá vỡ behavior hiện có.
- `auth-service` tiếp tục là source of truth cho identity và claims.
- Downstream services vẫn giữ permission checks tối thiểu, không tin gateway tuyệt đối.

### Non-goal

- Không biến gateway thành orchestration service cho checkout hoặc reporting.

## 2. Current project state

### Current state

#### Backend runtime topology

- Repo hiện có 11 service nghiệp vụ + 1 `auth-service` + 1 frontend React.
- Tất cả service đang được expose trực tiếp qua `docker-compose.yml`.
- Frontend chạy Vite ở cổng `8000` và proxy `/api/*` trực tiếp đến từng service.

Code-backed evidence:

- Frontend proxy map nằm ở `/home/iec/lamnh/university/bookstore/frontend/vite.config.ts`
- Frontend API prefixes nằm ở `/home/iec/lamnh/university/bookstore/frontend/src/lib/http.ts`
- Service exposure và env wiring nằm ở `/home/iec/lamnh/university/bookstore/docker-compose.yml`

#### Authentication and actor resolution

- `auth-service` đã có `/auth/login/`, `/auth/register/`, `/auth/me/`.
- Nhiều service downstream đang tự gọi `auth-service` để resolve current account.
- Internal service trust đang dùng `X-Internal-Token`.

Code-backed evidence:

- `/home/iec/lamnh/university/bookstore/auth-service/app/views.py`
- `/home/iec/lamnh/university/bookstore/customer-service/app/views.py`
- `/home/iec/lamnh/university/bookstore/cart-service/app/views.py`
- `/home/iec/lamnh/university/bookstore/order-service/app/views.py`
- `/home/iec/lamnh/university/bookstore/comment-rate-service/app/views.py`
- `/home/iec/lamnh/university/bookstore/manager-service/app/views.py`

#### Current user/system flow

- Browser gọi `/api/...` vào Vite dev server.
- Vite proxy chuyển tiếp sang từng service khác nhau bằng mapping cứng.
- Downstream service tự đọc `Authorization`, tự gọi `/auth/me/`, rồi tự check permission.
- Service-to-service calls dùng HTTP trực tiếp với `X-Internal-Token`.

#### Implemented now

- Public/authenticated route separation đã có một phần.
- Internal token contract đã tồn tại.
- Order flow đã có best-effort compensation với pay/ship/book.
- Review eligibility đã có downstream ownership.

#### Partially implemented now

- Permission model đã có nhưng áp dụng phân tán.
- Reporting ownership đã nằm ở `manager-service`, nhưng frontend vẫn biết nhiều endpoint riêng.
- Frontend đang đóng vai trò edge tạm thời thay vì backend gateway thực thụ.

#### Missing today

- Backend gateway tập trung.
- Chuẩn error envelope và correlation id dùng chung.
- Health aggregation ở edge.
- Gateway-level timeout/retry policy.
- Gateway-level coarse-grained authorization policy.
- Network exposure model chỉ cho frontend và gateway public.

### Current limitations

1. Frontend biết toàn bộ địa chỉ backend, tạo coupling cao.
2. Auth resolution bị lặp ở nhiều service.
3. Không có một request boundary chuẩn để log/tracing.
4. Toàn bộ service có thể bị gọi trực tiếp, bypass frontend proxy hoặc gateway tương lai.
5. Error contracts giữa services chưa thống nhất.
6. Một số compensation path hiện đang bỏ qua lỗi downstream khi rollback.

## 3. Concept and runtime flow

### Target state

Frontend chỉ gọi một backend gateway duy nhất. Gateway chịu trách nhiệm:

- route request đúng downstream
- xác thực token với `auth-service`
- áp chính sách public/protected/admin route mức coarse-grained
- forward selected headers
- thêm correlation id
- chuẩn hóa error và timeout behavior

### Actors and components

- Browser frontend
- `api-gateway-service`
- `auth-service`
- domain services: customer, book, cart, order, pay, ship, comment-rate, recommender, staff,
  manager, catalog

### Target runtime flow

```mermaid
sequenceDiagram
    participant Browser
    participant Frontend
    participant Gateway as api-gateway-service
    participant Auth as auth-service
    participant Order as order-service
    participant Pay as pay-service

    Browser->>Frontend: Navigate / place order
    Frontend->>Gateway: /api/orders/ with Authorization
    Gateway->>Auth: /auth/me/
    Auth-->>Gateway: actor claims
    Gateway->>Order: forward request + actor headers + correlation id
    Order->>Pay: internal reserve payment
    Order-->>Gateway: JSON response
    Gateway-->>Frontend: normalized response
    Frontend-->>Browser: render result
```

### Sync boundaries

- Frontend -> Gateway: synchronous HTTP
- Gateway -> Auth/downstream: synchronous HTTP
- Downstream -> downstream: synchronous HTTP giữ nguyên như current state

### Failure handling concept

- Gateway timeout ngắn cho auth và proxy request.
- Không retry tự động với non-idempotent write requests.
- Có thể retry an toàn với `GET`, nhưng pha đầu nên để `0 retry` để tránh tăng complexity.
- Mọi lỗi upstream phải map về error envelope thống nhất.

### Auth and permission concerns

- Public routes không cần auth:
  - login/register
  - browse book/category
  - recommendation hoặc review read-only nếu business cho phép
- Protected routes cần token hợp lệ.
- Admin routes cần role/permission phù hợp ở gateway.
- Downstream vẫn kiểm tra lại các route nhạy cảm.

### Header contract target

Gateway nên forward hoặc inject:

- `Authorization`: chỉ forward khi downstream vẫn cần backward compatibility
- `X-Correlation-Id`
- `X-Actor-Id`
- `X-Actor-Role`
- `X-Actor-Type`
- `X-Actor-Profile-Id`

### Open question

- Pha 1 có forward luôn `Authorization` cho downstream hay chuyển dần sang trust actor headers?
  Khuyến nghị pha 1 vẫn forward `Authorization` để không phá behavior hiện tại.

## 4. Implementation approach

### Owning layer

Gateway là một service mới, ownership chính nằm ở presentation/integration boundary, không chứa
business logic nghiệp vụ.

### Recommended service structure

`api-gateway-service/`

- `api_gateway_service/settings.py`
- `api_gateway_service/urls.py`
- `app/views.py`
- `app/urls.py`
- `app/services/auth_client.py`
- `app/services/upstream_client.py`
- `app/services/routing.py`
- `app/services/error_mapper.py`
- `app/tests/test_gateway_views.py`
- `requirements.txt`
- `Dockerfile`

### Responsibility split

| Component | Responsibility |
|---|---|
| `views.py` | nhận HTTP request, chọn route policy, gọi service layer |
| `routing.py` | map incoming path prefix sang downstream service URL và rewrite path |
| `auth_client.py` | gọi `auth-service` để verify token và lấy actor claims |
| `upstream_client.py` | gửi HTTP request sang downstream với timeout/header policy |
| `error_mapper.py` | chuẩn hóa upstream error thành gateway error envelope |

### Reuse vs new components

- Reuse:
  - `auth-service` hiện tại
  - route contracts hiện tại của từng downstream service
  - `X-Internal-Token` cho internal trusted calls nếu cần
- New:
  - gateway route map
  - unified proxy client
  - error contract
  - correlation id middleware hoặc helper

### Config change plan

#### New service env keys

- `SECRET_KEY`
- `AUTH_SERVICE_URL`
- `CUSTOMER_SERVICE_URL`
- `BOOK_SERVICE_URL`
- `CART_SERVICE_URL`
- `ORDER_SERVICE_URL`
- `PAY_SERVICE_URL`
- `SHIP_SERVICE_URL`
- `COMMENT_RATE_SERVICE_URL`
- `RECOMMENDER_AI_SERVICE_URL`
- `STAFF_SERVICE_URL`
- `MANAGER_SERVICE_URL`
- `CATALOG_SERVICE_URL`
- `INTERNAL_SERVICE_TOKEN`
- `GATEWAY_REQUEST_TIMEOUT_SECONDS` default `10`
- `GATEWAY_AUTH_TIMEOUT_SECONDS`

#### Frontend env changes

Current state:

- frontend có nhiều biến `VITE_PROXY_*_TARGET`

Target state:

- chỉ còn một biến `VITE_PROXY_API_TARGET=http://api-gateway-service:8000`

#### Runtime reading rule

- Gateway đọc tất cả downstream target từ env.
- Không hardcode host service bên trong view logic.
- Frontend proxy không còn biết từng service riêng lẻ.

### API contract impact

- Frontend giữ nguyên `/api/...` prefix.
- Downstream internal path có thể vẫn giữ như cũ.
- Gateway thêm error envelope thống nhất cho upstream failures.

### DB migration impact

- Not needed cho gateway pha đầu.

### Backward compatibility

- Frontend route contract giữ nguyên.
- Downstream APIs giữ nguyên.
- Direct service ports có thể tạm giữ trong local dev để smoke test.
- Production/staging nên đóng direct exposure sau khi gateway ổn định.

### Deployment impact

- Thêm container `api-gateway-service` vào `docker-compose.yml`.
- Frontend phụ thuộc gateway thay vì phụ thuộc từng service riêng.
- Có thể vẫn giữ dependencies xuống downstream để local boot ổn định.

## 5. Planned changes and file impact

| Path | Action | Brief change | Why |
|---|---|---|---|
| `/home/iec/lamnh/university/bookstore/api-gateway-service/manage.py` | Add | Tạo Django entrypoint cho gateway | Tạo service mới |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/api_gateway_service/settings.py` | Add | Cấu hình Django/DRF/env cho gateway | Boot và config service |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/api_gateway_service/urls.py` | Add | Include route app gateway | Expose HTTP entry |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/app/views.py` | Add | Proxy views cho auth/public/protected/admin routes | Core gateway behavior |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/app/urls.py` | Add | Route `/api/...` nội bộ gateway | Wiring endpoint |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/app/services/auth_client.py` | Add | Verify token qua `auth-service` | Centralize auth |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/app/services/upstream_client.py` | Add | HTTP forwarding + timeout + header filter | Centralize proxy transport |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/app/services/routing.py` | Add | Prefix map, path rewrite, policy metadata | Tránh hardcode rải rác |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/app/services/error_mapper.py` | Add | Error envelope chuẩn | Chuẩn hóa response lỗi |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/app/tests/test_gateway_views.py` | Add | Test route/auth/error/timeout | Verify core behavior |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/requirements.txt` | Add | Dependencies của gateway | Runtime/install |
| `/home/iec/lamnh/university/bookstore/api-gateway-service/Dockerfile` | Add | Containerize gateway | Compose wiring |
| `/home/iec/lamnh/university/bookstore/docker-compose.yml` | Modify | Add gateway service, rewire frontend proxy target, tùy chọn giảm public ports | Runtime topology mới |
| `/home/iec/lamnh/university/bookstore/frontend/vite.config.ts` | Modify | Đổi từ nhiều proxy target sang một gateway target | Frontend chỉ biết gateway |
| `/home/iec/lamnh/university/bookstore/frontend/src/lib/http.ts` | No change hoặc Modify nhẹ | Có thể giữ prefix hiện tại nếu gateway nhận nguyên `/api/*` | Giảm churn frontend |
| `/home/iec/lamnh/university/bookstore/README.md` | Modify | Cập nhật service inventory, startup flow, port map | Đồng bộ docs |
| `/home/iec/lamnh/university/bookstore/docs/bookstore/ARCHITECTURE.md` | Modify | Cập nhật target runtime có gateway | Đồng bộ kiến trúc |

### Config impact

- Bổ sung env cho gateway.
- Loại bỏ phụ thuộc frontend vào nhiều `VITE_PROXY_*_TARGET`.

### Observability impact

- Bổ sung `X-Correlation-Id`.
- Gateway access log cần có:
  - method
  - path
  - downstream service
  - status
  - latency
  - correlation id

### Security impact

- Browser không được nhận hoặc gửi `X-Internal-Token`.
- Gateway không log token hoặc dữ liệu nhạy cảm.
- Service ports nên internal-only ngoài local dev.

### Dependency

- `auth-service` phải ổn định cho `/auth/me/`.
- Downstream route contract hiện tại phải được giữ nhất quán.

## 6. Definition of done

Hoàn thành khi tất cả điều kiện sau đúng:

1. Frontend chỉ gọi một backend target duy nhất là `api-gateway-service`.
2. Gateway route thành công các nhóm endpoint chính:
   - auth
   - books
   - catalog
   - customers
   - carts
   - orders
   - payments
   - shipments
   - reviews
   - recommendations
   - staff
   - managers
3. Public route không yêu cầu token, protected route yêu cầu token hợp lệ.
4. Admin route bị chặn đúng khi customer gọi sai quyền.
5. Lỗi timeout/auth/downstream được map thành error envelope thống nhất.
6. Có `health` endpoint cho gateway và ít nhất một endpoint health tổng hợp upstream.
7. Unit/integration tests của gateway pass.
8. `docker-compose.yml`, `README.md`, và tài liệu kiến trúc đã được cập nhật.
9. Hệ thống vẫn hoạt động end-to-end cho các luồng:
   - login/register
   - browse books
   - cart
   - checkout
   - admin report/order handling

## 7. Testing and verification

### Unit tests

- route policy resolution
- path rewrite
- header filtering
- error mapping
- correlation id generation

### Integration tests

- gateway gọi `auth-service` thành công và forward request xuống downstream
- auth fail trả `401`
- forbidden route trả `403`
- downstream `404` được map đúng
- downstream timeout trả `504` hoặc `502` theo policy đã chọn

### End-to-end tests

- customer login -> browse -> cart -> order qua gateway
- manager login -> reports/orders/payments qua gateway
- review creation qua gateway sau delivered order

### Negative path matrix

1. Missing token on protected route
   - Expected: `401`

2. Invalid token
   - Expected: `401`

3. Auth service unavailable
   - Expected: `502`

4. Customer calls admin route
   - Expected: `403`

5. Downstream service timeout
   - Expected: standardized gateway timeout error

6. Downstream non-JSON payload
   - Expected: safe fallback error message, không crash gateway

7. Unknown route prefix
   - Expected: `404`

8. Browser gửi internal headers giả
   - Expected: gateway ignore hoặc overwrite

9. Upstream returns 204
   - Expected: gateway passthrough đúng body rỗng

10. Duplicate non-idempotent request do user refresh
   - Expected: documented risk; pha đầu không auto-retry

### Manual QA scenarios

1. `POST /api/auth/login/`
   - Expected final behavior:
   - gateway forward đúng tới `auth-service` và nhận token bình thường

2. `GET /api/books/`
   - Expected final behavior:
   - route public hoạt động không cần token

3. `GET /api/orders/` không token
   - Expected final behavior:
   - gateway trả `401`

4. `GET /api/managers/reports/` với token customer
   - Expected final behavior:
   - gateway trả `403`

5. Tắt `auth-service`, sau đó gọi route protected
   - Expected final behavior:
   - gateway trả lỗi phụ thuộc auth không khả dụng, không treo request quá timeout chuẩn

### Observability checks

- Mỗi request có `X-Correlation-Id` trong response hoặc log.
- Log có thể nối từ gateway sang downstream bằng cùng correlation id nếu downstream hỗ trợ.

## 8. Sequential implementation plan

### Step 1. Chốt contract gateway

- Objective:
  - Chốt prefix map, public/protected/admin route policy, timeout policy, error envelope.
- Affected area:
  - docs, architecture decision
- Dependency:
  - current repo audit hoàn tất
- Output artifact:
  - tài liệu này + route matrix
- Validation method:
  - review team xác nhận gateway scope không nuốt business logic

### Step 2. Scaffold `api-gateway-service`

- Objective:
  - Tạo service Django tối thiểu chạy được trong compose
- Affected area:
  - new service directory, Dockerfile, requirements
- Dependency:
  - Step 1
- Output artifact:
  - container boot thành công, `/health/` trả `200`
- Validation method:
  - `docker compose up api-gateway-service`

### Step 3. Implement core routing and upstream client

- Objective:
  - Route prefix -> downstream URL, forward method/query/body/headers
- Affected area:
  - `routing.py`, `upstream_client.py`, `views.py`
- Dependency:
  - Step 2
- Output artifact:
  - gateway proxy pass-through cho public routes
- Validation method:
  - tests cho books/catalog/auth routes

### Step 4. Implement auth verification and policy gates

- Objective:
  - Verify token qua `auth-service`, áp route policy cơ bản
- Affected area:
  - `auth_client.py`, `views.py`, route metadata
- Dependency:
  - Step 3
- Output artifact:
  - protected/admin routes hoạt động đúng policy
- Validation method:
  - tests cho `401`, `403`, valid actor flow

### Step 5. Implement error normalization and correlation id

- Objective:
  - Chuẩn hóa timeout/upstream/auth errors và tracing
- Affected area:
  - `error_mapper.py`, middleware/helper, `views.py`
- Dependency:
  - Step 4
- Output artifact:
  - error envelope chuẩn, request logs có correlation id
- Validation method:
  - integration tests với mocked timeout và invalid payload

### Step 6. Wire frontend to gateway

- Objective:
  - Đổi frontend từ multi-target proxy sang single gateway target
- Affected area:
  - `frontend/vite.config.ts`, có thể `README.md`
- Dependency:
  - Step 5
- Output artifact:
  - frontend chỉ gọi gateway
- Validation method:
  - manual smoke qua frontend

### Step 7. Update compose and deployment topology

- Objective:
  - Add gateway service, đổi dependency graph, chuẩn bị đóng direct service exposure
- Affected area:
  - `docker-compose.yml`
- Dependency:
  - Step 6
- Output artifact:
  - runtime topology mới
- Validation method:
  - full `docker compose up --build`

### Step 8. Add health aggregation and final hardening

- Objective:
  - Có endpoint health đủ dùng cho devops và smoke test
- Affected area:
  - gateway views/tests/docs
- Dependency:
  - Step 7
- Output artifact:
  - `/health/`, `/health/upstreams/`
- Validation method:
  - manual curl + automated tests

### Step 9. Regression and rollout verification

- Objective:
  - Xác nhận các flow chính không bị vỡ khi đi qua gateway
- Affected area:
  - full stack
- Dependency:
  - Step 8
- Output artifact:
  - smoke test report
- Validation method:
  - login, browse, cart, checkout, admin reporting

## 9. Commit plan

### Commit 1

- Commit message:
  - `feat(api-gateway): scaffold django gateway service`
- Objective:
  - Tạo service mới và boot được trong Docker
- Files/modules affected:
  - `api-gateway-service/**`
- Config changes included:
  - env keys cơ bản cho gateway
- Risk note:
  - thấp, chưa đổi traffic production path
- Verification:
  - service boot, `/health/` trả `200`

### Commit 2

- Commit message:
  - `feat(api-gateway): add route mapping and upstream proxy client`
- Objective:
  - Implement pass-through routing cho public endpoints
- Files/modules affected:
  - `app/views.py`
  - `app/services/routing.py`
  - `app/services/upstream_client.py`
- Config changes included:
  - downstream base URLs
- Risk note:
  - trung bình, có thể sai rewrite path
- Verification:
  - unit tests path mapping + smoke GET routes

### Commit 3

- Commit message:
  - `feat(api-gateway): enforce auth and route policy checks`
- Objective:
  - Verify token và chặn protected/admin route
- Files/modules affected:
  - `app/services/auth_client.py`
  - `app/views.py`
- Config changes included:
  - auth timeout
- Risk note:
  - trung bình, dễ gây false 401/403 nếu route policy sai
- Verification:
  - tests cho auth success/failure/forbidden

### Commit 4

- Commit message:
  - `feat(api-gateway): normalize upstream errors and correlation ids`
- Objective:
  - chuẩn hóa error envelope và tracing
- Files/modules affected:
  - `app/services/error_mapper.py`
  - `app/views.py`
- Config changes included:
  - request timeout
- Risk note:
  - thấp đến trung bình, có thể làm thay đổi payload lỗi frontend đang trông đợi
- Verification:
  - timeout/non-json/upstream-5xx tests

### Commit 5

- Commit message:
  - `feat(frontend): route api traffic through backend gateway`
- Objective:
  - frontend chỉ trỏ về gateway
- Files/modules affected:
  - `frontend/vite.config.ts`
  - có thể `frontend/README.md`
- Config changes included:
  - thay `VITE_PROXY_*_TARGET` bằng `VITE_PROXY_API_TARGET`
- Risk note:
  - trung bình, nếu gateway chưa map đủ route thì frontend vỡ hàng loạt
- Verification:
  - manual smoke frontend

### Commit 6

- Commit message:
  - `test(api-gateway): add gateway route and failure coverage`
- Objective:
  - bổ sung coverage cho core và negative paths
- Files/modules affected:
  - `api-gateway-service/app/tests/**`
- Config changes included:
  - none
- Risk note:
  - thấp
- Verification:
  - test suite gateway pass

### Commit 7

- Commit message:
  - `docs(api-gateway): update architecture and rollout guide`
- Objective:
  - đồng bộ tài liệu và startup flow
- Files/modules affected:
  - `README.md`
  - `docs/bookstore/ARCHITECTURE.md`
  - `docs/bookstore/API_GATEWAY_IMPLEMENTATION_PLAN.md`
- Config changes included:
  - document env delta
- Risk note:
  - thấp
- Verification:
  - doc review

## 10. Route policy baseline

### Public routes

- `/api/auth/login/`
- `/api/auth/register/`
- `/api/books/**`
- `/api/catalog/**`
- `/api/reviews/book/**` nếu hiện hữu theo contract read-only
- `/api/recommendations/**` nếu business muốn public read

### Protected customer/admin routes

- `/api/auth/me/`
- `/api/customers/**`
- `/api/carts/**`
- `/api/orders/**`
- `/api/reviews/**` cho create/customer-owned reads

### Admin routes

- `/api/payments/**`
- `/api/shipments/**`
- `/api/staff/**`
- `/api/managers/**`

### Risk

- Một số route read-only hiện tại có thể đang được frontend/admin dùng chéo. Policy matrix cần được
  xác nhận trước khi implement để tránh chặn nhầm.

## 11. Exception and failure matrix

| Scenario | Current state | Target gateway behavior | Severity |
|---|---|---|---|
| Missing token | Downstream tự trả `401`/`403` tùy service | Gateway chặn sớm `401` | High |
| Invalid token | Mỗi service tự gọi auth | Gateway chặn sớm `401` | High |
| Auth service down | Nhiều service cùng fail | Gateway trả `502`, không forward | Critical |
| Downstream timeout | Frontend nhận lỗi rời rạc | Gateway trả timeout envelope chuẩn | High |
| Downstream invalid JSON | Có nguy cơ crash parse | Gateway fallback safe parse | Medium |
| Customer gọi admin route | Có thể bị chặn ở service, không thống nhất | Gateway trả `403` nhất quán | High |
| Unknown route | Phụ thuộc frontend proxy | Gateway trả `404` thống nhất | Medium |
| Internal header spoofing | Chưa có gateway để strip | Gateway strip/overwrite internal headers | High |
| Write request retry ngoài ý muốn | Chưa kiểm soát | Gateway không auto-retry non-idempotent writes | High |
| Gateway down | Chưa tồn tại | Deploy stateless, scale ngang, healthcheck | Critical |

## 12. Open questions

1. Có cần gateway aggregate một số dashboard response ở pha đầu không, hay chỉ proxy-aware?
   Khuyến nghị: chỉ proxy-aware ở pha đầu.
2. Có chấp nhận giữ direct service ports trong local dev để debug không?
   Khuyến nghị: có trong local dev, không trong production.
3. Có muốn chuyển dần downstream sang trust actor headers thay vì tự gọi `/auth/me/` không?
   Khuyến nghị: để pha 2.

## 13. Recommendation

Khuyến nghị triển khai theo hai pha:

### Phase 1

- Dựng gateway service
- Frontend chỉ gọi gateway
- Auth check, route policy, timeout, error normalization, correlation id
- Không đổi sâu downstream behavior

### Phase 2

- Giảm lặp auth logic ở downstream
- Chuẩn hóa actor header contract
- Cân nhắc idempotency key cho order create
- Đóng direct exposure của downstream services ngoài môi trường local
