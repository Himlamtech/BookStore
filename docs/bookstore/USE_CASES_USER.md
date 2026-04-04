# User Use Cases

## Actor definition

Trong bundle này, `User` là actor tổng gồm:

- `Guest`: chưa xác thực, chỉ được browse/search/view/register
- `Customer`: đã xác thực, có thêm cart, checkout, order history, review

## Current state

- Repo đã có luồng browse, book detail, cart, checkout, review, recommendation.
- Đăng ký và đăng nhập hiện đi qua `auth-service`.
- Frontend đã có session sync qua token, nhưng browser entry vẫn vừa mới được tách lại khỏi mô hình
  `/login` chung.
- Nhiều quyền backend đã dựa vào token claims, nhưng tài liệu cũ chưa phản ánh đúng current state.

## Use case map

| Code | Use case | Current support | Owner services | Gap cần lấp |
|---|---|---|---|---|
| BP01 | Register Account | Partial | `auth-service`, `customer-service`, `cart-service` | Public register hiện chỉ nên dành cho customer; admin provisioning phải đi lane riêng |
| BP02 | Login | Implemented | `auth-service`, `frontend` | Frontend lane customer/admin vẫn cần tiếp tục được siết chặt |
| BP03 | Browse and Search Books | Implemented | `book-service`, `catalog-service` | Chưa có phân biệt guest/customer ở boundary |
| BP04 | View Book Details | Implemented | `book-service`, `comment-rate-service` | Chưa có ownership rõ cho review visibility |
| BP05 | Manage Cart | Partial | `cart-service`, `book-service` | Chưa gắn cart với authenticated identity |
| BP06 | Checkout and Place Order | Partial | `order-service`, `pay-service`, `ship-service`, `book-service` | Chưa có auth, validation địa chỉ còn mỏng |
| BP07 | Track Order and View Purchase History | Partial | `order-service`, `pay-service`, `ship-service` | Chưa chặn xem đơn theo identity thật |
| BP08 | Review Purchased Book | Partial | `comment-rate-service`, `order-service`, `ship-service` | Có policy delivered nhưng chưa có auth actor |

## Detailed current-vs-target notes

### BP01 - Register Account

`Current state`

- `auth-service` tạo credential rồi provision profile customer downstream.
- `customer-service` tạo `Customer`.
- Sau khi tạo customer, service gọi `cart-service` để tạo cart mặc định.
- Frontend cũ từng có form đăng ký server-side; hiện giao diện đó đã bị xoá.

`Target state`

- Register phải tách 2 bước rõ: tạo credential ở `auth-service`, tạo profile ở `customer-service`.
- Cart mặc định vẫn nên do system flow tạo sau khi customer profile được tạo.

`Gap`

- Public registration hiện chỉ nên dành cho customer.
- Admin provisioning không được đi qua public signup.

### BP02 - Login

`Current state`

- `auth-service` đã có endpoint login thật.
- Frontend đã có auth gate và session sync qua `/auth/me/`.

`Target state`

- User login tại React frontend hoặc auth endpoint.
- Auth trả token chứa actor context.

`Gap`

- Frontend lane và login surface vẫn cần tiếp tục hoàn thiện để không trộn customer với admin.

### BP03 - Browse and Search Books

`Current state`

- `book-service` hỗ trợ filter `q`, `category_id`, `stock`, `sort`.
- Frontend React đã có màn browse/search thật.

`Target state`

- Guest và Customer đều xem được.
- Frontend React sẽ bật thêm action khác nhau tùy actor.

`Gap`

- Không phải gap nghiệp vụ lớn; chủ yếu là auth-aware UI và request context.

### BP04 - View Book Details

`Current state`

- Book detail có dữ liệu sách và review.
- Review hiện hiển thị công khai.

`Target state`

- Guest và Customer cùng xem được chi tiết sách.
- Customer đã login mới thấy action review hoặc add-to-cart hợp lệ.

`Gap`

- Thiếu actor-aware rendering và bảo vệ action.

### BP05 - Manage Cart

`Current state`

- `cart-service` validate sách và stock qua `book-service`.
- Cart ownership đã được đối chiếu với `profile_id` từ token cho customer requests.

`Target state`

- Cart ownership dựa vào `profile_id` hoặc customer claim từ token.
- Guest không được mutate cart của customer khác.

`Gap`

- Vẫn cần cleanup thêm ở frontend route/shell để customer flow không bị trộn với admin flow.

### BP06 - Checkout and Place Order

`Current state`

- `order-service` tạo order, giảm stock, reserve payment và shipment.
- Order trả về `PENDING`.

`Target state`

- Chỉ customer đã xác thực mới checkout.
- Shipping address và actor context phải được validate nhất quán.

`Gap`

- Saga hiện dùng REST sync và compensation best effort.

### BP07 - Track Order and View Purchase History

`Current state`

- Lớp UI cũ từng đọc toàn bộ order rồi lọc theo `customer_id`.
- Shipment và payment được ghép thêm để render.

`Target state`

- Service hoặc edge layer tương lai phải chỉ trả order thuộc actor đang đăng nhập.

`Gap`

- Nguy cơ truy cập sai dữ liệu nếu chỉ đổi `customer_id` ở request.

### BP08 - Review Purchased Book

`Current state`

- `comment-rate-service` chỉ cho review nếu tìm thấy delivered order tương ứng.
- Rule một customer một review cho một book đã có.
- Với customer request, identity hiện đã lấy từ token thay vì tin hoàn toàn vào payload.

`Target state`

- Eligibility giữ nguyên.
- Customer identity phải lấy từ auth context, không lấy trực tiếp từ payload tự khai.

`Gap`

- Boundary đã tốt hơn ở service layer, nhưng frontend vẫn phải giữ đúng customer lane để tránh flow sai bản chất.

## Definition of done cho nhóm User

- Guest chỉ có quyền public.
- Customer đăng nhập thành công và nhận đúng actor context.
- Cart, checkout, order history, review chỉ dùng identity từ token/session hợp lệ.
- Không thể xem hoặc sửa dữ liệu customer khác bằng cách đổi query string.
