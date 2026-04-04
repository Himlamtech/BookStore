# Bookstore Architecture

## Current state

Current runtime đang là synchronous microservices qua HTTP. Frontend Django cũ đã bị xoá; hiện repo
chỉ còn backend services và chuẩn bị cho lớp React mới, còn edge/BFF là quyết định mở.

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
- Nhiều downstream service đã verify request qua `auth-service`, nhưng frontend browser entry vẫn
  đang tổ chức sai giữa customer và admin.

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
- Checkout coordination nằm ở `order-service/app/views.py`.
- Review eligibility nằm ở `comment-rate-service/app/views.py`.
- Recommendation heuristic nằm ở `recommender-ai-service/app/views.py`.
- Compose wiring nằm ở `docker-compose.yml`.

## Target state

Target state của pha này vẫn giữ synchronous REST, nhưng thêm một lớp identity và permission rõ
ràng để mỗi actor đi qua hệ thống bằng một contract thống nhất.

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

    Frontend --> AuthSvc[auth-service]
    Frontend --> CustomerSvc[customer-service]
    Frontend --> CatalogSvc[catalog-service]
    Frontend --> BookSvc[book-service]
    Frontend --> CartSvc[cart-service]
    Frontend --> OrderSvc[order-service]
    Frontend --> ReviewSvc[comment-rate-service]
    Frontend --> ReportSvc[manager-service]
    Frontend --> StaffSvc[staff-service]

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
| Authentication | `auth-service` đã phát token và xác minh credential | Frontend và service dùng thống nhất một identity boundary | Frontend entry và docs chưa phản ánh current reality |
| Authorization | Downstream service đã check nhiều permission chính | Edge layer nếu có + downstream check role/permission nhất quán | Frontend shell còn trộn actor, policy admin còn lỏng |
| Admin boundary | Tách `staff` và `manager` nhưng không có policy | Một admin actor với permission set rõ | Mô hình chưa chốt |
| Reporting ownership | KPI từng nằm ở frontend orchestration cũ | Reporting thuộc service có ownership | Sai ranh giới service |
| Actor propagation | Dùng `customer_id` qua query/form | Dùng actor context từ token/header | Thiếu contract chuẩn |
| Failure handling | Saga thủ công, best effort rollback | Có rule rõ cho reserve/confirm/cancel | Còn rời rạc |

## Planned file impact for implementation

| Path | Action | Why |
|---|---|---|
| `auth-service/` | Modify | Harden public registration và giữ auth boundary nhất quán |
| `docker-compose.yml` | Modify | Wiring auth-service và DB engine đúng proposal |
| React frontend / optional edge layer | Add | Verify token, phân luồng theo actor |
| `customer-service/app/views.py` | Modify | Tách profile khỏi auth logic |
| `staff-service/app/views.py` | Modify | Ràng buộc quyền admin |
| `manager-service/app/views.py` | Modify | Đưa ownership reporting về đúng service |
| `order-service/app/views.py` | Modify | Nhận actor context và chuẩn hóa order workflow |
| `comment-rate-service/app/views.py` | Modify | Enforce permission từ actor context |

## Risks

- Nếu thêm auth nhưng chưa chuẩn hóa admin model, project sẽ có nhiều nguồn identity song song.
- Nếu giữ reporting ở frontend hoặc edge layer, sau này khó chuyển sang kiến trúc service ownership rõ ràng.
- Nếu áp quyền ở edge layer mà không có kiểm tra tối thiểu ở service, hệ thống sẽ quá phụ thuộc vào
  một choke point.

## Dependency

- Cần chốt `Admin` là một actor thống nhất hay vẫn gồm `Staff` và `Manager` profile riêng.
- Cần chốt có cần edge/BFF riêng hay frontend React sẽ gọi service trực tiếp trong pha đầu.
- Cần chốt phạm vi Assignment 05 hay đã sẵn sàng cho A06 eventing ở bước sau.
