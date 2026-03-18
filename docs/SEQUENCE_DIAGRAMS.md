# 📊 SƠ ĐỒ TUẦN TỰ CHI TIẾT - BOOKSTORE MICROSERVICE

Tài liệu này mô tả chi tiết quy trình của từng service trong hệ thống BookStore gồm 11 services + API Gateway.

---

## 📌 DANH MỤC SERVICES

1. **BOOK SERVICE** - Quản lý sách
2. **CATALOG SERVICE** - Quản lý danh mục
3. **CART SERVICE** - Giỏ hàng (gọi book-service)
4. **CUSTOMER SERVICE** - Khách hàng (gọi cart-service)
5. **ORDER SERVICE** - Đơn hàng (gọi pay + ship-service) ⭐ SAG PATTERN
6. **PAYMENT SERVICE** - Thanh toán (3 trạng thái)
7. **SHIPMENT SERVICE** - Vận chuyển (3 trạng thái)
8. **COMMENT-RATE SERVICE** - Đánh giá sách
9. **MANAGER SERVICE** - Quản lý nhân viên quản lý
10. **STAFF SERVICE** - Nhân viên bán hàng
11. **RECOMMENDER-AI SERVICE** - Gợi ý sách thông minh ⭐
12. **API GATEWAY** - Proxy & Template Engine

---

## 1️⃣ BOOK SERVICE

### Flow cơ bản:
```
HTTP Request (GET /books/)
         ↓
  [urls.py] → path("books/", BookListCreate.as_view())
         ↓
  [views.py] → BookListCreate.get(request)
         ↓
  [models.py] → Book.objects.all()
         ↓
  [Database] → SELECT * FROM app_book
         ↓
  [serializers.py] → BookSerializer(books, many=True)
         ↓
  [Response] → JSON [{id, title, author, price, stock, ...}]
```

### Endpoints:

| Phương thức | URL | Class.method | Hành động |
|-------------|-----|--------------|----------|
| GET | `/books/` | `BookListCreate.get()` | Lấy tất cả sách |
| POST | `/books/` | `BookListCreate.post()` | Tạo sách mới |
| GET | `/books/<id>/` | `BookDetail.get()` | Lấy 1 sách |
| PUT | `/books/<id>/` | `BookDetail.put()` | Cập nhật sách |
| DELETE | `/books/<id>/` | `BookDetail.delete()` | Xóa sách |

### Files liên quan:
- `book-service/app/urls.py` - Định tuyến
- `book-service/app/views.py` - Logic xử lý
- `book-service/app/models.py` - Model Book
- `book-service/app/serializers.py` - BookSerializer

---

## 2️⃣ CATALOG SERVICE

### Flow cơ bản:
```
HTTP Request (POST /categories/)
         ↓
  [urls.py] → path("categories/", CategoryListCreate.as_view())
         ↓
  [views.py] → CategoryListCreate.post(request)
         ↓
  [serializers.py] → CategorySerializer(data=request.data)
         ↓
  Validate dữ liệu
         ↓
  [models.py] → Category.objects.create()
         ↓
  [Database] → INSERT INTO app_category VALUES (...)
         ↓
  [Response] → JSON {id, name, description, ...} + 201 Created
```

### Endpoints:

| Phương thức | URL | Class.method | Hành động |
|-------------|-----|--------------|----------|
| GET | `/categories/` | `CategoryListCreate.get()` | Lấy danh mục |
| POST | `/categories/` | `CategoryListCreate.post()` | Tạo danh mục |
| GET | `/categories/<id>/` | `CategoryDetail.get()` | Lấy 1 danh mục |
| PUT | `/categories/<id>/` | `CategoryDetail.put()` | Cập nhật danh mục |
| DELETE | `/categories/<id>/` | `CategoryDetail.delete()` | Xóa danh mục |

### Files liên quan:
- `catalog-service/app/urls.py`
- `catalog-service/app/views.py`
- `catalog-service/app/models.py` - Category model
- `catalog-service/app/serializers.py` - CategorySerializer

---

## 3️⃣ CART SERVICE (Gọi book-service)

### Quy trình thêm item vào giỏ:

```
Client
  ↓
POST /cart-items/ {book_id: 5, quantity: 2}
  ↓
[views.py] CartItemCreate.post()
  ↓
Lấy book_id từ request.data
  ↓
[views.py] requests.get(BOOK_SERVICE_URL + "/books/5/") → timeout=5s
  ↓
book-service validate & return 200
  ↓
[serializers.py] CartItemSerializer(data) → Validate
  ↓
[models.py] CartItem.objects.create()
  ↓
[Database] INSERT INTO CartItem
  ↓
[serializers.py] CartItemSerializer(item)
  ↓
Response 201 Created {id, cart_id, book_id, quantity}
```

### Endpoints:

| Phương thức | URL | Class.method | Ghi chú |
|-------------|-----|--------------|--------|
| POST | `/carts/` | `CartCreate.post()` | Tạo giỏ |
| GET | `/carts/<customer_id>/` | `CartDetail.get()` | Lấy giỏ |
| POST | `/cart-items/` | `CartItemCreate.post()` | **Validate sách từ book-service** |
| PUT | `/cart-items/<id>/` | `CartItemDetail.put()` | Update item |
| DELETE | `/cart-items/<id>/` | `CartItemDetail.delete()` | Xóa item |

### Files liên quan:
- `cart-service/app/urls.py`
- `cart-service/app/views.py` - **Gọi BOOK_SERVICE_URL + requests.get()**
- `cart-service/app/models.py` - Cart, CartItem
- `cart-service/app/serializers.py` - CartSerializer, CartItemSerializer

### Key Code:
```python
BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")

class CartItemCreate(APIView):
    def post(self, request) -> Response:
        book_id = request.data.get("book_id")
        
        # VALIDATE BOOK EXISTS
        try:
            resp = requests.get(f"{BOOK_SERVICE_URL}/books/{book_id}/", timeout=5)
            resp.raise_for_status()
        except requests.RequestException:
            return Response(
                {"error": "Book not found or book-service unavailable"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        
        serializer = CartItemSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

---

## 4️⃣ CUSTOMER SERVICE (Gọi cart-service)

### Quy trình tạo khách hàng:

```
Client
  ↓
POST /customers/ {name, email, ...}
  ↓
[views.py] CustomerListCreate.post()
  ↓
[serializers.py] CustomerSerializer(data) → Validate
  ↓
[models.py] Customer.objects.create()
  ↓
[Database] INSERT INTO Customer → Customer(id=1)
  ↓
[views.py] requests.post(CART_SERVICE_URL + "/carts/", {customer_id: 1})
  ↓
cart-service CREATE CART (không block nếu thất bại)
  ↓
[Response] 201 Created {id, name, email, ...}
```

### Endpoints:

| Phương thức | URL | Class.method | Ghi chú |
|-------------|-----|--------------|--------|
| GET | `/customers/` | `CustomerListCreate.get()` | Danh sách KH |
| POST | `/customers/` | `CustomerListCreate.post()` | **Tạo KH + Tự động tạo giỏ** |
| GET | `/customers/<id>/` | `CustomerDetail.get()` | Lấy 1 KH |
| PUT | `/customers/<id>/` | `CustomerDetail.put()` | Cập nhật |
| DELETE | `/customers/<id>/` | `CustomerDetail.delete()` | Xóa |

### Files liên quan:
- `customer-service/app/urls.py`
- `customer-service/app/views.py` - **Gọi CART_SERVICE_URL + requests.post()**
- `customer-service/app/models.py` - Customer
- `customer-service/app/serializers.py` - CustomerSerializer

### Key Code:
```python
CART_SERVICE_URL = os.environ.get("CART_SERVICE_URL", "http://cart-service:8000")

class CustomerListCreate(APIView):
    def post(self, request) -> Response:
        serializer = CustomerSerializer(data=request.data)
        if serializer.is_valid():
            customer = serializer.save()
            
            # AUTO-CREATE CART FOR NEW CUSTOMER
            try:
                resp = requests.post(
                    f"{CART_SERVICE_URL}/carts/",
                    json={"customer_id": customer.id},
                    timeout=5,
                )
                resp.raise_for_status()
            except requests.RequestException:
                pass  # Don't block customer creation
                
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

---

## 5️⃣ ORDER SERVICE (SAG PATTERN - Gọi pay + ship)

### 🔴 QUAY TRỊ PHỨC TẠP NHẤT - SAGA CHOREOGRAPHY PATTERN

```
Client
  ↓
POST /orders/
{
  customer_id: 1,
  items: [{book_id, qty, unit_price}, ...],
  payment_method: CARD,
  shipping_address: "..."
}
  ↓
[views.py] OrderListCreate.post()
  ↓
Validate required fields
  ↓
[models.py] Order.objects.create(customer_id, status='PENDING')
  ↓ 
Insert OrderItems → Tính total_amount
  ↓
[views.py] requests.post(PAY_SERVICE_URL + "/payments/reserve/", {...})
  ↓
  ❌ IF PAYMENT FAILS
    └─→ [models.py] order.status = 'CANCELLED'
         └─→ Response 502 Bad Gateway
  ✅ IF PAYMENT OK
    └─→ Payment(id=10, status='RESERVED')
         ↓
        [views.py] requests.post(SHIP_SERVICE_URL + "/shipments/reserve/", {...})
         ↓
         ❌ IF SHIPMENT FAILS
           └─→ [models.py] order.status = 'CANCELLED'
                ↓
               COMPENSATION: requests.post(PAY_SERVICE_URL + "/payments/10/cancel/")
                ↓
                Response 502 Bad Gateway
         ✅ IF SHIPMENT OK
           └─→ Shipment(id=20, status='RESERVED')
                ↓
               [models.py] order.status = 'CONFIRMED'
                ↓
               [serializers.py] OrderSerializer(order)
                ↓
               Response 201 Created
```

### Endpoints:

| Phương thức | URL | Class.method | Ghi chú |
|-------------|-----|--------------|--------|
| GET | `/orders/` | `OrderListCreate.get()` | Danh sách đơn |
| POST | `/orders/` | `OrderListCreate.post()` | **Saga: pay + ship** |
| GET | `/orders/<id>/` | `OrderDetail.get()` | Lấy 1 đơn |
| PUT | `/orders/<id>/status/` | `OrderStatusUpdate.put()` | Update status |

### Files liên quan:
- `order-service/app/urls.py`
- `order-service/app/views.py` - **Saga logic với compensation**
- `order-service/app/models.py` - Order, OrderItem
- `order-service/app/serializers.py` - OrderSerializer

### Key Code:
```python
PAY_SERVICE_URL = os.environ.get("PAY_SERVICE_URL", "http://pay-service:8000")
SHIP_SERVICE_URL = os.environ.get("SHIP_SERVICE_URL", "http://ship-service:8000")

class OrderListCreate(APIView):
    def post(self, request) -> Response:
        # 1. Create Order
        order = Order.objects.create(customer_id=customer_id, status="PENDING")
        
        # 2. Create OrderItems & calculate total
        for item in items_data:
            OrderItem.objects.create(order=order, ...)
        
        # 3. Call pay-service RESERVE
        try:
            pay_resp = requests.post(
                f"{PAY_SERVICE_URL}/payments/reserve/",
                json={"order_id": order.id, "amount": str(total_amount), ...},
                timeout=5,
            )
            pay_resp.raise_for_status()
        except requests.RequestException:
            order.status = "CANCELLED"
            order.save()
            return Response({"error": "Payment service unavailable"}, status=502)
        
        # 4. Call ship-service RESERVE
        try:
            ship_resp = requests.post(
                f"{SHIP_SERVICE_URL}/shipments/reserve/",
                json={"order_id": order.id, "address": shipping_address},
                timeout=5,
            )
            ship_resp.raise_for_status()
        except requests.RequestException:
            order.status = "CANCELLED"
            order.save()
            # COMPENSATION: Cancel payment
            try:
                pay_data = pay_resp.json()
                requests.post(f"{PAY_SERVICE_URL}/payments/{pay_data['id']}/cancel/", timeout=5)
            except:
                pass
            return Response({"error": "Shipping service unavailable"}, status=502)
        
        # 5. Confirm order
        order.status = "CONFIRMED"
        order.save()
        return Response(OrderSerializer(order).data, status=201)
```

---

## 6️⃣ PAYMENT SERVICE (3 TRẠNG THÁI)

### Vòng đời thanh toán:

```
1️⃣ RESERVE
order-service POST /payments/reserve/
    ↓
PaymentReserve.post()
    ↓
[models.py] Payment.objects.create(status='RESERVED')
    ↓
[Response] 201 Created

2️⃣ CONFIRM (nếu order thành công)
order-service POST /payments/<id>/confirm/
    ↓
PaymentConfirm.post()
    ↓
[models.py] payment.status = 'CONFIRMED' → save()
    ↓
[Response] 200 OK

3️⃣ CANCEL (Compensation nếu order thất bại)
order-service POST /payments/<id>/cancel/
    ↓
PaymentCancel.post()
    ↓
[models.py] payment.status = 'CANCELLED' → save()
    ↓
[Response] 200 OK
```

### Endpoints:

| Phương thức | URL | Class.method | Trạng thái |
|-------------|-----|--------------|----------|
| POST | `/payments/reserve/` | `PaymentReserve.post()` | RESERVED |
| POST | `/payments/<id>/confirm/` | `PaymentConfirm.post()` | CONFIRMED |
| POST | `/payments/<id>/cancel/` | `PaymentCancel.post()` | CANCELLED |
| GET | `/payments/<order_id>/` | `PaymentByOrder.get()` | Lấy thanh toán |

### Files liên quan:
- `pay-service/app/urls.py`
- `pay-service/app/views.py`
- `pay-service/app/models.py` - Payment
- `pay-service/app/serializers.py` - PaymentSerializer

---

## 7️⃣ SHIPMENT SERVICE (3 TRẠNG THÁI)

### Vòng đời vận chuyển:

```
1️⃣ RESERVE
order-service POST /shipments/reserve/
    ↓
ShipmentReserve.post()
    ↓
[models.py] Shipment.objects.create(status='RESERVED')
    ↓
[Response] 201 Created

2️⃣ CONFIRM (nếu order thành công)
order-service POST /shipments/<id>/confirm/
    ↓
ShipmentConfirm.post()
    ↓
[models.py] shipment.status = 'SHIPPED' → save()
    ↓
[Response] 200 OK

3️⃣ CANCEL (Compensation nếu order thất bại)
order-service POST /shipments/<id>/cancel/
    ↓
ShipmentCancel.post()
    ↓
[models.py] shipment.status = 'CANCELLED' → save()
    ↓
[Response] 200 OK
```

### Endpoints:

| Phương thức | URL | Class.method | Trạng thái |
|-------------|-----|--------------|----------|
| POST | `/shipments/reserve/` | `ShipmentReserve.post()` | RESERVED |
| POST | `/shipments/<id>/confirm/` | `ShipmentConfirm.post()` | SHIPPED |
| POST | `/shipments/<id>/cancel/` | `ShipmentCancel.post()` | CANCELLED |
| GET | `/shipments/<order_id>/` | `ShipmentByOrder.get()` | Lấy VĐ |

### Files liên quan:
- `ship-service/app/urls.py`
- `ship-service/app/views.py`
- `ship-service/app/models.py` - Shipment
- `ship-service/app/serializers.py` - ShipmentSerializer

---

## 8️⃣ COMMENT-RATE SERVICE (ĐƠNDONC LẬP)

### Quy trình đơn giản - Không gọi service khác:

```
Client
  ↓
POST /reviews/ {customer_id, book_id, rating: 5, comment: "..."}
  ↓
[views.py] ReviewCreate.post()
  ↓
[serializers.py] ReviewSerializer(data) → Validate rating (1-5)
  ↓
[models.py] Review.objects.create()
  ↓
[Database] INSERT INTO Review
  ↓
[Response] 201 Created
```

### Endpoints:

| Phương thức | URL | Class.method | Hành động |
|-------------|-----|--------------|----------|
| POST | `/reviews/` | `ReviewCreate.post()` | Tạo đánh giá |
| GET | `/reviews/book/<id>/` | `ReviewsByBook.get()` | Đánh giá theo sách |
| GET | `/reviews/customer/<id>/` | `ReviewsByCustomer.get()` | Đánh giá theo KH |
| DELETE | `/reviews/<id>/` | `ReviewDelete.delete()` | Xóa đánh giá |

### Files liên quan:
- `comment-rate-service/app/urls.py`
- `comment-rate-service/app/views.py`
- `comment-rate-service/app/models.py` - Review
- `comment-rate-service/app/serializers.py` - ReviewSerializer

---

## 9️⃣ MANAGER SERVICE (ĐƠNDONC LẬP)

### CRUD đơn giản:

```
HTTP Request (POST /managers/)
  ↓
[urls.py] path("managers/", ManagerListCreate.as_view())
  ↓
[views.py] ManagerListCreate.post()
  ↓
[serializers.py] ManagerSerializer(data) → Validate
  ↓
[models.py] Manager.objects.create()
  ↓
[Database] INSERT INTO Manager
  ↓
[Response] 201 Created
```

### Endpoints:

| Phương thức | URL | Class.method |
|-------------|-----|--------------|
| GET | `/managers/` | `ManagerListCreate.get()` |
| POST | `/managers/` | `ManagerListCreate.post()` |
| GET | `/managers/<id>/` | `ManagerDetail.get()` |
| PUT | `/managers/<id>/` | `ManagerDetail.put()` |
| DELETE | `/managers/<id>/` | `ManagerDetail.delete()` |

### Files liên quan:
- `manager-service/app/urls.py`
- `manager-service/app/views.py`
- `manager-service/app/models.py` - Manager
- `manager-service/app/serializers.py` - ManagerSerializer

---

## 🔟 STAFF SERVICE (ĐƠNDONC LẬP)

### CRUD đơn giản:

```
HTTP Request (GET /staff/)
  ↓
[urls.py] path("staff/", StaffListCreate.as_view())
  ↓
[views.py] StaffListCreate.get()
  ↓
[models.py] Staff.objects.all()
  ↓
[Database] SELECT * FROM Staff
  ↓
[serializers.py] StaffSerializer(staff, many=True)
  ↓
[Response] 200 OK JSON
```

### Endpoints:

| Phương thức | URL | Class.method |
|-------------|-----|--------------|
| GET | `/staff/` | `StaffListCreate.get()` |
| POST | `/staff/` | `StaffListCreate.post()` |
| GET | `/staff/<id>/` | `StaffDetail.get()` |
| PUT | `/staff/<id>/` | `StaffDetail.put()` |
| DELETE | `/staff/<id>/` | `StaffDetail.delete()` |

### Files liên quan:
- `staff-service/app/urls.py`
- `staff-service/app/views.py`
- `staff-service/app/models.py` - Staff
- `staff-service/app/serializers.py` - StaffSerializer

---

## 1️⃣1️⃣ RECOMMENDER-AI SERVICE (PHỨC TẠP ⭐)

### Quy trình gợi ý sách - 4 bước:

```
Client
  ↓
GET /recommendations/<customer_id>/
  ↓
[views.py] Recommendations.get()

  🔵 BƯỚC 1: Lấy sách đã mua
  ↓
  requests.get(ORDER_SERVICE_URL + "/orders/", timeout=5)
  ↓
  Duyệt orders, lọc customer_id, lấy book_ids
  ↓
  purchased_book_ids = {5, 8, 10}

  🟢 BƯỚC 2: Lấy tất cả sách
  ↓
  requests.get(BOOK_SERVICE_URL + "/books/", timeout=5)
  ↓
  all_books = [{book1}, {book2}, {book3}, ...]

  🔴 BƯỚC 3: Fetch ratings cho mỗi sách
  ↓
  FOR EACH book IN all_books:
    ├─ requests.get(COMMENT_RATE_SERVICE_URL + f"/reviews/book/{book_id}/", timeout=5)
    ├─ ratings[book_id] = [5, 4, 5, 3]  (nếu có đánh giá)
    └─ ratings[book_id] = []  (nếu không có)

  🟡 BƯỚC 4: Tính toán & Rank
  ↓
  FOR EACH book IN all_books:
    ├─ IF book_id NOT IN purchased_book_ids:
    │  └─ avg_rating = sum(ratings[book_id]) / len(ratings[book_id])  OR  0.0
    │     book_scores.append((book_id, avg_rating))
    └─
  ↓
  book_scores.sort(reverse=True)  # Sắp xếp từ cao xuống thấp
  ↓
  recommended_ids = [bid for bid, _ in book_scores[:10]]  # Top 10
  ↓
[Response] 200 OK
{
  "customer_id": 1,
  "recommended_book_ids": [5, 12, 3, 8, 15, ...]
}
```

### Endpoints:

| Phương thức | URL | Class.method | Ghi chú |
|-------------|-----|--------------|--------|
| GET | `/recommendations/<customer_id>/` | `Recommendations.get()` | **Gọi 3 services** |

### Files liên quan:
- `recommender-ai-service/app/urls.py`
- `recommender-ai-service/app/views.py` - **Gọi order + comment-rate + book**

### Key Code:
```python
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")
COMMENT_RATE_SERVICE_URL = os.environ.get("COMMENT_RATE_SERVICE_URL", "http://comment-rate-service:8000")
BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")

class Recommendations(APIView):
    def get(self, request, customer_id: int) -> Response:
        # Step 1: Get purchased books
        purchased_book_ids: set[int] = set()
        try:
            resp = requests.get(f"{ORDER_SERVICE_URL}/orders/", timeout=5)
            resp.raise_for_status()
            for order in resp.json():
                if order.get("customer_id") == customer_id:
                    for item in order.get("items", []):
                        purchased_book_ids.add(item["book_id"])
        except requests.RequestException:
            pass
        
        # Step 2: Get all books
        all_books: list[dict] = []
        try:
            resp = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
            resp.raise_for_status()
            all_books = resp.json()
        except requests.RequestException:
            return Response({"error": "Book service unavailable"}, status=502)
        
        # Step 3: Get ratings
        ratings: dict[int, list[int]] = defaultdict(list)
        try:
            for book in all_books:
                book_id = book["id"]
                resp = requests.get(
                    f"{COMMENT_RATE_SERVICE_URL}/reviews/book/{book_id}/",
                    timeout=5,
                )
                if resp.status_code == 200:
                    for review in resp.json():
                        ratings[book_id].append(review["rating"])
        except requests.RequestException:
            pass
        
        # Step 4: Sort & Return top 10
        book_scores: list[tuple[int, float]] = []
        for book in all_books:
            bid = book["id"]
            if bid not in purchased_book_ids:
                avg = (
                    sum(ratings[bid]) / len(ratings[bid])
                    if ratings.get(bid)
                    else 0.0
                )
                book_scores.append((bid, avg))
        
        book_scores.sort(key=lambda x: x[1], reverse=True)
        recommended_ids = [bid for bid, _ in book_scores[:10]]
        
        return Response({
            "customer_id": customer_id,
            "recommended_book_ids": recommended_ids,
        })
```

---

## 1️⃣2️⃣ API GATEWAY (PROXY + TEMPLATE)

### Không có business logic - Chỉ proxy & render HTML

```
Browser
  ↓
GET /home/
  ↓
[views.py] home(request)
  ↓
Gọi multiple services IN PARALLEL:
  ├─ requests.get(BOOK_SERVICE_URL + "/books/", timeout=5)
  ├─ requests.get(CUSTOMER_SERVICE_URL + "/customers/", timeout=5)
  └─ requests.get(ORDER_SERVICE_URL + "/orders/", timeout=5)
  ↓
Tính toán metrics:
  ├─ book_count = len(books)
  ├─ customer_count = len(customers)
  ├─ order_count = len(orders)
  ├─ confirmed_orders = count(status='CONFIRMED')
  └─ pending_orders = count(status='PENDING')
  ↓
[templates/home.html] render(context)
  ↓
Browser ← 200 OK <html>Dashboard</html>
```

### Endpoints:

| Phương thức | URL | Class.method | Ghi chú |
|-------------|-----|--------------|--------|
| GET | `/home/` | `home(request)` | Metrics tổng hợp |
| GET | `/books/` | `book_list(request)` | Form CRUD sách |
| POST | `/books/` | `book_list(request)` | Tạo sách mới |

### Files liên quan:
- `api-gateway/gateway/views.py` - **Proxy tất cả services**
- `api-gateway/gateway/templates/home.html`
- `api-gateway/gateway/urls.py`

### Key Code:
```python
BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")
CUSTOMER_SERVICE_URL = os.environ.get("CUSTOMER_SERVICE_URL", "http://customer-service:8000")
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8000")

def _safe_list(url: str) -> tuple[list, str | None]:
    """Fetch list from upstream service."""
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list):
            return data, None
        return [], "Unexpected response"
    except requests.RequestException as exc:
        return [], str(exc)

def home(request):
    """Landing page with metrics."""
    books, books_error = _safe_list(f"{BOOK_SERVICE_URL}/books/")
    customers, customers_error = _safe_list(f"{CUSTOMER_SERVICE_URL}/customers/")
    orders, orders_error = _safe_list(f"{ORDER_SERVICE_URL}/orders/")
    
    confirmed_orders = sum(1 for o in orders if o.get("status") == "CONFIRMED")
    pending_orders = sum(1 for o in orders if o.get("status") == "PENDING")
    
    notices = [e for e in (books_error, customers_error, orders_error) if e]
    
    return render(request, "home.html", {
        "book_count": len(books),
        "customer_count": len(customers),
        "order_count": len(orders),
        "confirmed_orders": confirmed_orders,
        "pending_orders": pending_orders,
        "notices": notices,
    })
```

---

## 📋 BẢNG THAM CHIẾU TOÀN DIỆN

| # | Service | Endpoint | views.py | models.py | Ghi chú |
|---|---------|----------|----------|----------|---------|
| 1 | BOOK | GET /books/ | BookListCreate.get() | Book | Danh sách |
| | | POST /books/ | BookListCreate.post() | Book | Tạo |
| | | GET /books/<id>/ | BookDetail.get() | Book | Chi tiết |
| | | PUT /books/<id>/ | BookDetail.put() | Book | Update |
| | | DELETE /books/<id>/ | BookDetail.delete() | Book | Xóa |
| 2 | CATALOG | GET /categories/ | CategoryListCreate.get() | Category | Danh mục |
| | | POST /categories/ | CategoryListCreate.post() | Category | Tạo |
| | | PUT /categories/<id>/ | CategoryDetail.put() | Category | Update |
| | | DELETE /categories/<id>/ | CategoryDetail.delete() | Category | Xóa |
| 3 | CART | POST /carts/ | CartCreate.post() | Cart | Tạo giỏ |
| | | GET /carts/<id>/ | CartDetail.get() | Cart | Lấy giỏ |
| | | POST /cart-items/ | CartItemCreate.post() | CartItem | **Gọi book-service** |
| | | PUT /cart-items/<id>/ | CartItemDetail.put() | CartItem | Update |
| | | DELETE /cart-items/<id>/ | CartItemDetail.delete() | CartItem | Xóa |
| 4 | CUSTOMER | GET /customers/ | CustomerListCreate.get() | Customer | Danh sách |
| | | POST /customers/ | CustomerListCreate.post() | Customer | **Tạo + Gọi cart** |
| | | GET /customers/<id>/ | CustomerDetail.get() | Customer | Chi tiết |
| | | PUT /customers/<id>/ | CustomerDetail.put() | Customer | Update |
| | | DELETE /customers/<id>/ | CustomerDetail.delete() | Customer | Xóa |
| 5 | ORDER | GET /orders/ | OrderListCreate.get() | Order | Danh sách |
| | | POST /orders/ | OrderListCreate.post() | Order | **Saga: pay+ship** |
| | | GET /orders/<id>/ | OrderDetail.get() | Order | Chi tiết |
| | | PUT /orders/<id>/status/ | OrderStatusUpdate.put() | Order | Update status |
| 6 | PAYMENT | POST /payments/reserve/ | PaymentReserve.post() | Payment | RESERVED |
| | | POST /payments/<id>/confirm/ | PaymentConfirm.post() | Payment | CONFIRMED |
| | | POST /payments/<id>/cancel/ | PaymentCancel.post() | Payment | CANCELLED |
| | | GET /payments/<order_id>/ | PaymentByOrder.get() | Payment | Lấy |
| 7 | SHIPMENT | POST /shipments/reserve/ | ShipmentReserve.post() | Shipment | RESERVED |
| | | POST /shipments/<id>/confirm/ | ShipmentConfirm.post() | Shipment | SHIPPED |
| | | POST /shipments/<id>/cancel/ | ShipmentCancel.post() | Shipment | CANCELLED |
| | | GET /shipments/<order_id>/ | ShipmentByOrder.get() | Shipment | Lấy |
| 8 | REVIEW | POST /reviews/ | ReviewCreate.post() | Review | Tạo |
| | | GET /reviews/book/<id>/ | ReviewsByBook.get() | Review | Đánh giá sách |
| | | GET /reviews/customer/<id>/ | ReviewsByCustomer.get() | Review | Đánh giá KH |
| | | DELETE /reviews/<id>/ | ReviewDelete.delete() | Review | Xóa |
| 9 | MANAGER | GET /managers/ | ManagerListCreate.get() | Manager | Danh sách |
| | | POST /managers/ | ManagerListCreate.post() | Manager | Tạo |
| | | PUT /managers/<id>/ | ManagerDetail.put() | Manager | Update |
| | | DELETE /managers/<id>/ | ManagerDetail.delete() | Manager | Xóa |
| 10 | STAFF | GET /staff/ | StaffListCreate.get() | Staff | Danh sách |
| | | POST /staff/ | StaffListCreate.post() | Staff | Tạo |
| | | PUT /staff/<id>/ | StaffDetail.put() | Staff | Update |
| | | DELETE /staff/<id>/ | StaffDetail.delete() | Staff | Xóa |
| 11 | RECOMMEND | GET /recommendations/<id>/ | Recommendations.get() | - | **Gọi 3 services** |
| 12 | GATEWAY | GET /home/ | home() | - | **Proxy tất cả** |
| | | GET /books/ | book_list() | - | **Template render** |

---

## 🔗 SƠ ĐỒ LIÊN KẾT SERVICES

```
                    ┌─────────────────────┐
                    │   API GATEWAY       │
                    │  (Proxy + Template) │
                    └──────────┬──────────┘
                               │
        ┌──────────┬───────────┼──────────┬───────────┐
        │          │           │          │           │
    ┌───▼──┐   ┌──▼────┐  ┌──▼───┐   ┌──▼────┐  ┌──▼─────┐
    │BOOK  │   │CATALOG│  │CART  │   │ORDER  │  │REVIEW  │
    │      │   │       │  │      │   │       │  │        │
    └──────┘   └───────┘  └──┬───┘   └──┬────┘  └────────┘
                             │          ├─────────┐
                             │          │         │
                        ┌────▼──┐  ┌───▼───┐ ┌───▼────┐
                        │BOOK   │  │PAYMENT│ │SHIPMENT│
                        │(call) │  │(SAGA) │ │(SAGA)  │
                        └───────┘  └───────┘ └────────┘

┌──────────────┐      ┌─────────────┐      ┌──────────┐
│ CUSTOMER     │─────▶│ CART        │      │ STAFF    │
│ (post create)│      │(auto create)│      │          │
└──────────────┘      └─────────────┘      └──────────┘

┌──────────────┐      ┌────────────┐       ┌──────────┐
│ RECOMMEND    │─────▶│ ORDER +    │──────▶│ REVIEW   │
│              │      │ REVIEW     │ (call)│(call)    │
└──────────────┘      │+ BOOK      │       └──────────┘
                      │(call)      │
                      └────────────┘

┌──────────────┐
│ MANAGER      │  (Độc lập - không gọi service nào)
└──────────────┘
```

---

## ⚡ KEY POINTS QUAN TRỌNG

### ✅ Kiến trúc Service

1. **Order Service = Hub trung tâm**
   - Gọi pay-service để reserve thanh toán
   - Gọi ship-service để reserve vận chuyển
   - Dùng Saga Pattern cho compensation

2. **Cart Service = Validate Book**
   - Khi thêm item, lệnh đến book-service kiểm tra sách tồn tại

3. **Customer Service = Auto Cart**
   - Khi tạo khách hàng, tự động gọi cart-service tạo giỏ

4. **Recommender Service = Phức tạp nhất**
   - Gọi order-service lấy sách đã mua
   - Gọi book-service lấy tất cả sách
   - Gọi comment-rate-service lấy ratings
   - Tính trung bình rating, sort, lấy top 10

5. **API Gateway = Chỉ Proxy**
   - Không có business logic
   - Render HTML templates
   - Metrics dasboard tổng hợp

### 🔴 SAGA Pattern (Order Service)

```
RESERVE  →  RESERVED  →  (Fail)  →  COMPENSATION  →  CANCELLED
                      →  (OK)    →  CONFIRMED
```

Request flow:
1. Create Order (status='PENDING')
2. Insert OrderItems, tính total
3. POST /payments/reserve/ → Nếu lỗi: CANCEL order
4. POST /shipments/reserve/ → Nếu lỗi: CANCEL order + COMPENSATION payment
5. Nếu OK cả 2: UPDATE order status='CONFIRMED'

### 📡 Inter-service Calls

**Luôn dùng environment variables:**
```python
BOOK_SERVICE_URL = os.environ.get("BOOK_SERVICE_URL", "http://book-service:8000")
CART_SERVICE_URL = os.environ.get("CART_SERVICE_URL", "http://cart-service:8000")
# ... etc
```

**Luôn set timeout:**
```python
requests.get(url, timeout=5)
requests.post(url, json=data, timeout=5)
```

**Luôn handle exception:**
```python
try:
    resp = requests.get(url, timeout=5)
    resp.raise_for_status()
except requests.RequestException:
    # Handle error - return 400/502, log, etc.
    pass
```

### 🗄️ Database

- **Mỗi service có database riêng** (SQLite)
- Không có foreign key cross-service
- Tham chiếu bởi integer IDs

### 🚀 Deployment

Tất cả services chạy trong Docker:
- Port mặc định: 8000
- docker-compose.yml quản lý tất cả containers
- Environment variables trong compose file

---

## 📚 THAM KHẢO THÊM

- Xem `AGENTS.md` để quy tắc coding
- Xem `README.md` để setup & chạy project
- Xem `docs/api.md` để API documentation
- Xem `docs/architecture.md` để thiết kế tổng thể

---

**Cập nhật: March 17, 2026**
**Tác giả: BookStore Development Team**
