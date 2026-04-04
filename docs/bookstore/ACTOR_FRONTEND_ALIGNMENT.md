# Bookstore Actor Frontend Alignment

## 1. Overview

### What is being built

Tài liệu này chốt hướng triển khai để đưa frontend hiện tại về đúng kiến trúc actor-based của
Bookstore:

- `Customer` có storefront và auth entry riêng
- `Admin` có workspace và auth entry riêng
- `Manager` vẫn là một admin sub-role, nhưng đi vào từ admin surface thay vì dùng chung public shell

### Why it exists now

Frontend React hiện đã có dashboard và permission-aware API calls, nhưng vẫn tổ chức browser entry
theo kiểu một ứng dụng public thống nhất với một `/login` chung. Điều này mâu thuẫn với:

- proposal gốc yêu cầu tách giao diện customer và admin
- Stitch screen `S01 - Global Entry / Actor Router`
- backend hiện tại đã có `auth-service`, `actor_type`, `role`, `profile_id`, và `permissions`

### User and business value

- Giảm nhầm lẫn giữa luồng mua sách và luồng vận hành
- Phản ánh đúng mô hình nghiệp vụ `Guest/Customer` so với `Admin/Manager`
- Cho phép frontend tận dụng đúng boundary auth/permission mà backend đã có
- Tránh tiếp tục build UI sai bản chất rồi phải sửa dây chuyền ở route, navigation, và QA

### Scope boundary

`In scope`

- Browser entry architecture
- Customer/admin shell separation
- Route guards và redirect theo actor
- Auth UX alignment giữa frontend và backend
- Tối thiểu một đợt hardening backend để chặn public admin self-registration
- Cập nhật docs đang drift khỏi code

`Out of scope`

- Tái thiết kế toàn bộ màn hình downstream ngoài entry/auth/shell
- Thay đổi database engine trong cùng pha này
- Thêm BFF/edge service mới
- Chuyển token sang JWT
- Gộp `staff-service` và `manager-service`

### Assumption

- Pha đầu vẫn giữ một codebase `frontend/` duy nhất, nhưng tách thành hai frontend surfaces rõ ràng
- Backend role taxonomy hiện tại vẫn là `CUSTOMER`, `STAFF`, `MANAGER`
- `auth-service` tiếp tục là nguồn sự thật cho actor claims
- Stitch `S01` là thiết kế chuẩn cho browser entry, không phải `/login` hiện tại

### Non-goal

- Không cố tách thành hai deployable frontend riêng ngay lập tức nếu chưa cần release cadence độc lập

### Source artifacts

- Stitch project `Bookstore Figma Prompts` (`18160240527360575679`)
- Screen `S01 - Global Entry / Actor Router` (`a62a8fc3dc8444a88844eae7e35fe14d`)
- Local download:
  - `frontend/stitch/bookstore-figma-prompts/s01-global-entry-actor-router/screenshot.png`
  - `frontend/stitch/bookstore-figma-prompts/s01-global-entry-actor-router/screen.html`

## 2. Current project state

### Current state: backend reality

Nhận định dưới đây bám theo code hiện có, không bám theo docs cũ:

- `auth-service` đã tồn tại và expose:
  - `POST /auth/register/`
  - `POST /auth/login/`
  - `GET /auth/me/`
- `auth-service` tạo token signed bằng `django.core.signing`, không phải JWT
- Account payload hiện có đủ claim cho frontend:
  - `actor_type`
  - `role`
  - `profile_id`
  - `permissions`
- `auth-service` provision profile downstream:
  - `CUSTOMER` -> `customer-service`
  - `STAFF` -> `staff-service`
  - `MANAGER` -> `manager-service`
- Nhiều service backend đã verify request qua `auth-service /auth/me/`:
  - `customer-service`
  - `book-service`
  - `cart-service`
  - `order-service`
  - `pay-service`
  - `ship-service`
  - `comment-rate-service`
  - `catalog-service`
  - `staff-service`
  - `manager-service`
- System-to-system trust hiện đi qua `X-Internal-Token`
- `manager-service` đã có reporting endpoint `GET /reports/overview/`

### Current state: backend gaps and risks

`Current state`

- `auth-service` cho phép public registration với cả `CUSTOMER`, `STAFF`, và `MANAGER`
- `staff-service` có field profile `role`, nhưng auth permission hiện chỉ map theo account role
- Backend docs nội bộ vẫn còn nhiều chỗ ghi rằng `auth-service` chưa tồn tại

`Gap`

- Public admin self-registration là lỗ hổng nghiêm trọng cho boundary nghiệp vụ
- Login contract chưa có notion `lane` hoặc `scope` để frontend admin login từ chối customer account
- Permission model admin vẫn coarse-grained theo `STAFF` và `MANAGER`, chưa theo capability matrix đầy đủ

`Risk`

- Bất kỳ client nào gọi thẳng `POST /auth/register/` với `role=MANAGER` đều có thể tự tạo admin account
- Vì docs đang drift, team có thể tiếp tục thiết kế frontend như thể backend chưa có auth

### Current state: frontend reality

- Frontend là một React SPA duy nhất, chạy ở `frontend/`, gọi backend qua `/api/*` proxy
- Route tree hiện có một public shell chung:
  - `/`
  - `/login`
  - `/register`
  - `/books`
  - `/books/:bookId`
- Customer route dùng lại `PublicLayout`
- Staff và manager route dùng `AdminLayout`
- `GuestOnlyRoute` và `ProtectedRoute` redirect về một `/login` chung
- `TopNav` là global public/customer nav, nhưng cũng đang đóng vai trò entry của toàn bộ app
- `LandingPage` tự mô tả là actor-router, nhưng thực tế là một combined landing + role cards + shared login CTA
- `LoginPage` dùng một form đăng nhập chung cho mọi actor
- `RegisterPage` chỉ là customer registration, nhưng nằm cùng entry lane với admin login

### Current state: frontend strengths already present

- `AuthProvider` đã sync session bằng `authApi.me(token)`
- `roleHome()` đã map đúng `CUSTOMER`, `STAFF`, `MANAGER`
- Các page customer/admin đã dùng token thật khi gọi service
- Customer page và admin page đã được tách ở mức dashboard content
- Vite proxy đã che raw service port khỏi browser code

### Current state: frontend gaps

`Current state`

- Browser entry vẫn là one-size-fits-all
- Customer và admin đang chia sẻ cùng một public mental model
- CTA ở `LandingPage`, `TopNav`, `BookDetailPage` vẫn trỏ về `/login`

`Gap`

- Chưa có customer login riêng
- Chưa có admin login riêng
- Chưa có admin shell entry riêng kiểu `/admin/*`
- Chưa có migration path rõ từ route cũ sang route actor-based

### Current state: documentation drift

Các docs sau đang không còn phản ánh code hiện tại:

- `docs/bookstore/ARCHITECTURE.md`
  - vẫn nói `auth-service` missing
- `docs/bookstore/ROADMAP.md`
  - vẫn coi auth là Phase 1 missing hoàn toàn
- `docs/bookstore/FIGMA_PROMPTS.md`
  - vẫn mô tả backend như chưa có auth thật
- `docs/bookstore/AGENT.md`
  - current snapshot nói chưa có `auth-service`

### Implemented now / partially implemented now / missing today

| Area | Implemented now | Partially implemented now | Missing today |
|---|---|---|---|
| Backend auth | `auth-service`, signed token, `/auth/me/` | Admin capability granularity | Scoped login lane, secure admin provisioning |
| Backend authz | Permission checks ở hầu hết service | Internal trust chỉ dựa shared token | Consistent audit/logging, least privilege |
| Frontend auth | Session sync, protected routes, role home | Role-aware dashboards | Persona-specific entry and auth pages |
| Frontend IA | Customer/staff/manager pages đã có | Layout chia public/admin | Customer surface và admin surface tách hẳn |
| Docs | Proposal và bookstore bundle tồn tại | Một phần target hợp lý | Current-state docs đã lỗi thời |

## 3. Concept and runtime flow

### Target state

Browser entry của Bookstore phải hoạt động như sau:

- `/` là actor router đúng nghĩa, không phải login form
- `Customer` đi vào storefront/auth lane riêng
- `Admin` đi vào operations lane riêng
- `Manager` vẫn đăng nhập từ admin lane, rồi được điều hướng vào manager workspace
- Admin surface không còn xuất hiện như một biến thể của public storefront

### Recommended target topology

| Option | Pros | Cons |
|---|---|---|
| Một codebase SPA, hai frontend surfaces rõ ràng | Diff nhỏ hơn, không đổi Docker/deploy, tận dụng shared components | Vẫn cần giữ discipline để không trộn shell |
| Hai deployable frontend tách hẳn | Cô lập release và runtime mạnh nhất | Chạm infra, CI/CD, proxy, env, routing, asset ownership |

Recommendation: chọn option 1 cho pha gần nhất. Mục tiêu hiện tại là sửa boundary presentation và
entry flow, không phải mở thêm complexity hạ tầng.

### Proposed route model

`Customer surface`

- `/`
- `/customer/login`
- `/customer/register`
- `/books`
- `/books/:bookId`
- `/customer`
- `/cart`
- `/orders`
- `/orders/:orderId`
- `/reviews`

`Admin surface`

- `/admin/login`
- `/admin/staff`
- `/admin/manager`
- `/admin/funnel`
- `/admin/workflows`

`Backward compatibility`

- `/login` -> redirect sang `/customer/login`
- `/register` -> redirect sang `/customer/register`
- `/staff` -> redirect sang `/admin/staff`
- `/manager` -> redirect sang `/admin/manager`

### Mermaid: target browser and service flow

```mermaid
flowchart LR
    Guest[Guest Browser Session] --> Router["/ actor router (Stitch S01)"]

    Router --> CustomerEntry["/customer/login or /customer/register"]
    Router --> AdminEntry["/admin/login"]

    CustomerEntry --> Auth["auth-service /auth/login or /auth/register"]
    AdminEntry --> Auth

    Auth -->|actor_type=USER role=CUSTOMER| CustomerShell["Customer surface: storefront + orders + reviews"]
    Auth -->|actor_type=ADMIN role=STAFF| StaffShell["Admin surface: staff operations"]
    Auth -->|actor_type=ADMIN role=MANAGER| ManagerShell["Admin surface: manager intelligence"]

    CustomerShell --> Books["book-service + catalog-service"]
    CustomerShell --> Cart["cart-service"]
    CustomerShell --> Orders["order-service + pay-service + ship-service"]
    CustomerShell --> Reviews["comment-rate-service + recommender-ai-service"]

    StaffShell --> Ops["order-service + ship-service + customer-service + book-service"]
    ManagerShell --> Reports["manager-service + staff-service"]
```

### Mermaid: login lane enforcement

```mermaid
sequenceDiagram
    participant User
    participant FE as Frontend surface
    participant Auth as auth-service

    User->>FE: Open /customer/login or /admin/login
    User->>FE: Submit credentials
    FE->>Auth: POST /auth/login
    Auth-->>FE: token + account claims
    FE->>FE: Validate account against selected lane

    alt customer lane + CUSTOMER account
        FE-->>User: Navigate to /customer
    else admin lane + STAFF account
        FE-->>User: Navigate to /admin/staff
    else admin lane + MANAGER account
        FE-->>User: Navigate to /admin/manager
    else lane mismatch
        FE-->>User: Clear session and show lane-specific error
    end
```

### Failure and permission concerns

- Nếu `auth/me` fail khi boot app, session phải bị xóa và user trở về login lane tương ứng
- Nếu customer cố vào admin surface bằng deep link, guard phải redirect về customer home
- Nếu staff/manager cố vào customer login lane khi đã authenticated, guard phải redirect về admin home
- Nếu admin login lane nhận `CUSTOMER` account, UI không được coi đó là login thành công cho admin

## 4. Implementation approach

### Ownership by layer

`Presentation`

- `frontend/src/App.tsx`
- `frontend/src/components/layout/*`
- `frontend/src/pages/*`
- `frontend/src/lib/auth.tsx`

`Application boundary already available`

- `frontend/src/lib/api.ts`
- `frontend/src/lib/http.ts`
- Vite `/api/*` proxies

`Backend hardening needed`

- `auth-service/app/views.py`
- `auth-service/app/tests.py`

### Reuse versus new components

`Reuse`

- Existing dashboards and data-query pages
- Existing `AuthProvider`
- Existing service APIs and auth token contract
- Existing `AdminLayout` and most admin pages

`Add or reshape`

- Actor-router page at `/`
- Customer login page
- Admin login page
- Lane-aware route helpers and guards
- Storefront-only nav shell
- Legacy route redirects

### Required backend changes

`Required`

- Restrict public `POST /auth/register/` to `CUSTOMER`
- Move admin/staff/manager provisioning behind:
  - internal-only endpoint, or
  - seed/bootstrap path, or
  - manager-only admin management flow

`Why`

- Hiện tại backend cho phép public self-signup thành `STAFF` hoặc `MANAGER`, trái hẳn business rules

### Optional backend changes

`Optional`

- Add `scope` or `expected_actor_type` to login contract
- Or add dedicated endpoints:
  - `/auth/customer/login/`
  - `/auth/admin/login/`

`Why`

- Frontend có thể enforce lane mismatch ở client, nhưng server-side rejection sẽ chắc hơn

### Config change plan

`Required`

- Không cần env mới để tách surfaces trong pha đầu

`Optional`

- Nếu muốn chuẩn hóa route constants ngoài code, có thể thêm module route config trong frontend

`Not needed`

- Không cần đổi `docker-compose.yml` chỉ để tách customer/admin surface trong cùng SPA

### Data and storage changes

| Change area | Classification | Note |
|---|---|---|
| DB schema for frontend split | Not needed | Browser entry change không cần migration |
| Auth account model | Optional | Chỉ cần nếu thêm scoped login metadata |
| Staff/manager profile merge | Unknown pending investigation | Không chặn pha frontend split |
| Reporting storage | Not needed for this phase | `manager-service` hiện đủ để phục vụ manager surface hiện tại |

### Migration and rollout constraints

- Không được cắt đứt route cũ ngay nếu chưa update toàn bộ CTA nội bộ
- Phase đầu nên giữ redirect alias để tránh vỡ bookmark/manual QA
- Customer register vẫn phải nằm trong public/customer surface
- Admin surface phải desktop-first theo Stitch, nhưng không được chặn mobile access hoàn toàn

## 5. Planned changes and file impact

| Path | Action | Brief change | Why |
|---|---|---|---|
| `docs/bookstore/ACTOR_FRONTEND_ALIGNMENT.md` | Add | Tài liệu current-target-gap cho actor entry alignment | Làm nguồn sự thật cho pha sửa app |
| `frontend/src/App.tsx` | Modify | Tách route tree customer và admin, thêm legacy redirects | Sửa boundary presentation |
| `frontend/src/lib/auth.tsx` | Modify | Thêm helper cho lane home, lane login, lane mismatch handling | Redirect nhất quán |
| `frontend/src/components/layout/RouteGuards.tsx` | Modify | Guard theo lane thay vì `/login` chung | Không trộn customer/admin |
| `frontend/src/components/layout/AppLayouts.tsx` | Modify | Tách storefront shell và admin shell rõ ràng | Đúng kiến trúc giao diện |
| `frontend/src/components/layout/TopNav.tsx` | Modify | Giữ cho public/customer surface only | Admin không dùng storefront nav |
| `frontend/src/pages/LandingPage.tsx` | Modify | Biến thành actor router đúng Stitch S01 | Entry đúng vai trò |
| `frontend/src/pages/LoginPage.tsx` | Modify or replace | Chỉ còn customer login hoặc tách thành 2 page | Xóa form chung cho mọi actor |
| `frontend/src/pages/RegisterPage.tsx` | Modify | Đóng vai trò customer-only register | Khớp business rules |
| `frontend/src/pages/StaffDashboardPage.tsx` | Modify | Update links nếu route admin chuyển prefix | Giữ backward compatibility |
| `frontend/src/pages/ManagerDashboardPage.tsx` | Modify | Update links nếu route admin chuyển prefix | Giữ backward compatibility |
| `frontend/src/pages/BookDetailPage.tsx` | Modify | CTA guest trỏ về customer login lane | Entry đúng context |
| `frontend/README.md` | Modify | Route map mới và nguyên tắc two-surface | Docs khớp runtime |
| `auth-service/app/views.py` | Modify | Chặn public register cho admin roles | Đóng lỗ hổng security/business |
| `auth-service/app/tests.py` | Modify | Thêm regression test cho register/login lane | Giữ contract ổn định |
| `docs/bookstore/ARCHITECTURE.md` | Modify | Bỏ claim sai rằng auth-service missing | Giảm doc drift |
| `docs/bookstore/ROADMAP.md` | Modify | Bỏ Phase 1 giả định cũ, cập nhật current reality | Giảm doc drift |
| `docs/bookstore/FIGMA_PROMPTS.md` | Modify | Cập nhật backend auth reality | Thiết kế bám code thật |
| `docs/bookstore/AGENT.md` | Modify | Current snapshot không còn nói auth missing | Entry doc chính xác |

### API contract impact

`Required`

- Public registration chỉ còn `CUSTOMER`

`Optional`

- Scoped login contract cho admin/customer lanes

`No change`

- `GET /auth/me/`
- downstream resource APIs
- Vite proxy prefixes

### DB migration impact

- Không bắt buộc cho frontend split
- Có thể tránh hoàn toàn nếu chỉ harden `RegisterView` logic

### Observability and logging impact

`Recommended`

- Log rõ các lần:
  - public admin registration bị từ chối
  - admin lane login nhận customer account
  - customer lane login nhận admin account

### Permissions and security impact

- Đây là phần bắt buộc, không phải polish
- Frontend split mà không chặn public admin registration vẫn để hở boundary lớn nhất

### Deployment and infrastructure impact

- Không bắt buộc thay `docker-compose.yml` trong pha đầu
- Nếu sau này tách thành 2 deployable frontends, cần plan riêng cho proxy và static hosting

## 6. Definition of done

- `/` trở thành actor router đúng nghĩa theo Stitch S01
- Customer có login/register lane riêng
- Admin có login lane và shell riêng
- Customer không còn đi qua admin shell trong bất kỳ flow bình thường nào
- Admin không còn đi qua public/customer login shell trong bất kỳ flow bình thường nào
- Route guards redirect theo lane thay vì một `/login` chung
- Public `auth/register` không còn tạo được `STAFF` hoặc `MANAGER`
- Tài liệu trong `docs/bookstore/` không còn mô tả sai current auth state
- Frontend build thành công và manual QA qua đủ actor scenarios

## 7. Testing and verification

### Backend tests

`auth-service`

- `POST /auth/register/` với `role=CUSTOMER` vẫn thành công
- `POST /auth/register/` với `role=STAFF` từ public request bị từ chối
- `POST /auth/register/` với `role=MANAGER` từ public request bị từ chối
- bootstrap manager path vẫn hoạt động trong local demo
- `POST /auth/login/` trả đúng `actor_type`, `role`, `profile_id`, `permissions`

`downstream services`

- `customer-service` vẫn cho customer xem profile của chính mình
- `order-service` vẫn filter order theo `profile_id` của customer
- `comment-rate-service` vẫn dùng `profile_id` từ token thay vì payload tự khai

### Frontend automated verification

`Current state`

- Repo chưa có frontend test runner

`Required minimum`

- `npm run build`
- `npm run lint`

`Recommended follow-up`

- thêm route/auth integration tests với `vitest` + `@testing-library/react`

### Manual QA scenarios

1. Guest vào `/` thấy actor router, không thấy form login chung.
2. Guest chọn customer được dẫn tới `/customer/login`.
3. Guest chọn admin được dẫn tới `/admin/login`.
4. Customer login thành công đi vào customer surface.
5. Staff login thành công đi vào `/admin/staff`.
6. Manager login thành công đi vào `/admin/manager`.
7. Customer cố mở `/admin/login` khi đã đăng nhập bị redirect về customer home.
8. Staff hoặc manager cố mở `/customer/login` khi đã đăng nhập bị redirect về admin home.
9. Guest mở `/orders` bị redirect sang customer login lane kèm `next`.
10. Admin mở customer pages được chặn hoặc chuyển về admin home theo policy đã chọn.
11. CTA ở `TopNav`, `LandingPage`, `BookDetailPage` không còn trỏ mơ hồ về `/login`.
12. Gọi public `POST /auth/register/` với `role=MANAGER` bị từ chối.

### Negative path checks

- Token hết hạn khi boot app
- Auth service unavailable
- Lane mismatch sau login
- Legacy route deep links
- Guest cố gọi admin route trực tiếp

## 8. Sequential implementation plan

### Step 1

Objective: chốt route taxonomy và backward compatibility policy  
Affected area: docs, frontend routing  
Dependency: none  
Output artifact: approved route map `/customer/*` và `/admin/*`  
Validation method: doc review

### Step 2

Objective: harden backend registration boundary  
Affected area: `auth-service/app/views.py`, `auth-service/app/tests.py`  
Dependency: Step 1  
Output artifact: public register chỉ tạo customer account  
Validation method: Django tests for register happy-path and forbidden admin registration

### Step 3

Objective: introduce lane-aware auth helpers and route guards  
Affected area: `frontend/src/lib/auth.tsx`, `frontend/src/components/layout/RouteGuards.tsx`  
Dependency: Step 1  
Output artifact: helpers cho login target, home target, lane mismatch  
Validation method: build + manual redirect checks

### Step 4

Objective: replace shared entry with actor router and split login lanes  
Affected area: `frontend/src/App.tsx`, `frontend/src/pages/LandingPage.tsx`, `frontend/src/pages/LoginPage.tsx`, `frontend/src/pages/RegisterPage.tsx`  
Dependency: Step 3  
Output artifact: `/`, `/customer/login`, `/customer/register`, `/admin/login`  
Validation method: manual actor-router walkthrough

### Step 5

Objective: isolate storefront shell from admin shell  
Affected area: `frontend/src/components/layout/AppLayouts.tsx`, `frontend/src/components/layout/TopNav.tsx`, admin links  
Dependency: Step 4  
Output artifact: customer/public nav chỉ còn cho storefront, admin chỉ còn sidebar/control shell  
Validation method: manual nav traversal for customer and admin roles

### Step 6

Objective: preserve compatibility while cleaning route debt  
Affected area: legacy redirects and internal CTA updates  
Dependency: Step 5  
Output artifact: old routes still open but redirect predictably  
Validation method: direct URL tests

### Step 7

Objective: update docs and route documentation  
Affected area: `frontend/README.md`, `docs/bookstore/*.md` drifted files  
Dependency: Steps 2-6  
Output artifact: docs reflect current code and approved target  
Validation method: doc review against runtime

## 9. Commit plan

### Commit 1

Commit message: `docs(bookstore): document actor frontend alignment against current code`  
Objective: add focused current-vs-target design note  
Files or modules affected: `docs/bookstore/ACTOR_FRONTEND_ALIGNMENT.md`  
Config changes included: none  
Risk or compatibility note: low risk, documentation only  
Verification: markdown review

### Commit 2

Commit message: `fix(auth): restrict public registration to customer accounts`  
Objective: remove public admin self-registration  
Files or modules affected: `auth-service/app/views.py`, `auth-service/app/tests.py`  
Config changes included: none required  
Risk or compatibility note: any existing flow relying on public staff/manager signup must be migrated to internal provisioning  
Verification: auth-service tests

### Commit 3

Commit message: `refactor(frontend): split customer and admin entry lanes`  
Objective: add actor router and separate login/register routes  
Files or modules affected: `frontend/src/App.tsx`, `frontend/src/pages/*`, `frontend/src/lib/auth.tsx`  
Config changes included: none  
Risk or compatibility note: direct links to `/login` and `/register` need redirects  
Verification: `npm run build` and manual route walkthrough

### Commit 4

Commit message: `fix(frontend): isolate storefront and admin shells`  
Objective: stop sharing one public shell across all actors  
Files or modules affected: `frontend/src/components/layout/*`, selected pages with entry CTAs  
Config changes included: none  
Risk or compatibility note: nav regressions possible if route aliases omitted  
Verification: manual QA for customer and admin navigation

### Commit 5

Commit message: `docs(bookstore): refresh architecture docs for auth-aware runtime`  
Objective: remove doc drift in bookstore bundle and frontend README  
Files or modules affected: `frontend/README.md`, `docs/bookstore/ARCHITECTURE.md`, `docs/bookstore/ROADMAP.md`, `docs/bookstore/FIGMA_PROMPTS.md`, `docs/bookstore/AGENT.md`  
Config changes included: none  
Risk or compatibility note: low risk, but must not restate stale assumptions  
Verification: doc review against actual code paths

## Open questions

- Có cần server-side scoped login ngay trong pha đầu, hay frontend lane enforcement là đủ cho lần sửa đầu tiên?
- Có muốn chuẩn hóa toàn bộ admin routes dưới `/admin/*` ngay, hay giữ `/staff` và `/manager` lâu hơn cho compatibility?
- `staff-service` profile `role` có cần được nâng cấp thành permission source thật, hay chỉ giữ làm metadata hiển thị?

## Dependencies

- Approval route taxonomy cho customer/admin surfaces
- Agreement rằng admin self-registration là không hợp lệ theo business rules
- Agreement rằng pha đầu chưa cần tách thành hai deployable frontend

## Key findings to carry into implementation

- Backend auth đã tồn tại; frontend hiện không được phép tiếp tục giả định ngược lại.
- Vấn đề lớn nhất không phải thiếu API auth, mà là frontend đang tổ chức sai browser entry và shell.
- Lỗ hổng nghiêm trọng nhất ở backend hiện tại là public admin self-registration qua `auth-service`.
