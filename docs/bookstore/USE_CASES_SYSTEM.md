# System Use Cases

## Actor definition

`System` là actor nội bộ đại diện cho các hành vi tự động hóa hoặc service-to-service operation. Nó
không phải người dùng cuối nhưng phải được mô hình hóa rõ vì current repo đã có nhiều luồng loại này.

## Current state

- Nhiều system behavior đã tồn tại dưới dạng HTTP call giữa các service.
- Các call này hiện dùng `X-Internal-Token` làm internal trust contract.
- Failure handling mới ở mức best effort.

## System use case map

| Code | System use case | Current support | Owner services | Gap |
|---|---|---|---|---|
| SYS01 | Auto-create cart after registration | Implemented | `customer-service`, `cart-service` | Chưa tách auth/profile |
| SYS02 | Reserve stock/payment/shipment on checkout | Partial | `order-service`, `book-service`, `pay-service`, `ship-service` | Internal trust đã có nhưng còn coarse-grained, rollback còn mỏng |
| SYS03 | Restore stock on cancellation | Partial | `order-service`, `book-service` | Best effort, chưa có audit |
| SYS04 | Verify review eligibility from delivered orders | Implemented | `comment-rate-service`, `order-service`, `ship-service` | Downstream check đã có, nhưng observability và consistency còn mỏng |
| SYS05 | Compute recommendations | Implemented | `recommender-ai-service`, `order-service`, `comment-rate-service`, `book-service` | Heuristic đơn giản, chưa có cache |
| SYS06 | Enforce authentication and authorization | Partial | `auth-service`, frontend or edge layer, downstream services | Browser entry và policy vẫn chưa đồng nhất hoàn toàn |
| SYS07 | Aggregate revenue/KPI data | Partial | `manager-service`, `pay-service`, `order-service` | Ownership sai |
| SYS08 | Provision service-specific databases đúng proposal | Partial | `docker-compose.yml`, `settings.py` mỗi service | Engine hiện không khớp target |

## Detailed notes

### SYS01 - Auto-create cart

`Current state`

- `customer-service/app/views.py` tạo customer rồi gọi `cart-service`.

`Target state`

- Sau khi credential và profile tạo thành công, system flow tạo cart mặc định.

`Gap`

- Không có transaction boundary chung giữa auth/profile/cart.

### SYS02 - Reserve workflow on checkout

`Current state`

- `order-service` reserve stock, sau đó reserve payment, rồi reserve shipment.

`Target state`

- Luồng này vẫn có thể sync ở A05, nhưng phải có internal contract rõ cho system actor.

`Gap`

- Service-to-service trust đã có qua shared internal token.
- Chưa có trạng thái workflow đủ chi tiết.

### SYS03 - Restore stock on cancellation

`Current state`

- `order-service` cố gắng hoàn stock khi cancel order.

`Target state`

- Có compensation rõ, có log, có thể quan sát được.

`Gap`

- Best effort và silent failure ở một số đoạn rollback.

### SYS04 - Verify review eligibility

`Current state`

- `comment-rate-service` kiểm tra order của customer và shipment đã `DELIVERED`.

`Target state`

- Giữ rule này, nhưng identity customer phải đáng tin hơn.

### SYS05 - Recommendations

`Current state`

- `recommender-ai-service` lọc sách đã mua và xếp hạng theo rating trung bình.

`Target state`

- Pha đầu vẫn có thể giữ heuristic.
- Nếu cần tăng trưởng sau này, thêm cache hoặc async recompute.

### SYS06 - Authentication and authorization

`Current state`

- `auth-service` đã cấp token và nhiều service downstream đã verify request qua `/auth/me/`.
- Frontend/browser entry trước đây vẫn trộn customer và admin, nên auth boundary ở UX chưa sạch.

`Target state`

- Frontend hoặc edge layer verify token.
- Service nhận actor context tối thiểu.
- System-to-system request có credential riêng.

### SYS07 - Reporting aggregation

`Current state`

- Legacy frontend orchestration từng cộng revenue tại chỗ.

`Target state`

- Reporting service sở hữu read model và aggregate.

### SYS08 - Database provisioning

`Current state`

- Compose all-MySQL, kể cả nơi không cần DB.

`Target state`

- Engine đúng proposal, service nào không cần DB thì không cấp vô nghĩa.

## Definition of done cho nhóm System

- Mọi service-to-service flow quan trọng đều có contract rõ.
- System actor được mô hình hóa tường minh.
- Reporting và compensation flow có ownership đúng.
- Không còn assumption ngầm rằng request nội bộ luôn đáng tin.
