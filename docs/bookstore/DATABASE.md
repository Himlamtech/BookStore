# Bookstore Database Design

## Database principles

- Mỗi service sở hữu database riêng.
- Không dùng foreign key xuyên service.
- Liên kết giữa service dùng integer ID hoặc token claims.
- Với actor model mới, identity và profile phải tách vai trò rõ hơn current state.

## Current state

Current repo đã đúng ở điểm `database-per-service`, nhưng sai đáng kể ở lựa chọn engine và ownership.

### Current engine reality

- `docker-compose.yml` đang cấp MySQL cho toàn bộ service.
- Các `settings.py` hiện parse MySQL hoặc fallback SQLite; chưa parse PostgreSQL.
- `recommender-ai-service` không có model persistent nhưng vẫn được cấp database riêng.
- Frontend Django cũ đã bị xoá; DB riêng của lớp này không còn tồn tại trong runtime.

### Current service data map

| Service | Current DB engine | Current model/table ownership | Note |
|---|---|---|---|
| `customer-service` | MySQL | `Customer` | Đúng vai trò profile customer |
| `staff-service` | MySQL | `Staff` | Chưa gắn vào auth |
| `manager-service` | MySQL | `Manager` | Chưa sở hữu dữ liệu báo cáo |
| `catalog-service` | MySQL | `Category` | Đúng vai trò category |
| `book-service` | MySQL | `Book` | Chứa cả stock và catalog_id |
| `cart-service` | MySQL | `Cart`, `CartItem` | Dùng `customer_id` integer |
| `order-service` | MySQL | `Order`, `OrderItem` | Chứa status đơn cơ bản |
| `pay-service` | MySQL | `Payment` | Workflow payment đơn giản |
| `ship-service` | MySQL | `Shipment` | Workflow shipment đơn giản |
| `comment-rate-service` | MySQL | `Review` | `unique_together(customer_id, book_id)` |
| `recommender-ai-service` | MySQL | Không có model | DB hiện không cần thiết |

## Target state

Proposal gốc yêu cầu:

- Nhóm định danh dùng MySQL: `customer-service`, `staff-service`, `auth-service`
- Nhóm còn lại dùng PostgreSQL

### Recommended target data map

| Service | Target DB engine | Target ownership | Ghi chú |
|---|---|---|---|
| `auth-service` | MySQL | Credential, token metadata, role binding | Đã tồn tại trong current repo |
| `customer-service` | MySQL | Customer profile, address profile | Không giữ password |
| `staff-service` | MySQL | Admin/staff profile | Có thể hợp nhất `manager` profile tùy quyết định |
| `manager-service` | PostgreSQL | Revenue snapshot, reporting view, KPI aggregate | Không chỉ là CRUD manager |
| `catalog-service` | PostgreSQL | Category | Giữ ownership danh mục |
| `book-service` | PostgreSQL | Book, inventory snapshot | Có thể tách inventory log sau |
| `cart-service` | PostgreSQL | Cart, CartItem | Ownership theo customer identity |
| `order-service` | PostgreSQL | Order, OrderItem, workflow metadata | Là aggregate root của checkout |
| `pay-service` | PostgreSQL | Payment | Có thể thêm audit log sau |
| `ship-service` | PostgreSQL | Shipment | Có thể thêm shipment event log sau |
| `comment-rate-service` | PostgreSQL | Review | Giữ policy unique per customer/book |
| `recommender-ai-service` | PostgreSQL hoặc none | Cache/result store tùy nhu cầu | Pha đầu có thể để stateless và bỏ DB |

## Gap

| Concern | Current state | Target state | Gap |
|---|---|---|---|
| Engine support | Chỉ MySQL/SQLite | MySQL + PostgreSQL | Thiếu parser/config Postgres |
| Auth schema | Đã có credential, role, actor_type, profile_id | Có credential và role binding ổn định hơn | Vẫn có thể mở rộng nếu cần scoped login hoặc token metadata sâu hơn |
| Admin data model | `Staff` và `Manager` tách rời | Admin actor với permission rõ | Chưa chốt ownership |
| Reporting storage | Không có storage/report model | Có reporting ownership | Missing |
| Recommender persistence | Có DB nhưng không dùng | Stateless hoặc cache có mục đích | Over-provisioned |

## Data ownership notes

- `book-service` đang giữ `stock` ngay trong model `Book`; hiện tại đủ cho MVP nhưng chưa có audit.
- `catalog_id` trong `Book` là integer ref sang `catalog-service`; đây là đúng hướng microservice vì
  không dùng FK xuyên service.
- `order-service` đang là điểm tốt nhất để làm aggregate root cho checkout.
- `comment-rate-service` đã có rule dữ liệu quan trọng: một customer chỉ review một book một lần.

## Migration strategy

1. Thêm support PostgreSQL vào các `settings.py` trước.
2. Quyết định lại vai trò của `manager-service` và `staff-service`.
3. Mở rộng `auth-service` schema nếu cần scoped login hoặc audit metadata.
4. Di chuyển các service non-identity sang PostgreSQL trong compose.
5. Đánh giá có giữ DB của recommender và có cần storage cho edge layer tương lai hay không.

## Risk

- Chuyển engine quá sớm khi chưa chốt auth model sẽ làm migration chồng chéo.
- Giữ `manager-service` như CRUD profile sẽ khiến target database design bị méo.
- Nếu sau này thêm edge layer có session server-side, phải chốt storage thay thế trước khi implement.

## Dependency

- Quyết định mô hình login: JWT stateless hoàn toàn hay cần refresh/session persistence.
- Quyết định manager profile là một subtype của staff hay là role tách biệt.

## BA connection guide

Host dùng để connect từ DBeaver:

- `100.114.115.50`

Thông tin cho từng database:

| Service | DB engine | Host | Port | Database | Username | Password |
|---|---|---|---|---|---|---|
| `customer-db` | MySQL | `100.114.115.50` | `33061` | `customer_db` | `customer_user` | `customer_pass` |
| `staff-db` | MySQL | `100.114.115.50` | `33069` | `staff_db` | `staff_user` | `staff_pass` |
| `auth-db` | MySQL | `100.114.115.50` | `33072` | `auth_db` | `auth_user` | `auth_pass` |
| `book-db` | PostgreSQL | `100.114.115.50` | `54362` | `book_db` | `book_user` | `book_pass` |
| `cart-db` | PostgreSQL | `100.114.115.50` | `54363` | `cart_db` | `cart_user` | `cart_pass` |
| `order-db` | PostgreSQL | `100.114.115.50` | `54364` | `order_db` | `order_user` | `order_pass` |
| `pay-db` | PostgreSQL | `100.114.115.50` | `54365` | `pay_db` | `pay_user` | `pay_pass` |
| `ship-db` | PostgreSQL | `100.114.115.50` | `54366` | `ship_db` | `ship_user` | `ship_pass` |
| `comment-rate-db` | PostgreSQL | `100.114.115.50` | `54367` | `comment_rate_db` | `comment_rate_user` | `comment_rate_pass` |
| `recommender-db` | PostgreSQL | `100.114.115.50` | `54368` | `recommender_db` | `recommender_user` | `recommender_pass` |
| `manager-db` | PostgreSQL | `100.114.115.50` | `54370` | `manager_db` | `manager_user` | `manager_pass` |
| `catalog-db` | PostgreSQL | `100.114.115.50` | `54371` | `catalog_db` | `catalog_user` | `catalog_pass` |

Ghi chú:

- Nếu DBeaver hỏi host nội bộ của Docker thì vẫn phải dùng `100.114.115.50` khi connect từ máy ngoài.
- MySQL dùng port `3306` bên trong container, nhưng BA phải nhập port public ở bảng trên.
