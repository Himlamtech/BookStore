# Bookstore Overview

## Overview

BookStore là hệ thống bán sách online theo hướng microservice. Bộ tài liệu này phục vụ một nhu cầu
thực tế hơn proposal gốc: backend hiện tại đã có nhiều service và một số luồng nghiệp vụ MVP, nhưng
frontend, docs, và policy vẫn chưa đồng bộ hoàn toàn với auth/permission boundary đã có giữa
`User`, `Admin`, và `System`.

## Scope boundary

### In scope cho bundle này

- Chuẩn hóa actor model phục vụ phân quyền.
- Chốt current state của repo hiện tại.
- Chốt target state cho kiến trúc, database, service ownership, use case.
- Đưa ra roadmap để đi từ backend mockup sang backend có role rõ ràng.

### Out of scope cho bundle này

- Viết code implement auth/RBAC ngay trong tài liệu này.
- Thiết kế event-driven cho Assignment 06.
- Tối ưu UI/UX chi tiết.
- Thanh toán thật, email, coupon, multi-seller, ebook.

## Actor model

| Actor | Mô tả | Ghi chú current state |
|---|---|---|
| User | Actor ngoài hệ thống dùng để xem sách, mua hàng, theo dõi đơn và đánh giá | Current code đã có login/token, nhưng customer entry lane vừa được tách lại khỏi admin |
| Admin | Actor vận hành để quản lý catalog, tồn kho, đơn hàng, báo cáo | Current code tách thành `staff-service` và `manager-service` |
| System | Actor tự động hóa: tạo cart, reserve workflow, kiểm tra eligibility, gợi ý sách | Một phần đã tồn tại qua REST call giữa các service |

## Current state

- Repo hiện có 11 service nghiệp vụ; lớp frontend Django cũ đã bị xoá để chuẩn bị thay bằng React.
- Frontend template demo không còn trong runtime hiện tại.
- User-facing capability đã có: đăng ký customer, xem sách, lọc/tìm kiếm, cart, checkout, order
  history, review, recommendation.
- Admin-facing capability đã có bản thô: CRUD sách, CRUD danh mục, update order status, xem KPI
  tổng hợp qua logic backend cũ.
- `auth-service` đã tồn tại và nhiều service downstream đã dùng token claims để chặn truy cập.
- `docker-compose.yml` cấp MySQL cho toàn bộ service, kể cả `recommender-ai-service`.

## Target state

- Có identity/auth foundation rõ ràng để gán role và permission.
- `User`, `Admin`, `System` được biểu diễn tường minh trong thiết kế và runtime flow.
- Các use case được chia nhỏ theo actor để agent có thể implement/approve theo từng mảng.
- Tài liệu tách riêng current/target/gap để tránh proposal drift.

## Service inventory

| Service | Current responsibility | Actor liên quan | Target note |
|---|---|---|---|
| `customer-service` | CRUD customer, tạo cart khi đăng ký | User, System | Chứa profile customer, không chứa auth core |
| `staff-service` | CRUD staff | Admin | Có thể trở thành admin profile hoặc bị hợp nhất |
| `manager-service` | CRUD manager | Admin | Phải sở hữu reporting hoặc bị giản lược |
| `catalog-service` | CRUD category | Admin, User | Giữ ownership category |
| `book-service` | CRUD book, search/filter, stock field | User, Admin, System | Giữ ownership book/inventory snapshot |
| `cart-service` | Cart và cart item | User, System | Phải gắn ownership với authenticated user |
| `order-service` | Tạo order, reserve stock, gọi pay/ship | User, Admin, System | Là coordinator chính của checkout |
| `pay-service` | Reserve/confirm/complete/cancel payment | Admin, System | Giữ payment workflow |
| `ship-service` | Reserve và advance shipment status | Admin, System | Giữ shipment workflow |
| `comment-rate-service` | Review và eligibility check | User, System | Giữ review policy |
| `recommender-ai-service` | Heuristic recommendation | User, System | Có thể giữ stateless ở pha đầu |

## Business value

- Với User: có trải nghiệm mua sách end-to-end thay vì chỉ xem catalog.
- Với Admin: có đường nâng cấp từ CRUD mockup sang workflow quản trị có kiểm soát quyền.
- Với System: có nền để chuẩn hóa các automation đang rải rác trong service calls.

## Key gaps cần chốt trước khi implement

1. Browser entry và shell vẫn còn drift so với auth boundary backend nếu không tiếp tục cleanup.
2. Public admin registration từng bị mở quá rộng và phải luôn được coi là risk cần khóa.
3. Reporting đang nằm sai chỗ.
4. Database engine đang không khớp proposal.
5. Test suite có dấu hiệu bám hành vi cũ hơn là current implementation.
