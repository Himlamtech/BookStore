# Bookstore Agent Entry Point

Tài liệu này là điểm vào cho agent hoặc reviewer khi làm tiếp dự án BookStore. Mục tiêu là thay
`docs/proposal/BOOKSTORE.md` dài 2282 dòng bằng một bộ tài liệu nhỏ hơn, có thể approve theo từng
chủ đề.

## Mục tiêu của bộ tài liệu

- Tách rõ `Current state` của repo hiện tại khỏi `Target state` trong proposal.
- Chuẩn hóa lại actor thành ba nhóm phục vụ triển khai: `User`, `Admin`, `System`.
- Ghi rõ khoảng trống giữa backend mockup hiện tại và backend có phân quyền thật.
- Cho phép agent xử lý lần lượt từng phần thay vì phải tiêu thụ toàn bộ proposal gốc.

## Nguồn sự thật nên đọc

1. `docs/proposal/BOOKSTORE.md`
2. `docker-compose.yml`
3. `README.md` và các tài liệu trong `docs/bookstore/`
4. `customer-service/app/views.py`
5. `book-service/app/views.py`
6. `catalog-service/app/views.py`
7. `cart-service/app/views.py`
8. `order-service/app/views.py`
9. `pay-service/app/views.py`
10. `ship-service/app/views.py`
11. `comment-rate-service/app/views.py`
12. `recommender-ai-service/app/views.py`
13. `staff-service/app/views.py`
14. `manager-service/app/views.py`

## Thứ tự đọc đề xuất

1. `OVERVIEW.md`
2. `ARCHITECTURE.md`
3. `DATABASE.md`
4. `DESIGN.md`
5. `USE_CASES_USER.md`
6. `USE_CASES_ADMIN.md`
7. `USE_CASES_SYSTEM.md`
8. `ROADMAP.md`

## Current state snapshot

| Area | Current state | Gap so với target |
|---|---|---|
| Identity | Có `auth-service`, password hash, signed token, `/auth/me/`, cùng các profile service | Browser entry và public register policy vẫn chưa đúng boundary target |
| Frontend edge | Frontend Django cũ đã bị xoá; React app đã tồn tại và gọi service qua proxy | Customer/admin vẫn đang bị trộn ở entry shell và login lane |
| User flow | Browse, cart, order, review, recommendation đã có bản MVP | Không có đăng nhập thực, không chặn quyền theo actor |
| Admin flow | Có dashboard staff/manager và CRUD sách, danh mục, trạng thái đơn | Không có kiểm soát quyền admin, manager-service chưa thật sự là reporting service |
| System flow | Có một số tự động hóa sync qua REST: tạo cart, reserve stock/payment/shipment, check review eligibility | Chưa có authz system-to-system, chưa có eventing, trạng thái workflow còn rời rạc |
| Database | Mỗi service có DB riêng, không dùng FK xuyên service | Toàn bộ compose đang dùng MySQL, trái với proposal phân MySQL/PostgreSQL |
| Testing | Có test file ở hầu hết service | Nhiều test đang lệch implementation hiện tại |

## Assumption dùng cho toàn bộ bundle

- Giai đoạn hiện tại vẫn theo Assignment 05: giao tiếp sync bằng REST, chưa chuyển sang event bus.
- `User` là actor tổng, bao gồm `Guest` và `Authenticated Customer`.
- `Admin` là actor nghiệp vụ tổng, nhưng current repo đang tách thành `Staff` và `Manager`.
- `System` là actor tự động hóa nội bộ, không phải người dùng cuối.
- Proposal gốc là ý định thiết kế; code trong repo mới là bằng chứng của current state.

## Những điểm agent không được giả định sai

- Không được giả định dự án đã có đăng nhập thật chỉ vì proposal có BP02.
- Không được giả định manager-service đang làm revenue reporting hoàn chỉnh; ownership này vẫn cần
  hoàn thiện trong backend.
- Không được giả định project đã hỗ trợ PostgreSQL; các `settings.py` hiện chỉ parse MySQL hoặc
  fallback SQLite.
- Không được giả định recommendation có AI model; hiện tại chỉ là heuristic dựa trên đơn hàng và
  rating.
- Không được giả định test suite là đáng tin hoàn toàn; có test đang xác nhận hành vi cũ.

## Cách approve tài liệu

Approve theo thứ tự sau để giảm rework:

1. Approve `OVERVIEW.md` và `ARCHITECTURE.md` để chốt biên hệ thống và actor model.
2. Approve `DATABASE.md` và `DESIGN.md` để chốt ownership, permission model, luồng runtime.
3. Approve ba file use case để chốt phạm vi implement cho từng actor.
4. Approve `ROADMAP.md` để chuyển sang execution plan hoặc task breakdown.

## Open questions cần giữ lại cho vòng implement

- `staff-service` và `manager-service` sẽ tiếp tục tồn tại riêng hay gộp thành một nguồn identity
  admin dùng role claims?
- Frontend React sẽ gọi trực tiếp service hay thêm một edge/BFF riêng ngay từ pha đầu?
- Revenue reporting sẽ nằm ở `manager-service` hay tách thành reporting service riêng?
- Khi chuyển sang role thật, có giữ `Customer`, `Staff`, `Manager` là ba bảng profile riêng hay
  gom vào auth-service và profile service?
