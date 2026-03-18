# BookStore System Analysis

## 1. Mục tiêu hệ thống

Hệ thống BookStore cơ bản là một nền tảng bán sách trực tuyến cho phép người dùng duyệt sách, thêm vào giỏ hàng, đặt đơn, thanh toán, theo dõi giao hàng, đánh giá sách và nhận gợi ý mua tiếp. Ở mức quản trị, hệ thống còn phải hỗ trợ vận hành danh mục sách, khách hàng, nhân sự và trạng thái đơn hàng.

Nếu suy luận như một BA và SA, đây không chỉ là một website hiển thị sách. Nó là một hệ thống bán lẻ số có 3 luồng chính:

1. `Customer Journey`
Khách hàng tìm sách, mua sách, theo dõi đơn và phản hồi sau mua.

2. `Store Operations`
Nhân sự quản trị sách, tồn kho, khách hàng, trạng thái đơn, thanh toán và giao hàng.

3. `Cross-Service Workflow`
Một hành động nghiệp vụ ở frontend kéo theo nhiều service ở backend, ví dụ checkout sẽ tạo order, reserve payment, reserve shipment và cập nhật trạng thái toàn cục.

---

## 2. Giả định nghiệp vụ cốt lõi

Do `Title.md` hiện chưa có nội dung mô tả chi tiết, tài liệu này suy luận từ phạm vi dự án BookStore microservice hiện có và logic của một bookstore cơ bản.

### 2.1 Phạm vi nghiệp vụ tối thiểu

- Bán sách vật lý hoặc sách giao được qua shipment.
- Mỗi khách hàng có một giỏ hàng đang hoạt động.
- Một đơn hàng có nhiều dòng sách.
- Thanh toán và giao hàng được tách thành service riêng để mô phỏng workflow thực tế.
- Khách hàng có thể review sách.
- Hệ thống có recommendation để tăng doanh thu và giữ chân người dùng.
- Hệ thống có vai trò vận hành nội bộ như staff và manager.

### 2.2 Mục tiêu phi chức năng ngầm định

- Dễ mở rộng chức năng theo microservice.
- Mỗi domain có database riêng.
- Gateway là điểm truy cập chính cho UI.
- Có thể demo rõ orchestration giữa các service.
- Có thể seed dữ liệu để trình diễn hệ thống.

---

## 3. Actor Analysis

## 3.1 Actor chính

### Actor 1: Customer

Đây là actor tạo ra doanh thu, là trung tâm của toàn bộ trải nghiệm sản phẩm.

Customer có thể:

- Xem danh sách sách
- Xem chi tiết hoặc thông tin cơ bản của sách
- Xem category
- Thêm sách vào giỏ hàng
- Cập nhật số lượng trong giỏ
- Xóa sách khỏi giỏ
- Checkout để tạo đơn hàng
- Theo dõi trạng thái đơn
- Xem trạng thái thanh toán
- Xem trạng thái giao hàng
- Đánh giá sách
- Nhận gợi ý sách

### Actor 2: Staff

Staff là người vận hành nghiệp vụ hàng ngày.

Staff có thể:

- Tạo, cập nhật, xóa sách
- Quản lý category
- Xem khách hàng
- Xem danh sách đơn hàng
- Theo dõi thanh toán
- Theo dõi shipment
- Hỗ trợ xử lý review nếu cần

Staff không nhất thiết có quyền quyết định cấu hình hệ thống hoặc chính sách cấp cao.

### Actor 3: Manager

Manager là actor quản trị ở mức điều hành.

Manager có thể:

- Xem toàn bộ dashboard vận hành
- Theo dõi KPI cơ bản: số sách, số khách hàng, số đơn, đơn confirmed, đơn pending
- Xem tình trạng thanh toán và giao hàng
- Quản trị staff
- Quản trị manager khác nếu phạm vi bài toán yêu cầu
- Ra quyết định vận hành dựa trên dữ liệu tổng hợp

### Actor 4: System / External Services

Đây là actor logic, không phải con người, nhưng trong phân tích hệ thống cần coi là một actor.

Bao gồm:

- Payment service
- Shipping service
- Recommendation engine
- Event bus hoặc workflow orchestration trong Assignment 06

Chúng thực hiện:

- Reserve, confirm, cancel payment
- Reserve, ship, cancel shipment
- Trả recommendation
- Đồng bộ trạng thái xuyên service

---

## 4. Functional Analysis

## 4.1 Nhóm chức năng theo domain

### Nhóm A. Catalog Management

Chức năng:

- Xem danh sách sách
- Tạo sách
- Cập nhật sách
- Xóa sách
- Quản lý category
- Theo dõi tồn kho

Vai trò dùng:

- Customer dùng để browse
- Staff dùng để vận hành
- Manager dùng để giám sát

Liên hệ với chức năng khác:

- Book là đầu vào của cart
- Book là đầu vào của order item
- Book là đối tượng của review
- Book là đầu vào của recommendation
- Stock ảnh hưởng khả năng add to cart và checkout

### Nhóm B. Customer Management

Chức năng:

- Tạo khách hàng
- Cập nhật khách hàng
- Xóa khách hàng
- Xem danh sách khách hàng

Liên hệ:

- Customer sở hữu cart
- Customer tạo order
- Customer viết review
- Customer nhận recommendation

### Nhóm C. Cart Management

Chức năng:

- Tạo cart cho customer
- Xem cart
- Thêm item vào cart
- Cập nhật quantity
- Xóa item

Liên hệ:

- Cart là bước trung gian giữa browse và checkout
- Checkout đọc dữ liệu từ cart để tạo order
- Sau checkout, cart thường được làm sạch hoặc reset

### Nhóm D. Order Management

Chức năng:

- Tạo order
- Xem danh sách order
- Xem chi tiết order
- Cập nhật trạng thái order

Liên hệ:

- Order sinh ra từ cart
- Order kích hoạt payment workflow
- Order kích hoạt shipment workflow
- Order là dữ liệu đầu vào cho recommendation

### Nhóm E. Payment Workflow

Chức năng:

- Reserve payment khi checkout
- Confirm payment
- Cancel payment
- Tra cứu payment theo order

Liên hệ:

- Payment phụ thuộc vào order
- Kết quả payment ảnh hưởng tính hợp lệ của order
- Payment status cần hiển thị cùng order status để người dùng hiểu tiến trình

### Nhóm F. Shipment Workflow

Chức năng:

- Reserve shipment
- Confirm shipment thành shipped
- Cancel shipment
- Tra cứu shipment theo order

Liên hệ:

- Shipment phụ thuộc vào order
- Shipment status là phần quan trọng sau bán hàng
- Shipment kết hợp với payment tạo ra bức tranh fulfillment hoàn chỉnh

### Nhóm G. Review & Rating

Chức năng:

- Tạo review
- Xem review theo book
- Xem review theo customer
- Xóa review

Liên hệ:

- Review gắn với book và customer
- Review là tín hiệu cho recommendation
- Review tăng trust cho catalog

### Nhóm H. Recommendation

Chức năng:

- Trả danh sách sách gợi ý cho customer

Liên hệ:

- Dựa trên lịch sử mua
- Dựa trên review/rating
- Liên kết chặt với book catalog để hiển thị sách có thể mua tiếp

### Nhóm I. Operations / Admin

Chức năng:

- Quản lý staff
- Quản lý manager
- Dashboard tổng quan

Liên hệ:

- Không trực tiếp tạo doanh thu nhưng quyết định hiệu quả vận hành
- Tập trung thông tin từ nhiều service thành một góc nhìn điều hành

---

## 5. Cách các chức năng hoạt động cùng nhau

## 5.1 Customer purchase flow

1. Customer vào trang sách.
2. Customer chọn sách và thêm vào cart.
3. Customer mở cart, cập nhật số lượng, xóa item nếu cần.
4. Customer checkout.
5. Hệ thống tạo order.
6. Hệ thống reserve payment.
7. Hệ thống reserve shipment.
8. Nếu reserve thành công, order chuyển `CONFIRMED`.
9. Sau đó staff hoặc workflow có thể confirm payment và ship shipment.
10. Sau mua, customer có thể review.
11. Recommendation engine gợi ý thêm sách khác chưa mua.

## 5.2 Operations flow

1. Staff quản lý sách và category để đảm bảo catalog hợp lệ.
2. Staff theo dõi order/payment/shipment.
3. Manager xem dashboard và điều phối nguồn lực.

## 5.3 Quan hệ giữa các chức năng

```text
Catalog -> Cart -> Order -> Payment
                     -> Shipment

Customer -> Cart
Customer -> Order
Customer -> Review -> Recommendation
Order    -> Recommendation
Book     -> Review
Book     -> Recommendation
```

Điểm quan trọng về mặt SA là hệ thống không phải tập hợp chức năng rời rạc. Nó là chuỗi giá trị:

`Traffic -> Browse -> Intent -> Cart -> Checkout -> Fulfillment -> Retention`

---

## 6. Danh sách page nên có

Nếu thiết kế như một bookstore cơ bản nhưng đầy đủ nghiệp vụ, hệ thống nên có khoảng `12-15 page chính`.

## 6.1 Public / Customer pages

### 1. Dashboard / Home

Mục tiêu:

- Điểm vào hệ thống
- Cho thấy active customer, featured books, latest orders, quick links

Chức năng:

- Chọn customer đang thao tác
- Nhảy nhanh sang browse books, cart, orders, recommendations
- Hiển thị số liệu tổng quan

### 2. Books Page

Mục tiêu:

- Storefront chính

Chức năng:

- Xem danh sách sách
- Xem stock
- Thêm vào cart
- Chuyển customer context
- Với staff có thể create/update/delete book

### 3. Categories Page

Mục tiêu:

- Quản lý hoặc duyệt category

Chức năng:

- Xem category
- Tạo, sửa, xóa category
- Liên hệ với books

### 4. Customers Page

Mục tiêu:

- Quản lý khách hàng

Chức năng:

- Tạo, sửa, xóa customer
- Xem link tới cart và orders của từng customer

### 5. Cart Page

Mục tiêu:

- Nơi ra quyết định mua hàng

Chức năng:

- Xem cart items
- Update quantity
- Remove item
- Add more books
- Nhập payment method
- Nhập shipping address
- Checkout
- Xem recent orders của customer

### 6. Orders Page

Mục tiêu:

- Theo dõi vòng đời đơn hàng

Chức năng:

- Lọc theo customer
- Xem order items
- Xem payment status và shipment status cùng hàng
- Cập nhật order status

### 7. Payments Page

Mục tiêu:

- Theo dõi thanh toán theo order

Chức năng:

- Chọn order
- Xem payment records
- Reserve payment thủ công nếu cần
- Confirm payment
- Cancel payment

### 8. Shipments Page

Mục tiêu:

- Theo dõi giao hàng

Chức năng:

- Chọn order
- Xem shipment records
- Reserve shipment thủ công nếu cần
- Xác nhận shipped
- Cancel shipment

### 9. Reviews Page

Mục tiêu:

- Quản lý phản hồi sau mua

Chức năng:

- Xem review theo book
- Xem review theo customer
- Tạo review
- Xóa review

### 10. Recommendations Page

Mục tiêu:

- Tăng conversion và retention

Chức năng:

- Chọn customer
- Hiển thị purchased books
- Hiển thị recommended books
- Link về storefront để mua tiếp

## 6.2 Admin / Operations pages

### 11. Staff Page

Chức năng:

- Tạo, sửa, xóa staff
- Xem role và email

### 12. Managers Page

Chức năng:

- Tạo, sửa, xóa manager
- Xem thông tin điều hành

---

## 7. Sơ đồ page map

```text
Dashboard
├── Books
│   ├── Add to Cart
│   └── Book CRUD
├── Categories
├── Customers
│   ├── Open Cart
│   └── Open Orders
├── Cart
│   └── Checkout
├── Orders
│   ├── Payments
│   └── Shipments
├── Reviews
├── Recommendations
├── Staff
└── Managers
```

---

## 8. Wireframe đề xuất

## 8.1 Global layout

```text
+-----------------------------------------------------------------------------------+
| Left Sidebar                 | Header / Page Title                               |
|-----------------------------|---------------------------------------------------|
| Dashboard                   | Search / Context / Active Customer                |
| Books                       |---------------------------------------------------|
| Categories                  | Main Content Area                                 |
| Customers                   |                                                   |
| Orders                      | cards / tables / forms / workflow states          |
| Payments                    |                                                   |
| Shipments                   |                                                   |
| Reviews                     |                                                   |
| Recommendations             |                                                   |
| Staff                       |                                                   |
| Managers                    |                                                   |
+-----------------------------------------------------------------------------------+
```

Thiết kế này phù hợp với admin console vì:

- Dễ điều hướng
- Giữ ngữ cảnh vận hành
- Hợp với dashboard dữ liệu và workflow nhiều bước

## 8.2 Dashboard wireframe

```text
+--------------------------------------------------------------+
| BookStore Journey Dashboard                                  |
| Chọn customer | Quick links | Notices                        |
+--------------------------------------------------------------+
| Books | Customers | Orders | Confirmed | Pending | Categories|
+--------------------------------------------------------------+
| Active Customer                | Featured Books              |
| - name                         | - book 1                    |
| - email                        | - book 2                    |
| - cart items                   | - book 3                    |
| [Browse] [Cart] [Orders]       |                            |
+--------------------------------------------------------------+
| Latest Orders                  | Recommended Next Reads      |
| order / payment / shipment     | list recommendation         |
+--------------------------------------------------------------+
```

## 8.3 Books page wireframe

```text
+--------------------------------------------------------------+
| Browse Books                                                 |
| Customer selector | Cart summary | Category context          |
+--------------------------------------------------------------+
| Table: ID | Title | Author | Price | Stock | Add to Cart     |
|--------------------------------------------------------------|
| ...                                                          |
+--------------------------------------------------------------+
| Create Book                   | Update/Delete Book           |
| form                          | form                         |
+--------------------------------------------------------------+
```

## 8.4 Cart page wireframe

```text
+--------------------------------------------------------------+
| Cart of Customer #X                                           |
| Cart ID | Items | Total Qty | Estimated Total               |
+--------------------------------------------------------------+
| Table: Item | Book | Price | Qty | Total | Actions          |
+--------------------------------------------------------------+
| Add More Books                | Checkout                    |
| book id + qty                 | payment method + address    |
+--------------------------------------------------------------+
| Recent Orders for This Customer                              |
+--------------------------------------------------------------+
```

## 8.5 Orders page wireframe

```text
+--------------------------------------------------------------+
| Order Lifecycle                                              |
| Filter by Customer                                           |
+--------------------------------------------------------------+
| Orders | Confirmed | Cancelled | Pending                     |
+--------------------------------------------------------------+
| Table:                                                     |
| Order ID | Customer | Status | Items | Payment | Shipment |  |
| Update status form                                         |
+--------------------------------------------------------------+
```

## 8.6 Payments / Shipments wireframe

```text
+--------------------------------------------------------------+
| Payment Workflow / Shipment Workflow                         |
| Selected Order | Quick summary                               |
+--------------------------------------------------------------+
| Lookup Order                                                 |
+--------------------------------------------------------------+
| Reserve Form                                                 |
+--------------------------------------------------------------+
| Table: records + Confirm/Cancel actions                      |
+--------------------------------------------------------------+
| Quick Orders                                                 |
+--------------------------------------------------------------+
```

## 8.7 Recommendations wireframe

```text
+--------------------------------------------------------------+
| Recommendations                                              |
| Choose Customer                                              |
+--------------------------------------------------------------+
| Purchased Books                | Recommended Books           |
| - history                      | - suggestion 1             |
|                                | - suggestion 2             |
|                                | [Open storefront]          |
+--------------------------------------------------------------+
```

---

## 9. Backend design dưới góc nhìn SA

## 9.1 Bounded contexts / services

### Gateway

Vai trò:

- Entry point cho UI
- Route request
- Render template
- Giữ trải nghiệm liền mạch cho người dùng

### Customer Service

Chịu trách nhiệm:

- Customer profile
- Danh tính business của người mua

### Book Service

Chịu trách nhiệm:

- Book entity
- Price
- Stock

### Catalog Service

Chịu trách nhiệm:

- Category taxonomy

### Cart Service

Chịu trách nhiệm:

- Giỏ hàng đang hoạt động
- Cart items

### Order Service

Chịu trách nhiệm:

- Order aggregate
- Order items
- Order status

### Pay Service

Chịu trách nhiệm:

- Payment state machine

### Ship Service

Chịu trách nhiệm:

- Shipment state machine

### Comment-Rate Service

Chịu trách nhiệm:

- Review aggregate

### Recommender AI Service

Chịu trách nhiệm:

- Recommendation logic

### Staff / Manager Service

Chịu trách nhiệm:

- Internal users
- Operational structure

## 9.2 Vì sao tách như vậy là hợp lý

- Tách domain ownership rõ ràng
- Giảm coupling dữ liệu
- Dễ demo inter-service communication
- Cho phép nâng cấp một domain mà không phá domain khác
- Phù hợp assignment kiến trúc microservice

## 9.3 Những flow backend quan trọng

### Flow 1: Add to cart

Gateway -> Cart Service  
Cart Service -> Book Service để validate book tồn tại

### Flow 2: Checkout

Gateway -> Cart Service lấy cart  
Gateway -> Order Service tạo order  
Order Service -> Pay Service reserve payment  
Order Service -> Ship Service reserve shipment  
Order Service cập nhật status

### Flow 3: Recommendation

Gateway -> Recommendation Service  
Recommendation Service -> Order Service lấy purchase history  
Recommendation Service -> Review Service lấy rating  
Recommendation Service -> Book Service lấy catalog

---

## 10. Frontend design dưới góc nhìn SA + Designer

## 10.1 Frontend architecture

Với phạm vi này, frontend nên là `console-style web app` hơn là storefront thương mại điện tử hoàn toàn public.

Lý do:

- Dự án đang cần vừa demo customer flow vừa demo operations flow
- Microservice backend phù hợp với admin console tổng hợp
- Một gateway-rendered UI giúp thể hiện orchestration rõ hơn

## 10.2 Nguyên tắc UI/UX

### Nguyên tắc 1: Một màn hình phải có ngữ cảnh rõ

Ví dụ:

- Books page phải biết customer hiện tại là ai
- Cart page phải biết customer nào đang checkout
- Payments/Shipments page phải biết order nào đang được xem

### Nguyên tắc 2: Trạng thái phải nhìn thấy được

Bookstore không chỉ là CRUD. Người dùng cần thấy:

- stock
- order status
- payment status
- shipment status

### Nguyên tắc 3: Hành động chính phải nằm gần dữ liệu

Ví dụ:

- Add to cart nằm ngay trên dòng sách
- Confirm payment nằm ngay trên dòng payment
- Ship/cancel nằm ngay trên dòng shipment

### Nguyên tắc 4: Hành trình mua hàng phải liên tục

Người dùng không nên phải nhớ ID thủ công để điều hướng.

Họ nên có luồng:

`Books -> Cart -> Orders -> Payments / Shipments -> Reviews -> Recommendations`

## 10.3 Visual direction gợi ý

- Layout kiểu dashboard chuyên nghiệp
- Sidebar trái cố định
- Content panel lớn
- Dùng card cho KPI và summary
- Dùng table cho dữ liệu nghiệp vụ
- Dùng badge cho trạng thái
- Dùng quick links để nối các page liên quan

---

## 11. Danh sách chức năng nên có trong phiên bản bookstore cơ bản hoàn chỉnh

### Customer-facing

- Browse books
- View categories
- Add to cart
- View cart
- Update/remove cart item
- Checkout
- View orders
- View payment status
- View shipment status
- Review books
- Receive recommendations

### Operations-facing

- Manage books
- Manage categories
- Manage customers
- Manage order status
- Manage payment state
- Manage shipment state
- Manage staff
- Manage managers
- View dashboard KPI

---

## 12. Kết luận BA

Một bookstore cơ bản nhưng đúng bản chất không chỉ cần 3 chức năng `books`, `customers`, `orders`. Nếu phân tích sâu theo nghiệp vụ bán lẻ số, nó tối thiểu phải có:

1. `Catalog`
Sách và category

2. `Customer Context`
Khách hàng, hồ sơ, giỏ hàng

3. `Purchase Workflow`
Cart, checkout, order, payment, shipment

4. `Post-Purchase`
Review và recommendation

5. `Operations`
Dashboard, staff, manager

Nếu thiếu một trong các cụm trên, hệ thống sẽ chưa phản ánh đúng một bookstore thật sự.

---

## 13. Khuyến nghị triển khai

### Ưu tiên 1

Hoàn thiện toàn bộ customer journey:

- books
- cart
- checkout
- orders
- payment
- shipment

### Ưu tiên 2

Hoàn thiện post-purchase:

- reviews
- recommendations

### Ưu tiên 3

Hoàn thiện operations:

- dashboard
- customers
- categories
- staff
- managers

### Ưu tiên 4

Nếu phát triển tiếp:

- authentication / RBAC
- order detail page riêng
- book detail page riêng
- search/filter/sort
- inventory alerts
- payment methods thực tế
- shipment tracking timeline
- reporting analytics

---

## 14. So sánh với hệ thống hiện tại

Phần này đối chiếu giữa hệ thống mục tiêu trong tài liệu và hệ thống đang có trong repo hiện tại.

## 14.1 Những gì hệ thống hiện tại đã đáp ứng

### A. Đã có đầy đủ bounded context cơ bản

Hệ thống hiện tại đã có hầu hết service cần thiết cho một bookstore cơ bản:

- `book-service`
- `catalog-service`
- `customer-service`
- `cart-service`
- `order-service`
- `pay-service`
- `ship-service`
- `comment-rate-service`
- `recommender-ai-service`
- `staff-service`
- `manager-service`
- `api-gateway`

Điều này có nghĩa là về mặt kiến trúc microservice, nền tảng domain đã khá đầy đủ.

### B. Đã có customer journey cơ bản

Hệ thống hiện tại đã hỗ trợ được luồng tối thiểu:

- duyệt sách
- thêm vào cart
- xem cart
- checkout
- tạo order
- reserve payment
- reserve shipment
- xem reviews
- xem recommendations

### C. Đã có operations console

Gateway hiện có các page:

- `/`
- `/books/`
- `/categories/`
- `/customers/`
- `/cart/<customer_id>/`
- `/orders/`
- `/payments/`
- `/shipments/`
- `/reviews/`
- `/recommendations/`
- `/staff/`
- `/managers/`

Nghĩa là ở mức UI điều hướng, hệ thống đã khá gần với page map đề xuất.

---

## 14.2 Những thiếu sót chính của hệ thống hiện tại

Dưới đây là các khoảng cách quan trọng giữa `bookstore demo` và `bookstore thực tế`.

### Gap 1. Chưa phân tách rõ actor theo quyền và bối cảnh sử dụng

Hiện trạng:

- Gateway đang là một console chung.
- Customer, Staff, Manager gần như dùng chung cùng một giao diện.
- Chưa có authentication.
- Chưa có authorization / RBAC.
- Chưa có UI tách bạch theo vai trò.

Tác động:

- Không phản ánh đúng hệ thống thực tế.
- Customer có thể nhìn thấy chức năng admin.
- Staff/Manager chưa có không gian vận hành chuyên biệt.

Kết luận BA:

Đây là thiếu sót lớn nhất ở tầng sản phẩm, dù backend đã có `staff-service` và `manager-service`.

### Gap 2. Catalog còn quá mỏng so với bookstore thực tế

Hiện trạng domain `Book`:

- chỉ có `title`
- `author`
- `price`
- `stock`
- `catalog_id`
- `created_at`

Thiếu:

- mô tả sách
- ISBN
- nhà xuất bản
- ảnh bìa
- ngôn ngữ
- số trang
- định dạng
- trạng thái active/inactive
- metadata phục vụ tìm kiếm và merchandising

Tác động:

- Catalog chưa đủ giàu để làm trải nghiệm mua hàng thực tế.
- Không có book detail page đúng nghĩa.

### Gap 3. Chưa có Book Detail page

Hiện trạng:

- Chỉ có trang list sách.
- Chưa có trang chi tiết một quyển sách.

Thiếu:

- mô tả sách
- rating trung bình
- review liên quan
- category
- sách liên quan
- CTA mua ngay từ trang chi tiết

Tác động:

- Hệ thống giống dashboard hơn là bookstore thực tế.
- Conversion thấp vì user không có trang ra quyết định mua.

### Gap 4. Tồn kho chưa được quản lý thật sự ở lúc checkout

Hiện trạng:

- Có field `stock`.
- Nhưng order flow hiện chưa thực sự trừ stock sau checkout.
- Chưa có rule chặn oversell rõ ràng ở tầng domain.

Tác động:

- Dữ liệu tồn kho có thể sai sau nhiều lần mua.
- Đây là khoảng cách nghiêm trọng về business correctness.

Kết luận SA:

Đây là gap nghiệp vụ quan trọng nhất ở backend.

### Gap 5. Cart chưa có trải nghiệm và rule đầy đủ

Hiện trạng:

- Có cart và cart items.
- Chưa có merge item cùng book một cách rõ ràng.
- Chưa có validation nghiệp vụ phong phú như max quantity, stock validation tại thời điểm update.
- Chưa có subtotal/summary persisted hoặc service-level calculation rõ ràng.

Tác động:

- Cart mới đạt mức technical flow, chưa đạt mức sản phẩm hoàn chỉnh.

### Gap 6. Order lifecycle chưa đầy đủ

Hiện trạng:

- Order chỉ có `PENDING`, `CONFIRMED`, `CANCELLED`.

Thiếu các trạng thái thực tế hơn:

- `CREATED`
- `AWAITING_PAYMENT`
- `PAID`
- `PROCESSING`
- `READY_TO_SHIP`
- `SHIPPED`
- `DELIVERED`
- `RETURNED`
- `REFUNDED`

Tác động:

- Order status quá thô.
- User và operations khó theo dõi tiến trình thật của đơn hàng.

### Gap 7. Payment workflow mới ở mức mô phỏng

Hiện trạng:

- Payment có reserve/confirm/cancel.
- Chưa có transaction reference thực tế.
- Chưa có payment failure reason.
- Chưa có payment history timeline.

Tác động:

- Đủ để demo saga/workflow.
- Chưa đủ để mô phỏng hành vi thanh toán gần với thực tế.

### Gap 8. Shipment workflow chưa có timeline fulfillment

Hiện trạng:

- Shipment có `RESERVED`, `SHIPPED`, `CANCELLED`.
- Model có `DELIVERED`, `FAILED` nhưng UI và luồng hiện chưa khai thác đầy đủ.

Thiếu:

- shipped date
- delivered date
- tracking code
- carrier
- delivery timeline

Tác động:

- Chưa đủ cảm giác của một đơn hàng đang vận chuyển thật.

### Gap 9. Review hiện chưa gắn mạnh với hành vi mua thực

Hiện trạng:

- Customer có thể review book.
- Chưa thấy rule “chỉ review sách đã mua”.

Tác động:

- Về BA, đây là thiếu rule quan trọng vì review nên đến từ verified purchase hoặc ít nhất purchased customer.

### Gap 10. Recommendation mới ở mức MVP kỹ thuật

Hiện trạng:

- Recommendation dựa trên order history và average rating.

Thiếu:

- cold-start strategy tốt hơn
- category affinity
- recently viewed
- trending books
- business promotion logic

Tác động:

- Đủ để chứng minh service hoạt động.
- Chưa đủ để coi là recommendation engine thực dụng.

### Gap 11. UI hiện vẫn thiên về admin console hơn storefront

Hiện trạng:

- Layout chung là dashboard console.
- Books page vẫn trộn `storefront` và `admin CRUD`.

Tác động:

- Trải nghiệm customer bị lẫn với vận hành.
- Không phản ánh sản phẩm bán sách ngoài đời.

Kết luận Designer:

Nên tách UI thành ít nhất 2 vùng:

- Customer storefront
- Operations console

### Gap 12. Chưa có analytics và dashboard nghiệp vụ thực

Hiện trạng:

- Dashboard mới chủ yếu là count.

Thiếu:

- top selling books
- doanh thu theo ngày
- payment status summary
- shipment bottleneck
- low stock alerts
- top customers

Tác động:

- Manager page chưa thực sự phục vụ ra quyết định.

### Gap 13. Chưa có search/filter/sort

Đây là thiếu sót lớn cho bookstore thực tế.

Thiếu:

- search theo title/author
- filter theo category
- sort theo price/rating/newest

Tác động:

- Khả năng khám phá sách còn yếu.

### Gap 14. Chưa có account/auth flow

Thiếu:

- đăng ký
- đăng nhập
- session hoặc JWT
- role-based navigation

Tác động:

- Không thể coi là bookstore production-like.

### Gap 15. Chưa có transaction/business rules rõ ràng giữa các service

Ví dụ còn thiếu:

- reserve stock khi checkout
- release stock khi cancel
- validate address
- validate payment method theo policy
- idempotency cho checkout

Tác động:

- Hệ thống đúng kiểu demo kỹ thuật nhiều hơn sản phẩm nghiệp vụ thực.

---

## 14.3 Đánh giá tổng thể

Nếu chấm theo góc nhìn BA/SA:

- `Kiến trúc domain`: khá tốt
- `Microservice coverage`: tốt
- `Workflow demo`: tốt
- `UI demo`: khá
- `Bookstore realism`: trung bình
- `Role separation`: yếu
- `Business rules depth`: yếu đến trung bình
- `Storefront maturity`: yếu

Kết luận:

Hệ thống hiện tại là một `bookstore operations demo có customer flow cơ bản`, chưa phải một `bookstore hoàn chỉnh gần với thực tế`.

---

## 15. Kế hoạch dev chi tiết

Mục tiêu của plan là đưa hệ thống từ mức `demo microservice bookstore` sang mức `bookstore cơ bản đúng nghiệp vụ`.

## 15.1 Guiding principle

Không nên làm dàn trải. Cần chia theo 4 pha:

1. `Stabilize core business`
2. `Complete storefront`
3. `Separate operations`
4. `Enhance realism`

---

## Phase 1. Ổn định lõi nghiệp vụ

### Mục tiêu

Làm đúng nghiệp vụ mua hàng trước khi làm đẹp hoặc mở rộng.

### Dev tasks

#### Task 1. Chuẩn hóa stock workflow

Backend:

- Khi checkout, validate stock cho từng book
- Nếu stock không đủ, reject order
- Nếu stock đủ, trừ stock
- Khi order bị cancel, hoàn stock

Service liên quan:

- `book-service`
- `order-service`
- có thể cần orchestration rõ hơn trong gateway hoặc order-service

Ưu tiên:

- `P0`

#### Task 2. Chuẩn hóa cart rule

Backend:

- add cùng book thì tăng quantity thay vì tạo item trùng
- update quantity không vượt stock
- quantity nhỏ hơn 1 thì reject

Frontend:

- hiển thị cảnh báo rõ ràng

Ưu tiên:

- `P0`

#### Task 3. Chuẩn hóa order state

Backend:

- mở rộng state machine của order
- map logic giữa order, payment, shipment

Đề xuất tối thiểu:

- `PENDING`
- `CONFIRMED`
- `SHIPPING`
- `DELIVERED`
- `CANCELLED`

Ưu tiên:

- `P0`

#### Task 4. Chỉ cho review sách đã mua

Backend:

- `comment-rate-service` nên validate customer đã từng mua book đó

Ưu tiên:

- `P1`

---

## Phase 2. Hoàn thiện storefront

### Mục tiêu

Biến UI từ operations-heavy thành bookstore usable cho customer.

### Dev tasks

#### Task 5. Tạo Book Detail page

Page mới:

- `/books/<id>/`

Chức năng:

- title
- author
- price
- stock
- category
- description
- average rating
- reviews
- add to cart
- related/recommended books

Ưu tiên:

- `P0`

#### Task 6. Tách Books page thành storefront-first

UI:

- customer chỉ thấy browse + add to cart
- admin CRUD chuyển sang page riêng hoặc role riêng

Ưu tiên:

- `P0`

#### Task 7. Thêm search/filter/sort

Backend:

- book list hỗ trợ query params

Frontend:

- search bar
- category filter
- sort by newest/price/rating

Ưu tiên:

- `P1`

#### Task 8. Cải thiện cart summary

UI:

- subtotal
- estimated shipping
- total
- item count

Ưu tiên:

- `P1`

---

## Phase 3. Tách operations console theo vai trò

### Mục tiêu

Không trộn customer UI và admin UI.

### Dev tasks

#### Task 9. Thêm auth + RBAC

Tối thiểu:

- login
- logout
- role = customer / staff / manager

Ưu tiên:

- `P0` nếu hướng tới sản phẩm thật
- `P1` nếu chỉ cần assignment nâng cao

#### Task 10. Tách navigation

Customer pages:

- home
- books
- book detail
- cart
- orders
- recommendations
- reviews

Staff pages:

- catalog management
- customers
- orders
- payments
- shipments

Manager pages:

- dashboard
- staff
- managers
- analytics

Ưu tiên:

- `P0`

#### Task 11. Tạo operations dashboard thật hơn

Thêm:

- low stock books
- recent orders
- payment exceptions
- shipment delays
- top categories

Ưu tiên:

- `P1`

---

## Phase 4. Nâng độ thực tế của bookstore

### Mục tiêu

Làm hệ thống thuyết phục hơn về business realism.

### Dev tasks

#### Task 12. Làm giàu Book model

Thêm field:

- `description`
- `isbn`
- `publisher`
- `cover_image_url`
- `language`
- `page_count`
- `published_year`
- `is_active`

Ưu tiên:

- `P1`

#### Task 13. Làm giàu Shipment model

Thêm field:

- `tracking_code`
- `carrier`
- `shipped_at`
- `delivered_at`

Ưu tiên:

- `P2`

#### Task 14. Làm giàu Payment model

Thêm field:

- `transaction_ref`
- `failure_reason`
- `paid_at`

Ưu tiên:

- `P2`

#### Task 15. Cải thiện recommendation

Thêm logic:

- theo category đã mua
- top rated in category
- exclude out-of-stock books

Ưu tiên:

- `P2`

---

## 16. Backlog triển khai đề xuất

## Sprint 1

- stock validation + stock deduction
- cart merge rule
- cart quantity validation
- checkout stabilization
- review only for purchased books

## Sprint 2

- book detail page
- storefront-first books page
- search/filter/sort
- cart summary enhancement

## Sprint 3

- auth
- role-based navigation
- split customer UI vs operations UI
- dashboard enhancement

## Sprint 4

- enrich book model
- enrich payment/shipment model
- recommendation v2
- analytics/reporting

---

## 17. Kết luận hành động

Nếu mục tiêu là biến hệ thống này thành một bookstore cơ bản đúng nghĩa, thứ tự nên là:

1. sửa `business correctness`
2. hoàn thiện `customer storefront`
3. tách `admin/operations`
4. nâng `realism và analytics`

Nói ngắn gọn:

Hệ thống hiện tại `không thiếu service`, mà thiếu `độ sâu nghiệp vụ`, `phân vai actor`, và `trải nghiệm storefront thực tế`.
