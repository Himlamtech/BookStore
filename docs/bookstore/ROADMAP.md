# Bookstore Implementation Roadmap

## Overview

Roadmap này chuyển bộ tài liệu đã tách thành kế hoạch triển khai tuần tự. Mục tiêu là đi từ current
repo sang target state có phân quyền rõ mà không làm vỡ những flow MVP đang chạy.

## Current blockers

| Severity | Issue | Evidence |
|---|---|---|
| CRITICAL | Public `auth/register` hiện cho phép tạo cả `STAFF` và `MANAGER` | `auth-service/app/views.py` |
| WARNING | Legacy frontend orchestration từng gánh reporting logic; hiện cần thiết kế lại edge layer rõ ràng | frontend reset scope |
| WARNING | Database engine hiện all-MySQL, lệch proposal | `docker-compose.yml` và các `settings.py` |
| WARNING | Test suite có nhiều test bám hành vi cũ | `customer-service/app/tests.py`, `order-service/app/tests.py`, `ship-service/app/tests.py`, `comment-rate-service/app/tests.py` |
| INFO | Proposal gốc bị lặp nội dung business process | `docs/proposal/BOOKSTORE.md` |

## Test drift cần xử lý sớm

| File | Current mismatch |
|---|---|
| `customer-service/app/tests.py` | Test mong đợi 201 khi cart service down, nhưng implementation hiện trả 502 và xóa customer |
| `order-service/app/tests.py` | Test mong đợi order status `CONFIRMED`, nhưng implementation hiện trả `PENDING` và còn thiếu mock cho book-service |
| `ship-service/app/tests.py` | Test mong đợi shipment `RESERVED`, nhưng implementation tạo `PENDING` |
| `comment-rate-service/app/tests.py` | Test post vào `/reviews/`, nhưng endpoint create hiện là `/reviews/create/` |

## Sequential implementation plan

### Phase 0 - Freeze design and clean baseline

- Objective: chốt actor model, current-vs-target bundle, và sửa test drift lớn nhất.
- Affected area: docs, test suite, endpoint contracts.
- Dependency: approve toàn bộ bundle docs này.
- Output artifact: tài liệu approved và test baseline ổn định hơn.
- Validation: review docs, chạy test từng service sau khi đồng bộ expectation.

### Phase 1 - Harden existing identity foundation

- Objective: khóa public admin registration và chuẩn hóa contract login/register/token đã có.
- Affected area: `auth-service/`, React frontend hoặc edge layer tương lai, customer/staff/manager profile flow.
- Dependency: chốt mô hình `Admin` và `User`.
- Output artifact: token contract và auth endpoints.
- Validation: register/login happy path, invalid credential path, admin/customer token separation.

### Phase 2 - Wire user actor through MVP flows

- Objective: thay `customer_id` truyền tay bằng actor context đáng tin.
- Affected area: React frontend hoặc edge layer tương lai, cart, order, review flows.
- Dependency: Phase 1.
- Output artifact: customer-authenticated cart/checkout/order/review flows.
- Validation: customer chỉ thấy và mutate dữ liệu của chính mình.

### Phase 3 - Wire admin permissions and reporting ownership

- Objective: chặn toàn bộ admin route bằng permission thật và đưa KPI về đúng service.
- Affected area: React frontend hoặc edge layer tương lai, staff/manager services, reporting module.
- Dependency: Phase 1.
- Output artifact: admin permission matrix và reporting ownership rõ.
- Validation: non-admin không truy cập được admin routes; KPI đọc từ reporting owner.

### Phase 4 - Harden system workflows

- Objective: chuẩn hóa order/payment/shipment lifecycle và system actor contract.
- Affected area: order, pay, ship, review, recommender.
- Dependency: Phase 2 và Phase 3.
- Output artifact: workflow rõ hơn, compensation/logging tốt hơn.
- Validation: checkout success, payment failure, shipping failure, cancel order, review eligibility.

### Phase 5 - Align database engines and infrastructure

- Objective: đưa engine về gần target proposal hơn.
- Affected area: compose, service settings, migrations.
- Dependency: tối thiểu phải chốt auth schema và reporting ownership trước.
- Output artifact: MySQL cho identity group, PostgreSQL cho nhóm còn lại nếu quyết định theo proposal.
- Validation: service khởi động đúng, migration qua engine mới thành công.

## Planned changes and file impact

| Path | Action | Brief change | Why |
|---|---|---|---|
| `docs/proposal/bookstore/*.md` | Add | Bộ tài liệu tách từ proposal gốc | Làm nguồn sự thật mới cho agent |
| `auth-service/` | Modify | Harden auth, credential, token boundary | Khóa lỗ hổng lớn nhất hiện tại |
| `docker-compose.yml` | Modify | Add auth-service, điều chỉnh DB engine | Khớp target architecture/database |
| React frontend / optional edge layer | Add | Verify actor context và phân luồng theo role | Client boundary không còn public-by-default |
| `customer-service/app/views.py` | Modify | Tách profile khỏi auth | Đúng ownership |
| `staff-service/app/views.py` | Modify | Admin profile + permission-aware endpoints | Đúng actor model |
| `manager-service/app/views.py` | Modify | Reporting ownership | Đúng service boundary |
| `order-service/app/views.py` | Modify | Actor-aware checkout/workflow | Bảo vệ order flow |
| `comment-rate-service/app/views.py` | Modify | Trust actor context thay vì payload tự khai | Bảo vệ review flow |
| `*/settings.py` | Modify | Parse PostgreSQL khi cần | Hỗ trợ target DB design |
| `*/app/tests.py` và `app/tests/test_*.py` | Modify/Add | Đồng bộ test với current-target contract mới | Làm regression net |

## Commit plan

| Commit | Objective | Risk note | Verification |
|---|---|---|---|
| `docs(bookstore): split proposal into reviewable design bundle` | Chia nhỏ proposal và chốt current/target/gap | Low risk | Review markdown |
| `test(bookstore): align existing service tests with current behavior` | Sửa drift trước khi thêm auth | Medium, dễ lộ bug cũ | Chạy test từng service |
| `fix(auth): harden public registration and actor token boundary` | Khóa public admin signup và giữ token contract rõ | High, chạm auth entry | Register/login tests |
| `feat(edge): enforce role-aware routing and actor propagation` | Bịt public admin/user flow | High | Manual QA theo actor |
| `feat(user-flows): secure cart checkout order review flows` | Dùng auth context cho User | High | Integration tests user flow |
| `feat(admin): move reporting ownership and guard admin actions` | Đúng service boundary cho Admin | Medium | Admin permission tests |
| `chore(db): support postgres and realign service engines` | Đúng proposal về database | High | Migration/startup tests |

## Testing and verification

### Unit and service-level checks

- `customer-service`: register success, cart create failure, duplicate email.
- `cart-service`: add/update/delete item, stock exceeded.
- `order-service`: checkout success, payment failure, shipment failure, cancel order.
- `comment-rate-service`: delivered review success, non-delivered reject, duplicate reject.
- `recommender-ai-service`: recommendation when dependencies available and unavailable.

### Permission checks

- Guest không được checkout.
- Customer không truy cập admin dashboard.
- Admin không thao tác bằng customer-only flow.
- Internal system calls không chấp nhận request không có internal trust contract.

### Data checks

- Không lộ order của customer khác.
- Không giảm stock hai lần cho cùng một action.
- Revenue report không tính payment chưa hoàn tất nếu business rule không cho phép.

## Definition of done

- Actor model `User`, `Admin`, `System` có auth boundary thật.
- Use case quan trọng của User và Admin đều chạy qua permission check.
- Reporting không còn nằm sai ở frontend hoặc edge layer.
- Database design và compose không còn mâu thuẫn lớn với proposal đã chốt.
- Test suite phản ánh current behavior đúng và bao phủ các path âm quan trọng.
