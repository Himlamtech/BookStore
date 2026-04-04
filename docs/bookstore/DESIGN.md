# Bookstore Service and Permission Design

## Overview

Tài liệu này tập trung vào thiết kế runtime và permission model để biến hệ thống hiện tại từ
`mockup backend có nhiều CRUD service` thành `backend có actor context rõ ràng`.

## Current state

- User flows đang truyền `customer_id` qua query string hoặc form.
- `auth-service` đã tồn tại và frontend/service hiện đã có bước xác thực token cơ bản.
- `staff-service` và `manager-service` chỉ là CRUD profile, không phải nguồn quyền.
- `System` actor chưa được mô hình hóa, nhưng nhiều system behavior đã tồn tại ngầm trong service
  call chain.

## Target state

### Permission model

| Actor | Sub-role gợi ý | Permission chính |
|---|---|---|
| `User` | `guest` | browse_books, search_books, view_book, register |
| `User` | `customer` | manage_cart, checkout, view_orders, review_book, update_profile |
| `Admin` | `catalog_admin` | manage_books, manage_categories, manage_inventory |
| `Admin` | `order_admin` | view_orders, process_orders, manage_shipments, confirm_payments |
| `Admin` | `report_admin` | view_reports, view_revenue, view_kpis |
| `System` | `internal_service` | reserve_stock, reserve_payment, reserve_shipment, verify_review, compute_recommendation |

### Identity contract gợi ý

Token hoặc actor context nên mang tối thiểu:

- `sub`
- `actor_type`
- `roles`
- `permissions`
- `profile_id`

## Service ownership by capability

| Capability | Owner service | Supporting service | Current state | Target note |
|---|---|---|---|---|
| Registration | `auth-service` + `customer-service` | `cart-service` | Đã có credential + profile provisioning | Cần siết public/admin registration boundary |
| Login | `auth-service` | React frontend or edge layer | Implemented | Cần lane customer/admin rõ ràng ở browser entry |
| Browse/Search | `book-service` | `catalog-service`, `comment-rate-service` | Có | Giữ nguyên |
| Cart | `cart-service` | `book-service` | Có | Thêm auth ownership |
| Checkout | `order-service` | `book-service`, `pay-service`, `ship-service` | Có phần lớn | Chuẩn hóa actor context |
| Review | `comment-rate-service` | `order-service`, `ship-service` | Có | Thêm permission check |
| Admin catalog | `book-service`, `catalog-service` | React frontend or edge layer | Có CRUD | Thêm role gate |
| Admin reporting | `manager-service` | `order-service`, `pay-service`, `ship-service` | KPI từng nằm ở frontend cũ | Chuyển ownership |

## Target runtime flow

### Register and login

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Auth as auth-service
    participant Customer as customer-service
    participant Cart as cart-service

    User->>Frontend: Register
    Frontend->>Auth: Create credential
    Auth->>Customer: Create customer profile
    Customer->>Cart: Create default cart
    Frontend-->>User: Registration success

    User->>Frontend: Login
    Frontend->>Auth: Verify credential
    Auth-->>Frontend: Token with actor context
    Frontend-->>User: Authenticated session/token
```

### Checkout

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Auth as auth-service
    participant Cart as cart-service
    participant Order as order-service
    participant Book as book-service
    participant Pay as pay-service
    participant Ship as ship-service

    User->>Frontend: Checkout
    Frontend->>Auth: Verify customer token
    Frontend->>Cart: Read active cart
    Frontend->>Order: Create order with actor context
    Order->>Book: Reserve stock
    Order->>Pay: Reserve payment
    Order->>Ship: Reserve shipment
    Order-->>Frontend: Order PENDING
    Frontend-->>User: Checkout success
```

### Admin order processing

```mermaid
sequenceDiagram
    participant Admin
    participant Frontend
    participant Auth as auth-service
    participant Order as order-service
    participant Pay as pay-service
    participant Ship as ship-service

    Admin->>Frontend: Process customer order
    Frontend->>Auth: Verify admin permission
    Frontend->>Order: Update order state
    Frontend->>Ship: Advance shipment state
    Frontend->>Pay: Confirm or complete payment
    Frontend-->>Admin: Updated workflow state
```

## Gap

| Design area | Current state | Target state | Gap |
|---|---|---|---|
| Actor identity | ID truyền thủ công | Token/claim chuẩn | Missing |
| Permission check | Đã có một phần ở downstream service và frontend guards | Frontend or edge layer + service-level guard | Browser entry và policy còn chưa đồng nhất |
| Admin segmentation | Staff và Manager tách profile | Một admin actor có permission set | Chưa chốt |
| System actor | Tồn tại ngầm | Tường minh trong contract nội bộ | Missing |
| Reporting ownership | Frontend cũ từng tổng hợp | Manager/report service tổng hợp | Sai ownership |

## Risk

- Nếu dùng `customer_id` tiếp tục làm identity chính, mọi use case auth sẽ vẫn bị giả lập.
- Nếu gộp toàn bộ quyền admin vào một role duy nhất, sau này khó mở rộng least privilege.
- Nếu system actor không có internal identity hoặc allowlist rõ, service-to-service trust sẽ mơ hồ.

## Dependency

- Cần chốt cấu trúc token và nơi verify token.
- Cần chốt có yêu cầu refresh token hay không.
- Cần chốt mức granularity của permission cho admin.
