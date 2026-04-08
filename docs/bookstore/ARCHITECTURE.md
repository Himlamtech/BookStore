# Bookstore Architecture

## Current state

Current runtime đang là synchronous microservices qua HTTP. Frontend Django cũ đã bị xoá; repo hiện
đã có thêm `api-gateway-service` làm backend entrypoint chung cho React frontend.

### Current architecture characteristics

- Frontend cũ từng đọc nhiều service cùng lúc để render dashboard cho customer, staff, manager.
- `customer-service` gọi `cart-service` để tạo cart mặc định khi tạo customer.
- `cart-service` gọi `book-service` để validate sách và tồn kho trước khi thêm vào giỏ.
- `order-service` gọi `book-service`, `pay-service`, `ship-service` để xử lý checkout kiểu saga
  đơn giản.
- `comment-rate-service` gọi `order-service` và `ship-service` để xác minh quyền đánh giá.
- `recommender-ai-service` gọi `order-service`, `comment-rate-service`, `book-service` để tạo
  recommendation heuristic.
- `auth-service` đã chịu trách nhiệm issue token và trả actor claims qua `/auth/me/`.
- Nhiều downstream service vẫn còn tự verify request qua `auth-service`, nhưng frontend browser
  entry đã được gom qua `api-gateway-service`.

```mermaid
flowchart LR
    CustomerSvc --> CartSvc
    CartSvc --> BookSvc
    OrderSvc --> BookSvc
    OrderSvc --> PaySvc
    OrderSvc --> ShipSvc
    ReviewSvc --> OrderSvc
    ReviewSvc --> ShipSvc
    RecoSvc --> OrderSvc
    RecoSvc --> ReviewSvc
    RecoSvc --> BookSvc
```

### Current state evidence

- Lớp frontend orchestration cũ đã bị xoá khỏi repo trong pha chuẩn bị React rewrite.
- `api-gateway-service` đang route `/api/*` từ frontend sang downstream services.
- Checkout coordination nằm ở `order-service/app/views.py`.
- Review eligibility nằm ở `comment-rate-service/app/views.py`.
- Recommendation heuristic nằm ở `recommender-ai-service/app/views.py`.
- Compose wiring nằm ở `docker-compose.yml`.

## Target state

Target state của pha này vẫn giữ synchronous REST, nhưng thêm một lớp identity và permission rõ
ràng để mỗi actor đi qua hệ thống bằng một contract thống nhất. Pha đầu của gateway đã được dựng;
pha tiếp theo là hardening và giảm lặp auth ở downstream.

### Target architecture goals

- Chuẩn hóa việc dùng `auth-service` đã có để phát hành token và quản lý identity credential.
- Lớp edge hoặc auth-aware BFF nếu được thêm vào sẽ xác thực token, nhận actor context, rồi mới gọi downstream
  service.
- Service downstream không tự đoán actor từ query string; actor context phải được truyền rõ.
- `Admin` là actor chung, có thể có sub-role như `catalog_admin`, `order_admin`, `report_admin`.
- `System` có service-to-service identity hoặc internal trust contract riêng.
- Reporting phải thuộc `manager-service` hoặc reporting module riêng, không để frontend hoặc edge layer gánh
  logic.

```mermaid
flowchart LR
    User[User] --> Frontend[React frontend]
    Admin[Admin] --> Frontend

    Frontend --> Gateway[api-gateway-service]
    Gateway --> AuthSvc[auth-service]
    Gateway --> CustomerSvc[customer-service]
    Gateway --> CatalogSvc[catalog-service]
    Gateway --> BookSvc[book-service]
    Gateway --> CartSvc[cart-service]
    Gateway --> OrderSvc[order-service]
    Gateway --> ReviewSvc[comment-rate-service]
    Gateway --> ReportSvc[manager-service]
    Gateway --> StaffSvc[staff-service]

    OrderSvc --> BookSvc
    OrderSvc --> PaySvc[pay-service]
    OrderSvc --> ShipSvc[ship-service]
    ReviewSvc --> OrderSvc
    ReviewSvc --> ShipSvc
    RecoSvc[recommender-ai-service] --> OrderSvc
    RecoSvc --> ReviewSvc
    RecoSvc --> BookSvc

    System[System actor] --> AuthSvc
    System --> OrderSvc
    System --> RecoSvc
```

## Gap analysis

| Concern | Current state | Target state | Gap |
|---|---|---|---|
| Authentication | `auth-service` đã phát token; gateway đã verify token cho protected routes | Frontend và service dùng thống nhất một identity boundary | Downstream vẫn còn lặp auth lookup |
| Authorization | Downstream service đã check nhiều permission chính; gateway đã chặn admin routes mức coarse-grained | Gateway + downstream check role/permission nhất quán | Policy mới dừng ở mức coarse-grained |
| Admin boundary | Tách `staff` và `manager` nhưng không có policy | Một admin actor với permission set rõ | Mô hình chưa chốt |
| Reporting ownership | KPI từng nằm ở frontend orchestration cũ | Reporting thuộc service có ownership | Sai ranh giới service |
| Actor propagation | Dùng `customer_id` qua query/form | Dùng actor context từ token/header | Thiếu contract chuẩn |
| Failure handling | Saga thủ công, best effort rollback | Có rule rõ cho reserve/confirm/cancel | Còn rời rạc |

## Planned file impact for implementation

| Path | Action | Why |
|---|---|---|
| `auth-service/` | Modify | Harden public registration và giữ auth boundary nhất quán |
| `api-gateway-service/` | Add | Gateway service cho auth-aware routing, timeout, error normalization |
| `docker-compose.yml` | Modify | Add gateway runtime và frontend wiring mới |
| `frontend/vite.config.ts` | Modify | Frontend chỉ proxy tới gateway |
| `customer-service/app/views.py` | Modify | Tách profile khỏi auth logic |
| `staff-service/app/views.py` | Modify | Ràng buộc quyền admin |
| `manager-service/app/views.py` | Modify | Đưa ownership reporting về đúng service |
| `order-service/app/views.py` | Modify | Nhận actor context và chuẩn hóa order workflow |
| `comment-rate-service/app/views.py` | Modify | Enforce permission từ actor context |

## Risks

- Nếu giữ lặp auth lookup ở downstream quá lâu, gateway chỉ giải quyết được edge consistency chứ
  chưa giảm hết coupling với `auth-service`.
- Nếu giữ reporting ở frontend hoặc edge layer, sau này khó chuyển sang kiến trúc service ownership rõ ràng.
- Nếu áp quyền ở edge layer mà không có kiểm tra tối thiểu ở service, hệ thống sẽ quá phụ thuộc vào
  một choke point.

## Dependency

- Cần chốt `Admin` là một actor thống nhất hay vẫn gồm `Staff` và `Manager` profile riêng.
- Cần chốt lộ trình giảm auth lookup ở downstream sang trust actor headers do gateway cấp.
- Cần chốt phạm vi Assignment 05 hay đã sẵn sàng cho A06 eventing ở bước sau.
