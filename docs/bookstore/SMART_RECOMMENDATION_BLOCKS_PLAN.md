# Smart Recommendation Blocks Plan

## 1. Overview

Tài liệu này mô tả kế hoạch hoàn thiện feature `smart recommendation blocks` cho trải nghiệm
customer trong BookStore. Mục tiêu là đưa các khối gợi ý sách cá nhân hóa xuất hiện đúng ở
những điểm ra quyết định mua hàng quan trọng:

- trang chủ customer sau đăng nhập
- trang chi tiết sách
- giỏ hàng
- lịch sử mua hàng / theo dõi đơn hàng

### Why now

Yêu cầu nghiệp vụ đã nêu rõ đây là một hình thức tư vấn bán tự động, dùng hồ sơ hành vi khách
hàng để hiển thị sách phù hợp tại nhiều bề mặt UI, không chỉ ở một màn hình recommendation riêng.
Repo hiện đã có `recommender-ai-service` và một phần UI recommendation, nhưng coverage theo
surface chưa đạt yêu cầu.

### Business value

- Tăng khả năng customer khám phá sách ngay tại thời điểm chuẩn bị mua.
- Tăng tính thuyết phục khi demo vì recommendation không còn nằm ở một màn hình rời rạc.
- Tận dụng service recommendation hiện có thay vì xây luồng mới hoàn toàn.

### Scope

`In scope`

- Hoàn thiện khối recommendation trên các trang customer-facing bắt buộc.
- Chuẩn hóa runtime flow giữa frontend và `recommender-ai-service`.
- Xác định rõ phần nào reuse API hiện có, phần nào cần mở rộng.
- Bổ sung kiểm thử cho surface behavior và permission behavior.

`Out of scope`

- Xây collaborative filtering quy mô lớn.
- Chuyển sang event-driven architecture cho recommendation.
- Fine-tune model hoặc thay hẳn ranking engine hiện tại.

### Assumptions

- Mục tiêu trước mắt là đáp ứng đúng yêu cầu học phần và demo end-to-end ổn định.
- MVP có thể tiếp tục dùng `GET /recommendations/<customer_id>/` làm nguồn dữ liệu chính.
- Customer phải đăng nhập mới nhận recommendation cá nhân hóa.
- Landing page công khai `/` không bắt buộc phải cá nhân hóa nếu chưa có phiên customer.

### Non-goals

- Không thêm service mới ngoài `recommender-ai-service`.
- Không thay đổi ownership dữ liệu giữa các service.

## 2. Current project state

### Current state

`Implemented now`

- `recommender-ai-service` đã có endpoint lấy recommendation cá nhân hóa:
  [recommender-ai-service/app/views.py](/home/iec/lamnh/university/bookstore/recommender-ai-service/app/views.py#L87)
- Recommendation engine hiện có dùng purchase history, review, category, review rating, và
  semantic embedding để tạo:
  - `recommended_book_ids`
  - `recommendations`
  - `mode`
  - `profile_summary`
  [recommender-ai-service/app/recommendation_service.py](/home/iec/lamnh/university/bookstore/recommender-ai-service/app/recommendation_service.py#L82)
- Customer dashboard `/customer` đã hiển thị block `Gợi ý dành riêng cho bạn`:
  [frontend/src/pages/CustomerDashboardPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/CustomerDashboardPage.tsx#L117)
- Reviews page `/reviews` đã hiển thị block `Sách đề xuất tiếp theo`:
  [frontend/src/pages/ReviewsPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/ReviewsPage.tsx#L238)
- Book detail đã có explanation cho một cuốn sách cụ thể thông qua
  `POST /recommendations/explain/`:
  [frontend/src/pages/BookDetailPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/BookDetailPage.tsx#L51)

`Partially implemented now`

- Book detail đã có tín hiệu recommendation, nhưng mới là `single-book explanation`, chưa phải
  `recommendation shelf` nhiều sách.
- Customer dashboard đã có recommendation block, nhưng chưa có shared component cho nhiều
  surface khác nhau.
- Explanation hiện hoạt động theo từng cuốn sách, chưa có khái niệm `placement-aware UI`
  hoặc `surface-specific copy`.

`Missing today`

- Không có recommendation block trên giỏ hàng:
  [frontend/src/pages/CartPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/CartPage.tsx#L13)
- Không có recommendation block trên lịch sử mua hàng / orders:
  [frontend/src/pages/OrdersPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/OrdersPage.tsx#L17)
- Landing page công khai `/` không có personalized recommendation:
  [frontend/src/pages/LandingPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/LandingPage.tsx#L24)
- Không có component recommendation dùng chung ở frontend. Mỗi màn đang map dữ liệu riêng.
- Chưa có test frontend hoặc e2e xác minh presence của recommendation blocks trên các surface
  bắt buộc.
- Chưa có observability rõ cho từng placement recommendation được gọi ở frontend.

### Evidence-backed surface matrix

| Surface | Current state | Evidence | Gap |
|---|---|---|---|
| Customer home `/customer` | Implemented | [frontend/src/pages/CustomerDashboardPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/CustomerDashboardPage.tsx#L117) | Cần chuẩn hóa thành official placement |
| Book detail `/books/:bookId` | Partial | [frontend/src/pages/BookDetailPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/BookDetailPage.tsx#L245) | Thiếu shelf recommendation nhiều sách |
| Cart `/cart` | Missing | [frontend/src/pages/CartPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/CartPage.tsx#L23) | Cần thêm block recommendation |
| Orders `/orders` | Missing | [frontend/src/pages/OrdersPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/OrdersPage.tsx#L19) | Cần thêm block recommendation |
| Reviews `/reviews` | Implemented | [frontend/src/pages/ReviewsPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/ReviewsPage.tsx#L238) | Không nằm trong yêu cầu tối thiểu nhưng đã có |
| Public home `/` | Missing for personalization | [frontend/src/pages/LandingPage.tsx](/home/iec/lamnh/university/bookstore/frontend/src/pages/LandingPage.tsx#L31) | Chỉ cần nếu muốn mở rộng beyond authenticated home |

### Relevant ownership

- `Presentation`
  - React pages trong `frontend/src/pages/*`
  - API proxy/wrappers trong `frontend/src/lib/api.ts`
- `Infrastructure + application runtime`
  - Recommendation orchestration trong `recommender-ai-service/app/views.py`
  - Ranking logic trong `recommender-ai-service/app/recommendation_service.py`
- `Dependencies`
  - `order-service`
  - `comment-rate-service`
  - `book-service`
  - `catalog-service`
  - `auth-service`

### Gap

| Concern | Current state | Target state | Gap |
|---|---|---|---|
| Surface coverage | Recommendation chỉ xuất hiện đầy đủ ở dashboard và review center | Recommendation block xuất hiện ở home, detail, cart, orders | Thiếu 2 surface, 1 surface partial |
| UX consistency | Mỗi trang tự render dữ liệu theo cách riêng | Shared recommendation widget theo placement | Thiếu component và copy strategy chung |
| Book detail behavior | Chỉ giải thích cho cuốn hiện tại | Có `you may also like` + explanation cho sách hiện tại | Thiếu recommendation shelf |
| Verification | Chủ yếu có backend tests | Có frontend/e2e verification cho required surfaces | Thiếu QA coverage |
| Requirement traceability | Recommendation tồn tại nhưng không map rõ vào requirement page-level | Có doc và DoD bám đúng requirement | Thiếu tài liệu triển khai riêng |

## 3. Concept and runtime flow

### Target state

Customer đăng nhập và nhìn thấy recommendation blocks như một phần của luồng mua hàng thường
ngày, không cần điều hướng sang màn recommendation riêng.

### Placement model

1. `Home placement`
   - Hiển thị top personalized books.
   - Mục đích: mở phiên mua sắm bằng discovery.
2. `Book detail placement`
   - Hiển thị 3 đến 4 sách liên quan từ recommendation engine, không chỉ related-by-category.
   - Mục đích: cross-sell khi user đang xem PDP.
3. `Cart placement`
   - Hiển thị sách bổ sung có khả năng mua kèm.
   - Mục đích: tăng basket size trước checkout.
4. `Orders placement`
   - Hiển thị sách nên mua tiếp sau lịch sử mua hàng.
   - Mục đích: re-engagement và repeat purchase.

### Runtime flow

```mermaid
flowchart LR
    Customer[Authenticated customer] --> Frontend[React customer pages]
    Frontend -->|GET recommendations| RecoAPI[recommender-ai-service]
    Frontend -->|optional explain| ExplainAPI[POST /recommendations/explain/]

    RecoAPI --> AuthSvc[auth-service /auth/me]
    RecoAPI --> OrderSvc[order-service]
    RecoAPI --> ReviewSvc[comment-rate-service]
    RecoAPI --> BookSvc[book-service]
    RecoAPI --> CatalogSvc[catalog-service]

    OrderSvc --> RecoAPI
    ReviewSvc --> RecoAPI
    BookSvc --> RecoAPI
    CatalogSvc --> RecoAPI

    RecoAPI --> Frontend
    ExplainAPI --> Frontend
```

### Proposed frontend control flow

```mermaid
sequenceDiagram
    participant Page as Customer Page
    participant Widget as Recommendation Widget
    participant API as recommendationsApi
    participant Reco as recommender-ai-service

    Page->>Widget: pass placement + customer context + optional excluded book ids
    Widget->>API: get(customer_id, token)
    API->>Reco: GET /recommendations/<customer_id>/
    Reco-->>API: ranked books + reasons + profile summary
    API-->>Widget: payload
    Widget->>Widget: filter/exclude current book or purchased item ids if needed
    Widget-->>Page: render cards / empty state / loading state
```

### Failure behavior

- Nếu recommendation request lỗi:
  - widget hiển thị empty state nhẹ, không chặn page chính.
- Nếu customer chưa đăng nhập:
  - không gọi recommendation API cho các page protected khác ngoài customer routes.
- Nếu payload trả về rỗng:
  - hiển thị `cold-start` copy, không render lỗi kỹ thuật.

### Auth and permission concerns

- Customer chỉ được đọc recommendation của chính mình:
  [recommender-ai-service/app/views.py](/home/iec/lamnh/university/bookstore/recommender-ai-service/app/views.py#L99)
- Frontend phải luôn dùng `account.profile_id` từ session, không tự nhập `customer_id`.

## 4. Implementation approach

### Recommended implementation direction

`Recommended`

- Giữ nguyên recommendation engine backend cho MVP surface rollout.
- Tập trung hoàn thiện coverage ở frontend bằng `shared recommendation widget`.
- Chỉ mở rộng backend contract nếu trong implementation phát hiện thiếu dữ liệu cho placement.

Lý do:

- Repo đã có payload đủ dùng cho nhiều surface: ids, reasons, mode, profile summary.
- Thiếu chính hiện tại nằm ở placement coverage và UI composition, không phải ở ranking engine.
- Cách này giảm rủi ro chạm sâu vào recommendation logic khi mục tiêu là đáp ứng yêu cầu page-level.

### Current state vs target state by layer

`Presentation`

- Current state:
  - Dashboard và Reviews có implementation riêng.
  - Book detail có explanation riêng.
  - Cart và Orders chưa có.
- Target state:
  - Một widget recommendation dùng chung, nhận `placement` và `excludeBookIds`.
  - Widget được gắn vào đúng 4 surface bắt buộc.

`Application/runtime`

- Current state:
  - `GET /recommendations/<customer_id>/` trả đủ danh sách recommendation chung.
- Target state:
  - Reuse endpoint hiện có.
  - Optional: thêm metadata `source_mode_label` hoặc `generated_at` nếu UI cần.

`Infrastructure/config`

- Current state:
  - Proxy frontend đã có target cho recommendations service trong `docker-compose.yml`.
- Target state:
  - Không bắt buộc config mới cho MVP.
  - Optional: thêm placement logging nếu cần theo dõi usage.

### Reuse vs new components

| Option | Pros | Cons | Recommendation |
|---|---|---|---|
| Copy code recommendation vào từng page | Nhanh cho từng màn | Trùng logic, khó đồng bộ, khó test | Không chọn |
| Tạo shared widget chỉ ở frontend | Ít rủi ro, tái sử dụng API hiện có, đáp ứng nhanh yêu cầu | Copy theo placement vẫn ở frontend, chưa placement-aware ở backend | Chọn cho MVP |
| Mở rộng backend thành placement-aware API ngay | Sạch hơn về semantics dài hạn | Tăng scope backend, test, contract, rollout | Để pha 2 nếu MVP chưa đủ |

### Proposed widget responsibility

Component mới nên chịu trách nhiệm:

- fetch recommendation payload theo `customer_id`
- join `recommended_book_ids` với `booksApi.list()` hoặc injected books map
- hide current book tại book detail
- giới hạn số lượng card theo placement
- render reason / profile summary / empty state phù hợp

Component này không nên:

- tự suy diễn `customer_id` ngoài auth state
- thay đổi recommendation ranking
- chứa business logic về cart/order ownership

### Data/storage changes

- DB migration impact: `not needed` cho MVP coverage rollout
- New table: `not needed`
- Cache change: `optional`
- Backend response extension: `optional`

### Config change plan

`Required`

- Không có config runtime mới bắt buộc cho MVP.

`Optional`

- Nếu cần tracking placement usage:
  - thêm frontend analytics hook hoặc backend log field `placement`
  - chưa có infra analytics riêng trong repo, nên tạm xem là `unknown pending investigation`

## 5. Planned changes and file impact

| Path | Action | Brief change | Why |
|---|---|---|---|
| `frontend/src/components/ui/RecommendationShelf.tsx` | Add | Shared recommendation widget cho nhiều surface | Tránh lặp logic giữa dashboard, detail, cart, orders |
| `frontend/src/pages/CustomerDashboardPage.tsx` | Modify | Reuse shared widget thay vì render recommendation inline | Chuẩn hóa home placement |
| `frontend/src/pages/BookDetailPage.tsx` | Modify | Thêm recommendation shelf dưới phần book detail, giữ explanation hiện có | Đạt yêu cầu recommendation block ở trang chi tiết sách |
| `frontend/src/pages/CartPage.tsx` | Modify | Thêm recommendation block cạnh hoặc dưới checkout panel | Đạt yêu cầu recommendation block ở giỏ hàng |
| `frontend/src/pages/OrdersPage.tsx` | Modify | Thêm recommendation block cho repeat purchase | Đạt yêu cầu recommendation block ở lịch sử mua hàng |
| `frontend/src/pages/ReviewsPage.tsx` | Modify | Optional chuyển sang shared widget để đồng bộ | Giảm duplicated mapping logic |
| `frontend/src/lib/api.ts` | Modify or No change | Reuse `recommendationsApi.get` hiện có; chỉ đổi nếu cần helper mới | Bảo toàn contract |
| `frontend/src/lib/types.ts` | Modify or No change | Chỉ đổi nếu widget cần type placement riêng | Tăng type safety |
| `frontend/tests/e2e/*.spec.ts` | Add | E2E kiểm tra block recommendation trên các surface bắt buộc | Chứng minh requirement đã được đáp ứng |
| `recommender-ai-service/app/tests.py` | Modify | Thêm coverage nếu backend contract được mở rộng | Bảo vệ compatibility |
| `docs/bookstore/SMART_RECOMMENDATION_BLOCKS_PLAN.md` | Add | Tài liệu triển khai feature | Làm blueprint reviewable |

### API contract impact

`Required for MVP`

- Không bắt buộc thêm endpoint mới.
- Reuse:
  - `GET /recommendations/<customer_id>/`
  - `POST /recommendations/explain/`

`Optional extension`

- Có thể thêm query param `limit` hoặc `placement` nếu nhóm muốn điều chỉnh ranking/copy theo page.
- Đây là `optional`, không nên chặn rollout phase 1.

### Permissions and security impact

- Không nới quyền hiện tại.
- Mọi page customer phải lấy `customer_id` từ auth context, không cho nhập tay.
- Không cache payload recommendation theo user khác ở frontend.

### Observability impact

- `optional`
- Nếu có thời gian, log tại frontend hoặc backend:
  - page placement
  - recommendation mode
  - empty/non-empty state

### Deployment impact

- Frontend rebuild là bắt buộc.
- Backend deploy chỉ bắt buộc nếu đổi contract hoặc thêm logging.

## 6. Definition of done

Feature được xem là hoàn tất khi tất cả điều kiện sau đúng:

- Customer dashboard `/customer` có recommendation block hoạt động ổn định.
- Book detail `/books/:bookId` có recommendation block nhiều sách, không chỉ explanation.
- Cart `/cart` có recommendation block không cản trở checkout flow.
- Orders `/orders` có recommendation block cho repeat purchase.
- Tất cả block dùng đúng recommendation của `account.profile_id`.
- Empty state, loading state, và error state đều được xử lý.
- Không có page nào bị block render nếu recommendation API lỗi.
- Frontend tests hoặc e2e tests chứng minh các surface bắt buộc đều hiển thị đúng.
- Nếu backend contract thay đổi, backend tests được cập nhật và pass.
- Tài liệu triển khai và QA scenario được cập nhật.

## 7. Testing and verification

### Frontend unit/integration

- Test widget render loading state.
- Test widget render empty state khi `recommended_book_ids` rỗng.
- Test widget filter current `bookId` trên book detail.
- Test widget không gọi API khi không có `token` hoặc `profile_id`.

### Backend contract

- `GET /recommendations/<customer_id>/` vẫn trả:
  - `recommended_book_ids`
  - `recommendations`
  - `mode`
  - `profile_summary`
- Customer khác không thể truy cập recommendation của user khác.

### End-to-end scenarios

1. `Home recommendation appears`
   - Setup: customer có order hoặc review.
   - Action: login và vào `/customer`.
   - Expected: thấy shelf recommendation với ít nhất 1 card hoặc empty state đúng ngữ cảnh.

2. `Book detail recommendation shelf appears`
   - Setup: customer đăng nhập, mở `/books/:bookId`.
   - Action: vào một cuốn sách bất kỳ.
   - Expected: thấy block recommendation riêng, không chỉ nút explanation.

3. `Cart recommendation does not break checkout`
   - Setup: customer có item trong cart.
   - Action: vào `/cart`.
   - Expected: recommendation block hiển thị độc lập, checkout form vẫn dùng được.

4. `Orders recommendation supports repeat purchase`
   - Setup: customer có lịch sử đơn hàng.
   - Action: vào `/orders`.
   - Expected: recommendation block hiển thị dưới hoặc cạnh order history.

### Negative paths

- API recommendation timeout:
  - page vẫn render phần chính, widget báo trạng thái nhẹ.
- Cold-start user:
  - widget hiển thị sách fallback và copy phù hợp.
- Book detail current book nằm trong top recommendation:
  - widget phải loại khỏi shelf hiển thị.
- Orders/cart không có dữ liệu page chính:
  - recommendation block vẫn không được gây crash.

### Lexical tests for AI/recommendation copy

- Với payload `mode=personalized`, UI nên chứa anchor ngôn ngữ kiểu:
  - `dành riêng cho bạn`
  - `phù hợp`
  - `vì sao`
- Không nên hiện copy lỗi kỹ thuật như:
  - `undefined`
  - `null`
  - `500`
  - `Internal Server Error`

### Manual QA checklist

- Login customer có lịch sử mua.
- Kiểm tra `home`, `book detail`, `cart`, `orders`.
- Logout và xác minh các page protected không lộ recommendation payload.
- Thử customer mới chưa có order/review và xác minh `cold-start`.

## 8. Sequential implementation plan

### Step 1

- Objective: chuẩn hóa scope implementation theo 4 surface bắt buộc.
- Affected area: docs, frontend architecture.
- Dependency: none.
- Output artifact: feature agreement + shared widget interface.
- Validation method: review doc và thống nhất placements.

### Step 2

- Objective: tạo shared recommendation widget ở frontend.
- Affected area: `frontend/src/components/ui/`.
- Dependency: step 1.
- Output artifact: reusable shelf component.
- Validation method: local component test và typecheck.

### Step 3

- Objective: migrate customer dashboard sang shared widget.
- Affected area: `frontend/src/pages/CustomerDashboardPage.tsx`.
- Dependency: step 2.
- Output artifact: home placement chính thức.
- Validation method: manual render check + regression check dashboard.

### Step 4

- Objective: thêm recommendation shelf vào book detail.
- Affected area: `frontend/src/pages/BookDetailPage.tsx`.
- Dependency: step 2.
- Output artifact: detail placement hoàn chỉnh.
- Validation method: manual QA với current book excluded.

### Step 5

- Objective: thêm recommendation shelf vào cart page.
- Affected area: `frontend/src/pages/CartPage.tsx`.
- Dependency: step 2.
- Output artifact: cart placement.
- Validation method: manual QA với cart có item và cart trống.

### Step 6

- Objective: thêm recommendation shelf vào orders page.
- Affected area: `frontend/src/pages/OrdersPage.tsx`.
- Dependency: step 2.
- Output artifact: orders placement.
- Validation method: manual QA với orders có dữ liệu và rỗng.

### Step 7

- Objective: đồng bộ reviews page sang shared widget nếu muốn giảm duplication.
- Affected area: `frontend/src/pages/ReviewsPage.tsx`.
- Dependency: step 2.
- Output artifact: optional cleanup.
- Validation method: regression QA reviews.

### Step 8

- Objective: thêm automated verification cho required surfaces.
- Affected area: frontend tests, optional backend tests.
- Dependency: steps 3 to 6.
- Output artifact: test coverage cho recommendation surfaces.
- Validation method: test run pass.

### Step 9

- Objective: chỉ mở rộng backend contract nếu frontend implementation bị chặn.
- Affected area: `recommender-ai-service`.
- Dependency: issue discovered during steps 4 to 6.
- Output artifact: optional API extension.
- Validation method: backend tests + frontend integration check.

## 9. Commit plan

### Commit 1

- Commit message: `feat(frontend): add shared recommendation shelf for customer pages`
- Objective: tạo component recommendation dùng chung.
- Files or modules affected:
  - `frontend/src/components/ui/RecommendationShelf.tsx`
  - `frontend/src/lib/types.ts` nếu cần
- Config changes included: none
- Risk or compatibility note: thấp, chưa thay page wiring
- Verification:
  - frontend typecheck
  - widget render manual smoke check

### Commit 2

- Commit message: `feat(customer-home): migrate dashboard recommendations to shared shelf`
- Objective: chuẩn hóa home placement.
- Files or modules affected:
  - `frontend/src/pages/CustomerDashboardPage.tsx`
- Config changes included: none
- Risk or compatibility note: thấp
- Verification:
  - login customer
  - verify dashboard recommendation block vẫn render

### Commit 3

- Commit message: `feat(book-detail): add personalized recommendation shelf`
- Objective: hoàn thiện requirement ở trang chi tiết sách.
- Files or modules affected:
  - `frontend/src/pages/BookDetailPage.tsx`
- Config changes included: none
- Risk or compatibility note: cần đảm bảo không hiển thị lại chính cuốn đang xem
- Verification:
  - open book detail
  - confirm shelf hiển thị và explanation cũ vẫn hoạt động

### Commit 4

- Commit message: `feat(cart-orders): add smart recommendation blocks to cart and orders`
- Objective: bổ sung 2 surface còn thiếu.
- Files or modules affected:
  - `frontend/src/pages/CartPage.tsx`
  - `frontend/src/pages/OrdersPage.tsx`
- Config changes included: none
- Risk or compatibility note: tránh làm rối checkout và order history layout
- Verification:
  - cart checkout flow still works
  - orders page still loads with payment/shipment info

### Commit 5

- Commit message: `test(recommendation-ui): cover required recommendation surfaces`
- Objective: thêm QA automation cho requirement.
- Files or modules affected:
  - `frontend/tests/e2e/*`
  - optional frontend component tests
- Config changes included: none
- Risk or compatibility note: phụ thuộc fixture data
- Verification:
  - run e2e specs
  - confirm required surfaces pass

### Commit 6

- Commit message: `feat(recommender-ai): extend recommendation contract for placement metadata`
- Objective: optional, chỉ thực hiện nếu frontend bị thiếu data.
- Files or modules affected:
  - `recommender-ai-service/app/views.py`
  - `recommender-ai-service/app/recommendation_service.py`
  - `recommender-ai-service/app/tests.py`
- Config changes included: only if new query params or logging policy is introduced
- Risk or compatibility note: phải giữ backward compatibility cho payload cũ
- Verification:
  - backend tests
  - manual frontend integration retest

## Risks

- `Medium`: dataset demo nhỏ có thể làm recommendation lặp lại giữa nhiều surface.
- `Medium`: nếu mỗi page tự fetch books riêng, số request frontend sẽ tăng.
- `Low`: payload hiện tại có thể đủ cho MVP nhưng thiếu metadata để tối ưu UX copy.

## Open questions

- Có cần personalized recommendation trên landing page công khai `/` khi user đã có session không.
- Có cần loại các sách đã có trong cart khỏi cart recommendation shelf hay không.
- Orders page nên ưu tiên `buy again`, `next best`, hay chỉ reuse top recommendation chung.

## Recommended next action

Triển khai theo hướng `frontend-first rollout` dùng chung recommendation payload hiện tại. Chỉ
mở rộng backend nếu trong quá trình wiring phát sinh thiếu dữ liệu mà frontend không thể tự xử lý
an toàn.
