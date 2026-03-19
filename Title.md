# Kiến trúc và Thiết kế Phần mềm
## Xây dựng Hệ thống Microservice
### Bài hướng dẫn cho sinh viên năm cuối
### Bài tập 05 và Bài tập 06
**Tran Dinh Que**

---

## Mục lục

1. [Từ kiến trúc nguyên khối đến kiến trúc microservice](#1-từ-kiến-trúc-nguyên-khối-đến-kiến-trúc-microservice)  
   1.1. [Kiến trúc nguyên khối](#11-kiến-trúc-nguyên-khối)  
   1.2. [Hạn chế của monolith](#12-hạn-chế-của-monolith)  
   1.3. [Kiến trúc microservice](#13-kiến-trúc-microservice)  
2. [Nguyên lý thiết kế microservice](#2-nguyên-lý-thiết-kế-microservice)  
3. [Domain-Driven Design (DDD) cho việc phân rã hệ thống](#3-domain-driven-design-ddd-cho-việc-phân-rã-hệ-thống)  
   3.1. [Xác định bounded context](#31-xác-định-bounded-context)  
   3.2. [Các khái niệm chiến lược trong DDD](#32-các-khái-niệm-chiến-lược-trong-ddd)  
4. [BÀI TẬP 05 – Triển khai microservice học thuật](#4-bài-tập-05--triển-khai-microservice-học-thuật)  
   4.1. [Mục tiêu](#41-mục-tiêu)  
   4.2. [Các service bắt buộc](#42-các-service-bắt-buộc)  
   4.3. [Yêu cầu chức năng](#43-yêu-cầu-chức-năng)  
   4.4. [Yêu cầu kỹ thuật](#44-yêu-cầu-kỹ-thuật)  
   4.5. [Sản phẩm cần nộp](#45-sản-phẩm-cần-nộp)  
5. [BÀI TẬP 06 – Microservices ở mức công nghiệp](#5-bài-tập-06--microservices-ở-mức-công-nghiệp)  
6. [Kết luận](#6-kết-luận)  
7. [PHỤ LỤC](#7-phụ-lục)  
   7.1. [Cấu trúc dự án](#71-cấu-trúc-dự-án)  
   7.2. [Bước 1: Tạo thư mục gốc](#72-bước-1-tạo-thư-mục-gốc)  
   7.3. [Customer Service](#73-customer-service)  
   7.4. [Book Service](#74-book-service)  
   7.5. [Cart Service](#75-cart-service)  
   7.6. [Giao tiếp REST giữa các service](#76-giao-tiếp-rest-giữa-các-service)  
8. [API Gateway (Giao diện web)](#8-api-gateway-giao-diện-web)  
   8.1. [Docker Compose](#81-docker-compose)

---

## Nhiệm vụ của sinh viên

- Xây dựng hệ thống `bookStore` với hai bài tập, tham khảo phần **PHỤ LỤC**.
- Tự tìm hiểu các chủ đề về microservice qua **sách tham khảo** đã được thảo luận trên lớp.
- Các nhóm sẽ **chuẩn bị**, **thuyết trình slide** và **demo cá nhân**.
- Hoàn thành **đồ án môn học (thi cuối kỳ)**.

---

## 1. Từ kiến trúc nguyên khối đến kiến trúc microservice

### 1.1. Kiến trúc nguyên khối

Một hệ thống nguyên khối tích hợp tất cả các mô-đun vào trong một đơn vị triển khai duy nhất. Các đặc điểm:

- Một codebase duy nhất
- Một cơ sở dữ liệu duy nhất
- Liên kết chặt chẽ (tight coupling)
- Một pipeline triển khai duy nhất

### 1.2. Hạn chế của monolith

1. Khó mở rộng riêng từng mô-đun
2. Triển khai rủi ro
3. Bị khóa chặt vào một công nghệ
4. Khó chia việc song song cho nhiều nhóm

### 1.3. Kiến trúc microservice

Kiến trúc microservice phân rã hệ thống thành các service độc lập. Các tính chất chính:

- Triển khai độc lập
- Mỗi service có cơ sở dữ liệu riêng
- Giao tiếp qua REST hoặc event-driven
- Mở rộng độc lập
- Cô lập lỗi

---

## 2. Nguyên lý thiết kế microservice

1. **Single Responsibility (ở mức service)**  
   Mỗi service chỉ sở hữu đúng một năng lực nghiệp vụ.

2. **Database per Service**  
   Không dùng chung cơ sở dữ liệu giữa các service.

3. **API-First Design**  
   Xác định hợp đồng REST trước khi triển khai.

4. **Loose Coupling**  
   Các service chỉ tương tác qua API hoặc sự kiện.

5. **Stateless Services**  
   Dùng JWT token cho xác thực.

6. **Resilience**  
   Áp dụng:
   - Circuit Breaker
   - Retry
   - Timeout

---

## 3. Domain-Driven Design (DDD) cho việc phân rã hệ thống

### 3.1. Xác định bounded context

Miền nghiệp vụ **BookStore** được phân rã như sau:

| Bounded Context | Microservice |
|---|---|
| Identity | `customer-service`, `staff-service` |
| Catalog | `catalog-service`, `book-service` |
| Ordering | `cart-service`, `order-service` |
| Payment | `pay-service` |
| Shipping | `ship-service` |
| Review | `comment-rate-service` |
| Recommendation | `recommender-ai-service` |

### 3.2. Các khái niệm chiến lược trong DDD

- Ubiquitous Language
- Bounded Context
- Context Mapping
- Aggregates
- Domain Events

---

## 4. BÀI TẬP 05 – Triển khai microservice học thuật

### 4.1. Mục tiêu

Sinh viên phải phân rã một hệ thống **BookStore** nguyên khối thành các microservice bằng **Django REST Framework**.

### 4.2. Các service bắt buộc

1. `staff-service`
2. `manager-service`
3. `customer-service`
4. `catalog-service`
5. `book-service`
6. `cart-service`
7. `order-service`
8. `ship-service`
9. `pay-service`
10. `comment-rate-service`
11. `recommender-ai-service`
12. `api-gateway`

### 4.3. Yêu cầu chức năng

1. Khi khách hàng đăng ký, hệ thống tự động tạo giỏ hàng.
2. Nhân viên quản lý sách.
3. Khách hàng thêm sách vào giỏ, xem giỏ, cập nhật giỏ.
4. Khi tạo đơn hàng phải kích hoạt thanh toán và giao hàng; khách hàng được chọn phương thức thanh toán và vận chuyển.
5. Khách hàng có thể đánh giá sách.

### 4.4. Yêu cầu kỹ thuật

- Django REST Framework
- REST inter-service calls
- Docker Compose
- Cơ sở dữ liệu độc lập cho từng service

### 4.5. Sản phẩm cần nộp

1. Repository GitHub
2. Sơ đồ kiến trúc cho từng service
3. Tài liệu API
4. Video demo 10 phút
5. Báo cáo kỹ thuật dài 8–12 trang

---

## 5. BÀI TẬP 06 – Microservices ở mức công nghiệp

Bài tập này nâng cấp Bài tập 05 lên kiến trúc ở mức production.

### 5.1. JWT Authentication Service

- `auth-service` tập trung
- Phân quyền truy cập theo vai trò
- Xác thực token tại API Gateway

### 5.2. Saga Pattern cho giao dịch phân tán

Quá trình tạo đơn hàng phải dùng cơ chế điều phối Saga:

1. Tạo đơn hàng (Pending)
2. Giữ chỗ thanh toán
3. Giữ chỗ giao hàng
4. Xác nhận đơn hàng
5. Hoàn tác nếu có lỗi

### 5.3. Tích hợp Event Bus

Thay thế sự phụ thuộc REST trực tiếp bằng cơ chế nhắn tin bất đồng bộ.

**Công cụ gợi ý:**

- RabbitMQ
- Kafka

### 5.4. Trách nhiệm của API Gateway

- Routing
- Xác thực authentication
- Logging
- Rate limiting

### 5.5. Quan sát hệ thống (Observability)

- Centralized logging
- Health endpoints
- Metrics endpoint

### 5.6. Sản phẩm nâng cao cần nộp

1. Cài đặt Saga pattern
2. Tích hợp message broker
3. Cài đặt JWT
4. Mô phỏng lỗi
5. Kết quả kiểm thử tải
6. Báo cáo giải thích kiến trúc

---

## 6. Kết luận

Tài liệu hướng dẫn này giúp sinh viên đi qua các nội dung:

- Hạn chế của kiến trúc monolithic
- Các nguyên lý của microservice
- Phân rã hệ thống theo Domain-Driven Design
- Triển khai ở mức học thuật
- Thiết kế kiến trúc hệ phân tán ở mức công nghiệp

Sinh viên hoàn thành **BÀI TẬP 06** sẽ hiểu rõ hơn về thiết kế kiến trúc hệ phân tán trong thực tế.

---

## 7. PHỤ LỤC

# Kiến trúc và Thiết kế Phần mềm
## Triển khai Microservice BookStore cho Bài tập 05

### 7.1. Cấu trúc dự án

```text
bookstore-microservice/
|
|-- customer-service/
|-- book-service/
|-- cart-service/
|-- api-gateway/
`-- docker-compose.yml
```

Mỗi service là một dự án Django độc lập.

### 7.2. Bước 1: Tạo thư mục gốc

```bash
mkdir bookstore-microservice
cd bookstore-microservice
```

### 7.3. Customer Service

#### 7.3.1. Tạo service

```bash
mkdir customer-service
cd customer-service
python -m venv venv
source venv/bin/activate
pip install django djangorestframework requests
django-admin startproject customer_service .
python manage.py startapp app
```

#### 7.3.2. `settings.py`

```python
INSTALLED_APPS = [
    'rest_framework',
    'app',
]
```

#### 7.3.3. `models.py`

```python
from django.db import models

class Customer(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
```

#### 7.3.4. `serializers.py`

```python
from rest_framework import serializers
from .models import Customer

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'
```

#### 7.3.5. `views.py`

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Customer
from .serializers import CustomerSerializer
import requests

CART_SERVICE_URL = "http://cart-service:8000"

class CustomerListCreate(APIView):
    def get(self, request):
        customers = Customer.objects.all()
        serializer = CustomerSerializer(customers, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CustomerSerializer(data=request.data)
        if serializer.is_valid():
            customer = serializer.save()

            # Gọi cart-service
            requests.post(
                f"{CART_SERVICE_URL}/carts/",
                json={"customer_id": customer.id}
            )
            return Response(serializer.data)
        return Response(serializer.errors)
```

#### 7.3.6. `urls.py`

```python
from django.urls import path
from .views import CustomerListCreate

urlpatterns = [
    path('customers/', CustomerListCreate.as_view()),
]
```

### 7.4. Book Service

#### 7.4.1. Tạo service

```bash
cd ..
mkdir book-service
cd book-service
python -m venv venv
source venv/bin/activate
pip install django djangorestframework
django-admin startproject book_service .
python manage.py startapp app
```

#### 7.4.2. `models.py`

```python
from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField()
```

#### 7.4.3. `views.py`

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Book
from .serializers import BookSerializer

class BookListCreate(APIView):
    def get(self, request):
        books = Book.objects.all()
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = BookSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)
```

### 7.5. Cart Service

#### 7.5.1. Tạo service

```bash
cd ..
mkdir cart-service
cd cart-service
python -m venv venv
source venv/bin/activate
pip install django djangorestframework requests
django-admin startproject cart_service .
python manage.py startapp app
```

#### 7.5.2. `models.py`

```python
from django.db import models

class Cart(models.Model):
    customer_id = models.IntegerField()

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    book_id = models.IntegerField()
    quantity = models.IntegerField()
```

#### 7.5.3. `views.py`

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
import requests

BOOK_SERVICE_URL = "http://book-service:8000"

class CartCreate(APIView):
    def post(self, request):
        serializer = CartSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

class AddCartItem(APIView):
    def post(self, request):
        book_id = request.data["book_id"]
        r = requests.get(f"{BOOK_SERVICE_URL}/books/")
        books = r.json()

        if not any(b["id"] == book_id for b in books):
            return Response({"error": "Book not found"})

        serializer = CartItemSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

class ViewCart(APIView):
    def get(self, request, customer_id):
        cart = Cart.objects.get(customer_id=customer_id)
        items = CartItem.objects.filter(cart=cart)
        serializer = CartItemSerializer(items, many=True)
        return Response(serializer.data)
```

### 7.6. Giao tiếp REST giữa các service

#### 7.6.1. Luồng tạo khách hàng

```text
POST /customers/
-> lưu customer
-> gọi cart-service POST /carts/
-> cart được tạo
```

#### 7.6.2. Luồng thêm sản phẩm vào giỏ hàng

```text
POST /cart-items/
-> cart-service kiểm tra book-service
-> nếu tồn tại -> thêm item
```

---

## 8. API Gateway (Giao diện web)

### 8.0.1. Tạo gateway

```bash
cd ..
django-admin startproject api_gateway
```

### 8.0.2. View quản lý sách cho nhân viên

```python
from django.shortcuts import render
import requests

BOOK_SERVICE_URL = "http://book-service:8000"

def book_list(request):
    r = requests.get(f"{BOOK_SERVICE_URL}/books/")
    return render(request, "books.html", {"books": r.json()})
```

### 8.0.3. `books.html`

```html
<h2>Book List</h2>
<ul>
{% for book in books %}
<li>{{ book.title }} - {{ book.price }}</li>
{% endfor %}
</ul>
```

### 8.0.4. View giỏ hàng cho khách hàng

```python
CART_SERVICE_URL = "http://cart-service:8000"

def view_cart(request, customer_id):
    r = requests.get(f"{CART_SERVICE_URL}/carts/{customer_id}/")
    return render(request, "cart.html", {"items": r.json()})
```

### 8.0.5. `cart.html`

```html
<h2>Your Cart</h2>
<ul>
{% for item in items %}
<li>Book ID: {{ item.book_id }} | Qty: {{ item.quantity }}</li>
{% endfor %}
</ul>
```

### 8.1. Docker Compose

```yaml
services:
  customer-service:
    build: ./customer-service
    ports:
      - "8001:8000"

  book-service:
    build: ./book-service
    ports:
      - "8002:8000"

  cart-service:
    build: ./cart-service
    ports:
      - "8003:8000"

  api-gateway:
    build: ./api-gateway
    ports:
      - "8000:8000"
```

Chạy bằng lệnh:

```bash
docker-compose up --build
```

