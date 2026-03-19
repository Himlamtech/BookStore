# 🎬 BookStore Microservice — Demo Features Checklist

Danh sách đầy đủ các chức năng của hệ thống BookStore để demo phần mềm.

---

## 🎯 PHẦN 1: KHÁCH HÀNG (Customer Journey)

### 1.1 Đăng ký & Đăng nhập khách hàng
- [ ] Truy cập trang chủ: `http://localhost:8000`
- [ ] Click "Sign Up" → Trang đăng ký `/register/`
- [ ] Nhập thông tin:
  - Tên: "Nguyễn Văn A"
  - Email: "nguyena@example.com"
- [ ] Click "Register" → Tạo customer + cart tự động
- [ ] Xác nhận trong database: `SELECT * FROM customers`
- [ ] **Kỹ thuật**: 
  - Service: `customer-service` (port 8001)
  - Database: `customer_db`
  - Auto-call: `cart-service` (tạo cart)

---

### 1.2 Xem danh sách sách
- [ ] Từ trang chủ, click "Books" hoặc truy cập `/books/`
- [ ] Xem danh sách sách dạng thẻ (card):
  - Tên sách, tác giả, giá, stock, đánh giá
- [ ] Sách được load từ `book-service` (port 8002)
- [ ] **Demo**: Có ≥5 cuốn sách mẫu (từ seed_data.py)

---

### 1.3 Xem chi tiết sách
- [ ] Click vào một cuốn sách → Trang `/books/{book_id}/`
- [ ] Hiển thị:
  - Tên, tác giả, giá, stock, danh mục
  - Mô tả chi tiết
  - Đánh giá trung bình (⭐)
  - Danh sách review (nếu có)
  - Nút "Add to Cart"
- [ ] **Demo**: Sách "Clean Code" (ID=1), "Database Design" (ID=2), v.v.

---

### 1.4 Thêm sách vào giỏ hàng
- [ ] Từ trang sách, nhập số lượng (mặc định=1)
- [ ] Click "Add to Cart"
- [ ] **Backend**:
  - `cart-service` validate sách tồn tại (call `book-service`)
  - Lưu vào CartItem
  - Trả về 201 Created
- [ ] **Kiểm chứng**:
  - Xem lại trang sách: stock giảm (hoặc hiển thị qty)
  - Biểu tượng giỏ hàng show số lượng item

---

### 1.5 Xem và quản lý giỏ hàng
- [ ] Click "My Cart" hoặc biểu tượng 🛒
- [ ] Trang `/cart/` hiển thị:
  - Danh sách sách trong giỏ
  - Số lượng, giá từng sách, subtotal
  - Tổng tiền (sum)
- [ ] **Hành động**:
  - [ ] Cập nhật số lượng: nhập số mới → "Update" → qty thay đổi
  - [ ] Xóa sách: click "Remove" → sách biến mất
  - [ ] Tiếp tục mua: click "Continue Shopping" → về `/books/`
  - [ ] Thanh toán: click "Checkout" → `/checkout/`

---

### 1.6 Checkout & Tạo đơn hàng
- [ ] Từ giỏ, click "Proceed to Checkout"
- [ ] Trang `/checkout/` hiển thị:
  - Tóm tắt sách, qty, giá
  - Form nhập:
    - Địa chỉ giao hàng
    - Số điện thoại
    - Phương thức thanh toán (Credit Card)
- [ ] Click "Place Order" / "Đặt hàng"
- [ ] **Backend xảy ra**:
  1. `order-service` tạo Order (status="pending")
  2. `pay-service` reserve thanh toán (status="reserved")
  3. `ship-service` reserve shipment (status="pending")
  4. Trả về Order ID + trạng thái
- [ ] **Kết quả**:
  - [ ] Hiển thị Order ID (vd: "Order #12345")
  - [ ] Chuyển tới trang order detail `/orders/{order_id}/`
  - [ ] Giỏ hàng → trống
  - [ ] Customer có thể xem order trong "My Orders"

---

### 1.7 Theo dõi đơn hàng
- [ ] Click "My Orders" hoặc vào `/orders/`
- [ ] Danh sách đơn hàng của khách:
  - Order ID, ngày tạo, tổng tiền, status
- [ ] Click 1 đơn → `/orders/{order_id}/` chi tiết:
  - **Order Info**: ID, ngày, khách, địa chỉ
  - **Items**: Danh sách sách, qty, giá
  - **Payment Status**: reserved → confirmed (khi manager confirm)
  - **Shipping Status**: pending → processing → shipped → delivered

---

### 1.8 Thanh toán - Trạng thái payment
- [ ] Sau checkout, payment status = "reserved"
- [ ] **Manager confirm**:
  - Manager vào `/manager/` → "Payments"
  - Tìm order → Click "Confirm Payment"
  - Status: reserved → confirmed
- [ ] Khách xem lại order → payment = confirmed
- [ ] **Demo flow**:
  ```
  Customer checkout 
    ↓
  Payment reserved (chờ manager)
    ↓
  Manager confirm
    ↓
  Payment confirmed (khách thấy)
    ↓
  (optional) Mark as completed
  ```

---

### 1.9 Giao hàng - Theo dõi Shipment
- [ ] Sau checkout, shipment status = "pending"
- [ ] **Staff update** (tại `/staff/shipments/`):
  - pending → processing (đóng gói)
  - processing → shipped (gửi đi)
  - shipped → delivered (khách nhận)
- [ ] **Khách xem** order chi tiết:
  - Shipping status cập nhật real-time
  - Thấy "Your order is shipped!" khi status=shipped
  - Thấy "Delivered!" khi status=delivered

---

### 1.10 Đánh giá và bình luận sách
- [ ] Điều kiện: Khách phải đã mua sách này (order delivered)
- [ ] Từ trang sách `/books/{book_id}/`:
  - Scroll xuống "Reviews"
  - Click "Write a Review" (nếu đủ điều kiện)
  - Form:
    - ⭐ Số sao (1-5)
    - 📝 Tiêu đề review
    - 💬 Nội dung chi tiết
- [ ] Click "Post Review"
- [ ] **Backend**:
  - `comment-rate-service` lưu review
  - Tính lại đánh giá trung bình sách
- [ ] **Kết quả**:
  - Review hiển thị ở trang sách
  - Đánh giá trung bình cập nhật
  - Review có thể xóa hoặc chỉnh sửa (chủ sở hữu)

---

### 1.11 Nhận gợi ý sách (Recommendation)
- [ ] Từ Customer Dashboard hoặc `/recommendations/`
- [ ] Xem gợi ý sách dựa trên:
  - Sách bạn đã mua
  - Sách có rating cao
  - Sách trending
- [ ] **Backend**:
  - `recommender-ai-service` read order history
  - Read ratings từ reviews
  - Tính similarity, suggest top N sách
- [ ] **Demo**: Nếu mua sách Programming → recommend sách khác về Programming

---

## 🎯 PHẦN 2: STAFF (Quản lý vận hành)

### 2.1 Đăng nhập Staff
- [ ] Truy cập `/staff/` hoặc click "Staff Login"
- [ ] Nhập email: "staff@example.com" (từ seed_data)
- [ ] Vào Staff Dashboard → Xem menu quản lý

---

### 2.2 Quản lý sách
- [ ] **Danh sách sách**: `/staff/books/`
  - [ ] Xem tất cả sách (bảng)
  - [ ] Mỗi hàng: ID, tên, tác giả, giá, stock, action (Edit/Delete)

- [ ] **Tạo sách mới**: Click "New Book" → `/staff/books/create/`
  - [ ] Form:
    - Tên: "Microservices Patterns"
    - Tác giả: "Chris Richardson"
    - Giá: 45.00
    - Stock: 20
    - Danh mục: "Programming"
  - [ ] Click "Create"
  - [ ] **Kết quả**: Sách hiển thị ở `/books/` cho khách hàng

- [ ] **Chỉnh sửa sách**: Click "Edit" trên một sách
  - [ ] Thay đổi giá, stock, mô tả
  - [ ] Click "Update"
  - [ ] **Verification**: Giá mới hiển thị ở `/books/`

- [ ] **Xóa sách**: Click "Delete"
  - [ ] Xác nhận
  - [ ] Sách bị xóa khỏi hệ thống
  - [ ] Không hiển thị ở `/books/`

---

### 2.3 Quản lý danh mục (Category)
- [ ] **Danh sách**: `/staff/categories/`
- [ ] **Tạo danh mục**:
  - [ ] Tên: "Philosophy"
  - [ ] Mô tả: "Books about life and thinking"
  - [ ] Click "Create"

- [ ] **Chỉnh sửa/Xóa**: Tương tự sách

---

### 2.4 Xem danh sách khách hàng
- [ ] `/staff/customers/` — Bảng khách:
  - [ ] ID, tên, email, ngày đăng ký, số đơn
  - [ ] Click khách → chi tiết:
    - Tên, email, address (nếu có)
    - Danh sách đơn hàng
    - Số tiền đã mua

---

### 2.5 Quản lý đơn hàng
- [ ] **Danh sách đơn**: `/staff/orders/`
  - [ ] Xem tất cả đơn (từ tất cả khách)
  - [ ] Cột: Order ID, khách hàng, ngày, tổng tiền, payment status, shipping status

- [ ] **Chi tiết đơn**: Click order → `/staff/orders/{order_id}/`
  - [ ] Khách hàng, địa chỉ, sách, qty, giá
  - [ ] Payment status và button "Confirm Payment" (if reserved)
  - [ ] Shipping status và button "Update Status"

---

### 2.6 Quản lý thanh toán
- [ ] `/staff/payments/` — Danh sách payment:
  - [ ] ID, Order, Amount, Status (reserved/confirmed/completed)
  - [ ] Click payment → chi tiết số tiền, order, customer

---

### 2.7 Quản lý giao hàng
- [ ] `/staff/shipments/` — Danh sách shipment:
  - [ ] ID, Order, Address, Status (pending/processing/shipped/delivered)

- [ ] **Cập nhật status**:
  - [ ] Click shipment → "Update Status"
  - [ ] pending → processing
  - [ ] processing → shipped
  - [ ] shipped → delivered
  - [ ] **Verification**: Khách xem order → shipment status cập nhật

---

## 🎯 PHẦN 3: MANAGER (Quản trị)

### 3.1 Đăng nhập Manager
- [ ] Truy cập `/manager/`
- [ ] Nhập email: "manager@example.com" (từ seed_data)
- [ ] Vào Manager Dashboard

---

### 3.2 Dashboard KPI
- [ ] Hiển thị:
  - [ ] 📊 Total Books: số sách trong hệ
  - [ ] 👥 Total Customers: số khách
  - [ ] 📦 Total Orders: số đơn tất cả
  - [ ] 💰 Confirmed Revenue: tổng tiền đã xác nhận
  - [ ] ⏳ Pending Orders: số đơn chờ xử lý
  - [ ] 💳 Pending Payments: số thanh toán chờ confirm

- [ ] **Biểu đồ** (nếu có):
  - [ ] Revenue over time
  - [ ] Top 5 books by sales
  - [ ] Order status distribution

---

### 3.3 Quản lý thanh toán (Manager)
- [ ] `/manager/payments/` — Danh sách thanh toán
  - [ ] Filter: reserved, confirmed, completed, failed
  - [ ] Click payment → "Confirm Payment"
  - [ ] Status: reserved → confirmed
  - [ ] **Verification**: Khách xem order → payment = confirmed

---

### 3.4 Quản lý Staff
- [ ] `/manager/staff/` — Danh sách staff
  - [ ] Xem tất cả staff
  - [ ] Thêm staff mới (nếu có form)
  - [ ] Xóa staff

---

### 3.5 Xem báo cáo
- [ ] **Sales Report**: Doanh thu theo ngày/tháng
- [ ] **Top Products**: Sách bán chạy nhất
- [ ] **Customer Analytics**: Khách hàng mới, repeat customers

---

## 🎯 PHẦN 4: KIẾN TRÚC & GỌI CHỨC NĂNG

### 4.1 Service interaction — REST (Assignment 05)

#### Flow 1: Đăng ký khách hàng
```
POST /customers/ 
  api-gateway → customer-service
    ↓ auto-call
  cart-service (POST /carts/)
    ↓
  Response: {customer_id, cart_id}
```
- [ ] Demo bằng Curl:
  ```bash
  curl -X POST http://localhost:8000/customers/ \
    -H "Content-Type: application/json" \
    -d '{"name":"Test User","email":"test@test.com"}'
  ```
- [ ] Xác nhận: Customer + Cart được tạo

#### Flow 2: Thêm sách vào giỏ
```
POST /cart-items/
  cart-service → book-service (GET /books/{id}/)
    ↓ validate book exists
    ↓ save CartItem
  Response: {cart_item_id, book_id, qty}
```
- [ ] Demo bằng Curl:
  ```bash
  curl -X POST http://localhost:8003/cart-items/ \
    -d '{"cart_id":1,"book_id":1,"quantity":2}'
  ```

#### Flow 3: Checkout → Order → Payment → Shipment
```
POST /orders/
  order-service:
    → create Order (status=pending)
    → call pay-service (POST /payments/reserve/) → status=reserved
    → call ship-service (POST /shipments/reserve/) → status=pending
    → Response: {order_id, payment_status, shipping_status}
```
- [ ] Demo: Khách checkout → thấy Order ID + status

---

### 4.2 Database per service
- [ ] Mỗi service có database riêng:
  - [ ] customer_db → customer-service
  - [ ] book_db → book-service
  - [ ] cart_db → cart-service
  - [ ] order_db → order-service
  - [ ] pay_db → pay-service
  - [ ] ship_db → ship-service

- [ ] **Demo**: SSH vào container, query database:
  ```bash
  docker exec -it bookstore-customer-db mysql -ucustomer_user -pcustomer_pass customer_db
  mysql> SELECT * FROM app_customer;
  mysql> SELECT * FROM app_cart;
  ```

---

### 4.3 API Gateway routing
- [ ] Tất cả request từ client đi qua `api-gateway` (port 8000)
- [ ] Gateway route đến service tương ứng:
  ```
  /customers/ → customer-service:8001
  /books/ → book-service:8002
  /cart-items/ → cart-service:8003
  /orders/ → order-service:8004
  ...
  ```
- [ ] **Demo**: Kiểm tra logs api-gateway:
  ```bash
  docker logs bookstore-api-gateway
  # Xem request đến gateway
  ```

---

## 🎯 PHẦN 5: KỊCH BẢN DEMO HOÀN CHỈNH

### Kịch bản 1: Customer Journey (10-15 phút)

**Mục tiêu**: Hiển thị toàn bộ từ đăng ký đến nhận hàng.

1. **Khởi động hệ thống**:
   ```bash
   docker-compose up --build  # 30-60 giây
   python scripts/seed_data.py # seed dữ liệu
   ```

2. **Bước 1 - Đăng ký** (1 phút):
   - Mở `http://localhost:8000`
   - Click "Sign Up"
   - Nhập: `name="Demo Customer"`, `email="demo@test.com"`
   - Click "Register"
   - ✓ Xác nhận: Customer + Cart tạo thành công

3. **Bước 2 - Duyệt sách** (1 phút):
   - Click "Books"
   - Xem danh sách ~10 cuốn sách
   - Click 1 sách → xem chi tiết (tác giả, giá, review)

4. **Bước 3 - Thêm giỏ hàng** (1 phút):
   - Từ trang sách, nhập qty=2
   - Click "Add to Cart"
   - ✓ Xác nhận: Sách thêm vào giỏ

5. **Bước 4 - Quản lý giỏ hàng** (2 phút):
   - Click "My Cart"
   - Xem giỏ: 2 sách, tính tổng tiền
   - Cập nhật qty → 3
   - ✓ Tổng tiền thay đổi
   - Xóa 1 sách
   - ✓ Sách bị xóa

6. **Bước 5 - Checkout** (2 phút):
   - Click "Checkout"
   - Nhập địa chỉ: "123 Demo St"
   - Click "Place Order"
   - ✓ Xác nhận: Order ID hiển thị, payment reserved, shipping pending

7. **Bước 6 - Manager confirm thanh toán** (2 phút):
   - Mở tab mới: `http://localhost:8000/manager/`
   - Đăng nhập: "manager@example.com"
   - Vào "Payments"
   - Tìm order vừa tạo → Click "Confirm Payment"
   - ✓ Status: reserved → confirmed
   - Quay lại tab khách → Refresh order → payment = confirmed

8. **Bước 7 - Staff updated shipment** (2 phút):
   - Mở tab mới: `/staff/`
   - Đăng nhập: "staff@example.com"
   - Vào "Shipments"
   - Tìm order → "Update Status"
   - pending → processing → shipped → delivered
   - ✓ Theo dõi mỗi lần cập nhật
   - Quay lại tab khách → order status cập nhật

9. **Bước 8 - Đánh giá sách** (2 phút):
   - (Nếu order delivered)
   - Từ `/books/{id}/` → "Write a Review"
   - Chọn ⭐ 5, viết "Sách rất hay!"
   - Click "Post Review"
   - ✓ Review hiển thị, đánh giá trung bình cập nhật

**Tổng thời gian**: ~15 phút

---

### Kịch bản 2: Staff Management (10 phút)

**Mục tiêu**: Hiển thị quản lý kho, khách hàng, đơn hàng.

1. **Đăng nhập Staff**:
   - `/staff/` → "staff@example.com"

2. **Quản lý sách**:
   - `/staff/books/` → Xem danh sách
   - Click "New Book" → Tạo sách mới ("New Book Title", $29.99, stock=30)
   - ✓ Sách hiển thị ở `/books/`
   - Click "Edit" → Thay đổi giá → $24.99
   - ✓ Giá cập nhật
   - Click "Delete" → Xóa sách
   - ✓ Sách bị xóa

3. **Quản lý khách hàng**:
   - `/staff/customers/` → Xem danh sách khách
   - Click 1 khách → Xem chi tiết, danh sách đơn

4. **Quản lý đơn hàng**:
   - `/staff/orders/` → Xem tất cả đơn
   - Click 1 đơn → Xem chi tiết, items, giá
   - Click "Confirm Payment" (nếu trạng thái cho phép)

5. **Quản lý shipment**:
   - `/staff/shipments/` → Xem danh sách
   - Click shipment → "Update Status"
   - pending → processing → shipped → delivered

**Tổng thời gian**: ~10 phút

---

### Kịch bản 3: Manager Dashboard (5-10 phút)

**Mục tiêu**: Hiển thị overview & analytics.

1. **Đăng nhập Manager**:
   - `/manager/` → "manager@example.com"

2. **Xem Dashboard KPI**:
   - [ ] Total Books, Customers, Orders
   - [ ] Revenue, Pending Orders
   - [ ] Biểu đồ (nếu có)

3. **Confirm Payment**:
   - `/manager/payments/` → Xem danh sách
   - Status = reserved → Click "Confirm"
   - Status → confirmed

4. **Xem Staff**:
   - `/manager/staff/` → Danh sách staff

**Tổng thời gian**: ~5-10 phút

---

## 🎯 PHẦN 6: DEMO API VỚI POSTMAN / CURL

### 6.1 Danh sách tất cả endpoint

#### Customer Service (8001)
```bash
# Danh sách khách
curl http://localhost:8001/customers/

# Đăng ký
curl -X POST http://localhost:8001/customers/ \
  -H "Content-Type: application/json" \
  -d '{"name":"John","email":"john@test.com"}'

# Chi tiết khách
curl http://localhost:8001/customers/1/

# Cập nhật
curl -X PUT http://localhost:8001/customers/1/ \
  -d '{"name":"John Updated"}'

# Xóa
curl -X DELETE http://localhost:8001/customers/1/
```

#### Book Service (8002)
```bash
# Danh sách sách
curl http://localhost:8002/books/

# Tạo sách (staff)
curl -X POST http://localhost:8002/books/ \
  -d '{
    "title":"New Book",
    "author":"Author Name",
    "price":29.99,
    "stock":20,
    "catalog_id":1
  }'

# Chi tiết sách
curl http://localhost:8002/books/1/

# Cập nhật
curl -X PUT http://localhost:8002/books/1/ \
  -d '{"price":24.99,"stock":30}'

# Xóa
curl -X DELETE http://localhost:8002/books/1/
```

#### Cart Service (8003)
```bash
# Tạo giỏ
curl -X POST http://localhost:8003/carts/ \
  -d '{"customer_id":1}'

# Xem giỏ
curl http://localhost:8003/carts/1/

# Thêm sách
curl -X POST http://localhost:8003/cart-items/ \
  -d '{
    "cart_id":1,
    "book_id":1,
    "quantity":2
  }'

# Cập nhật qty
curl -X PUT http://localhost:8003/cart-items/1/ \
  -d '{"quantity":3}'

# Xóa
curl -X DELETE http://localhost:8003/cart-items/1/
```

#### Order Service (8004)
```bash
# Danh sách đơn
curl http://localhost:8004/orders/

# Tạo đơn (checkout)
curl -X POST http://localhost:8004/orders/ \
  -d '{
    "customer_id":1,
    "cart_id":1,
    "shipping_address":"123 Main St",
    "payment_method":"credit_card"
  }'

# Chi tiết đơn
curl http://localhost:8004/orders/1/
```

#### Payment Service (8005)
```bash
# Danh sách thanh toán
curl http://localhost:8005/payments/

# Reserve (internal)
curl -X POST http://localhost:8005/payments/reserve/ \
  -d '{"order_id":1,"amount":99.99}'

# Confirm
curl -X PUT http://localhost:8005/payments/1/confirm/
```

#### Shipping Service (8006)
```bash
# Danh sách shipment
curl http://localhost:8006/shipments/

# Reserve (internal)
curl -X POST http://localhost:8006/shipments/reserve/ \
  -d '{
    "order_id":1,
    "address":"123 Main St",
    "phone":"0901234567"
  }'

# Cập nhật status
curl -X PUT http://localhost:8006/shipments/1/ \
  -d '{"status":"shipped"}'
```

#### Review Service (8007)
```bash
# Danh sách review
curl http://localhost:8007/reviews/

# Review của sách
curl http://localhost:8007/reviews/?book_id=1

# Viết review
curl -X POST http://localhost:8007/reviews/ \
  -d '{
    "customer_id":1,
    "book_id":1,
    "rating":5,
    "title":"Great!",
    "content":"Excellent book"
  }'
```

#### Recommender Service (8008)
```bash
# Gợi ý cho khách
curl http://localhost:8008/recommendations/?customer_id=1
```

#### Catalog Service (8011)
```bash
# Danh sách danh mục
curl http://localhost:8011/categories/

# Tạo danh mục
curl -X POST http://localhost:8011/categories/ \
  -d '{"name":"Programming","description":"..."}'

# Chi tiết
curl http://localhost:8011/categories/1/
```

---

## ✅ CHECKLIST FINALE — Chuẩn bị Demo

Trước khi demo, đảm bảo:

- [ ] **Hệ thống khởi động**:
  - [ ] `docker-compose up --build` ✓
  - [ ] Tất cả container healthy ✓
  - [ ] `python scripts/seed_data.py` ✓

- [ ] **Dữ liệu mẫu có**:
  - [ ] Danh mục sách (3+) ✓
  - [ ] Sách (10+) ✓
  - [ ] Khách hàng (3+) ✓
  - [ ] Đơn hàng mẫu ✓

- [ ] **Giao diện web hoạt động**:
  - [ ] `http://localhost:8000` — OK ✓
  - [ ] Danh sách sách load ✓
  - [ ] Form đăng ký hoạt động ✓

- [ ] **Các service đều chạy**:
  - [ ] Port 8001, 8002, 8003, 8004, 8005, 8006, 8007, 8008, 8011 ✓
  - [ ] Database tất cả initialize ✓

- [ ] **Kịch bản demo chuẩn bị**:
  - [ ] Kịch bản 1: Customer Journey ✓
  - [ ] Kịch bản 2: Staff Management ✓
  - [ ] Kịch bản 3: Manager Dashboard ✓
  - [ ] Có sẵn Postman / curl command ✓

- [ ] **Backup dữ liệu**:
  - [ ] Nếu demo fail, có thể reset nhanh ✓

---

## 💡 Lời khuyên Demo

1. **Tập trung**: Demo từng phần, không nên quá nhanh.
2. **Giải thích**: Nói rõ mỗi bước đang làm gì (khách nhìn gì, backend gợi ý gì).
3. **Tương tác**: Cho người xem thao tác (họ click, họ nhập).
4. **Verify**: Sau mỗi hành động, xác nhận kết quả (kiểm tra data, logs, v.v.).
5. **Fail gracefully**: Nếu có sự cố, giải thích nguyên nhân, fix, rồi tiếp tục.

---

**Chúc bạn demo thành công! 🎉**
