# AI RAG And Recommendation Plan

## 1. Overview

Tài liệu này đề xuất 2 use case AI cho Bookstore:

- `RAG assistant` để hỏi đáp về sách và hỗ trợ khám phá catalog.
- `Behavior-based recommendation` để gợi ý sách cá nhân hóa theo hành vi người dùng.

Mục tiêu là ship được feature thầy yêu cầu với trọng tâm mạnh vào `RAG`, còn `user behavior`
được làm mỏng nhưng vẫn là mô hình AI/ML-based, không dùng rule hard-code.

### Scope

- In scope:
  - RAG trên dữ liệu sách nội bộ của hệ thống.
  - Recommendation theo implicit feedback từ hành vi customer.
  - Tích hợp vào `recommender-ai-service`.
  - Dùng `Cerebras` API qua `LangChain`.
  - Model chính: `qwen-3-235b-a22b-instruct-2507`.
  - Fallback model: `llama3.1-8b`.
- Out of scope:
  - Agent tự gọi tool phức tạp nhiều bước.
  - Fine-tune model riêng.
  - Real-time stream processing quy mô lớn.
  - Event bus A06 nếu nhóm chưa chuyển hẳn sang RabbitMQ.

### Assumptions

- Nhóm muốn ưu tiên điểm trình bày và khả năng demo hơn là độ tối ưu production-grade của AI.
- Frontend hiện đã có màn browse, detail, review, recommendation và có thể thêm 1 panel AI mà
  không phải đổi kiến trúc lớn.
- Có thể bổ sung 1 thư viện vector store local hoặc Postgres-based vào `recommender-ai-service`.

## 2. Current project state

### Current state

`Implemented now`

- `recommender-ai-service` đã tồn tại và expose endpoint `GET /recommendations/<customer_id>/`.
- Recommendation hiện tại lấy:
  - sách đã mua từ `order-service`
  - rating theo sách từ `comment-rate-service`
  - danh sách sách từ `book-service`
- Thuật toán hiện tại chỉ là heuristic:
  - loại sách đã mua
  - tính average rating
  - sort giảm dần theo điểm
- `book-service` hiện chỉ lưu:
  - `title`
  - `author`
  - `price`
  - `stock`
  - `catalog_id`
- `catalog-service` có `name` và `description` cho category.
- `comment-rate-service` có `rating`, `comment`, `created_at`.
- `order-service` có thể suy ra purchase history và quantity.
- `docker-compose.yml` đã có `recommender-db`.

`Partially implemented now`

- Hệ thống đã có đủ dữ liệu tối thiểu để làm RAG cơ bản:
  - title
  - author
  - category id
  - category description
  - review comments
- Hệ thống đã có đủ dữ liệu tối thiểu để làm recommendation behavior-based:
  - ordered books
  - quantities
  - reviews

`Missing today`

- Không có endpoint RAG.
- Không có vector index.
- Không có embedding pipeline.
- Không có kho lưu behavior events riêng.
- Không có feature engineering cho recommendation.
- Không có LLM integration trong `recommender-ai-service`.
- Không có config cho Cerebras / model fallback / prompt policy.
- Không có evaluation tests cho AI outputs.

### Evidence in repo

- Heuristic recommendation: `recommender-ai-service/app/views.py`
- Book metadata: `book-service/app/models.py`
- Category metadata: `catalog-service/app/models.py`
- Order history: `order-service/app/models.py`, `order-service/app/views.py`
- Reviews and comments: `comment-rate-service/app/models.py`, `comment-rate-service/app/views.py`
- Runtime wiring: `docker-compose.yml`

### Gap

| Concern | Current state | Target state | Gap |
|---|---|---|---|
| RAG data source | Raw service data only | Searchable vectorized book knowledge base | Chưa có ingestion/indexing |
| LLM runtime | None | LangChain + Cerebras primary/fallback | Chưa có model client/config |
| Recommendation | Top-rated non-purchased books | Personalized ranking from behavior embeddings + implicit feedback | Chưa có behavior model |
| Explainability | None | Lý do gợi ý và grounded citations | Chưa có output contract |
| Evaluation | REST tests only | AI lexical + real scenario tests | Chưa có AI QA plan |

## 3. Concept and runtime flow

### Use case A: RAG assistant for bookstore

Mục tiêu của RAG không phải trả lời tri thức thế giới chung, mà là trả lời tốt các câu hỏi như:

- "Sách nào phù hợp để học Django cho người mới?"
- "Trong nhóm sách fiction hiện có cuốn nào được đánh giá tốt?"
- "Tóm tắt nhanh các sách của Robert C. Martin đang có trong shop."
- "Nếu tôi thích DDD và Clean Architecture thì nên mua thêm gì?"

### RAG knowledge scope

Mỗi document trong vector store nên là `book knowledge card` gồm:

- Book core fields: title, author, price, stock
- Category name + category description
- Review summary:
  - average rating
  - review count
  - 3 đến 5 review comments tiêu biểu
- Optional derived tags:
  - beginner/intermediate nếu sinh được từ prompt enrichment
  - topics/keywords

### RAG runtime flow

```mermaid
flowchart LR
    User[Customer or Guest] --> Frontend[React frontend]
    Frontend --> RecoSvc[recommender-ai-service]
    RecoSvc --> BookSvc[book-service]
    RecoSvc --> CatalogSvc[catalog-service]
    RecoSvc --> ReviewSvc[comment-rate-service]
    RecoSvc --> VectorStore[(Vector store)]
    RecoSvc --> Cerebras[Cerebras via LangChain]

    BookSvc --> RecoSvc
    CatalogSvc --> RecoSvc
    ReviewSvc --> RecoSvc
```

### RAG response contract

Response nên có cấu trúc rõ để demo và dễ test:

- `answer`
- `sources`
- `matched_books`
- `citations`
- `model_used`
- `fallback_used`

### Use case B: user behavior recommendation

Mục tiêu là recommendation cá nhân hóa đủ thuyết phục nhưng implementation gọn:

- không làm collaborative filtering full-scale
- không cần training pipeline nặng
- không rule-based kiểu "nếu mua A thì gợi ý B"
- vẫn dùng AI/ML bằng cách đưa hành vi vào vector/embedding space rồi rank

### Recommended approach for behavior model

`Recommended`

- Xây `user profile embedding` từ implicit feedback.
- Xây `book embedding` từ metadata + category + review summary.
- Rank theo cosine similarity giữa user vector và book vector.

### Implicit signals to use

- order count
- quantity purchased
- recency of purchase
- review rating
- review text sentiment proxy

### Why this approach fits the project

- Không cần dataset khổng lồ.
- Không cần huấn luyện deep model riêng.
- Vẫn có thể gọi là AI/ML-based vì dùng semantic embeddings + vector similarity.
- Tái sử dụng luôn phần dữ liệu đã chuẩn bị cho RAG.
- Dễ giải thích khi demo: "hệ thống hiểu sở thích đọc của user qua embedding profile".

### Recommendation runtime flow

```mermaid
flowchart LR
    OrderSvc[order-service] --> RecoJob[behavior feature builder]
    ReviewSvc[comment-rate-service] --> RecoJob
    BookSvc[book-service] --> RecoJob
    CatalogSvc[catalog-service] --> RecoJob

    RecoJob --> UserProfile[(user_behavior_profile)]
    RecoJob --> BookProfile[(book_embedding_index)]

    Frontend --> RecoSvc[recommender-ai-service]
    RecoSvc --> UserProfile
    RecoSvc --> BookProfile
    RecoSvc --> Cerebras
```

### Failure behavior

- Nếu vector index chưa sẵn sàng:
  - recommendation fallback sang heuristic hiện tại.
- Nếu Cerebras primary model lỗi:
  - fallback sang `llama3.1-8b`.
- Nếu cả 2 model lỗi:
  - trả về grounded non-LLM response từ retrieval results hoặc ranking results.

## 4. Implementation approach

### Recommended product use cases

#### RAG use cases to ship

1. `Ask about books in catalog`
   - User hỏi sách theo chủ đề, tác giả, category, mức giá, độ phù hợp.
2. `Compare candidate books`
   - User hỏi nên chọn giữa 2 đến 3 sách đang có trong shop.
3. `Review-grounded discovery`
   - User hỏi sách nào được khen nhiều hoặc phù hợp cho người mới.
4. `Recommendation explanation`
   - Khi frontend hiển thị sách gợi ý, user có thể hỏi "vì sao hệ thống gợi ý sách này?".

#### Behavior recommendation use cases to ship

1. `Home personalized recommendations`
   - Sau login, customer thấy top N sách phù hợp sở thích.
2. `Because you bought/reviewed`
   - Trả kèm explanation ngắn dựa trên embedding-nearest evidence.
3. `Cold-start customer fallback`
   - Nếu user chưa có order/review, dùng popular books theo semantic cluster + rating.

### Layer ownership

- `Presentation`
  - New API endpoints tại `recommender-ai-service/app/urls.py`
  - Request/response shaping trong `app/views.py`
- `Application`
  - Service functions cho ingestion, retrieval, ranking, fallback
- `Infrastructure`
  - LangChain Cerebras client
  - Vector store adapter
  - HTTP clients gọi book/catalog/review/order services
  - Optional tables trong `recommender-db`

### Recommended architecture inside recommender-ai-service

- `rag_service.py`
  - build prompt
  - retrieve top-k docs
  - call primary/fallback model
- `indexing_service.py`
  - fetch books/categories/reviews
  - build documents
  - upsert embeddings
- `behavior_service.py`
  - aggregate user interactions
  - compute user profile vectors
  - rank books
- `clients.py`
  - wrap downstream REST calls
- `settings/config.py`
  - load model names, API keys, index params

### Data and storage changes

- `Required`
  - vector store for book documents
  - lightweight persistence for user behavior profiles or materialized features
- `Optional`
  - cache table cho RAG answers / top recommendations
  - offline snapshot table cho analytics
- `Not needed`
  - thay đổi schema của `book-service`, `order-service`, `comment-rate-service` để ship bản đầu
- `Unknown pending investigation`
  - có cần `pgvector` hay dùng local `FAISS/Chroma` trong container

### Recommended vector store choice

| Option | Pros | Cons | Recommendation |
|---|---|---|---|
| `FAISS` local file | Nhanh, dễ demo, ít phụ thuộc | Không chia sẻ state tốt giữa container restart | Tốt cho assignment/demo |
| `Chroma` local persistent | Dễ dùng với LangChain | Thêm dependency runtime | Tốt nếu muốn persistence đơn giản |
| `pgvector` in Postgres | Bám `recommender-db`, kiến trúc sạch hơn | Cần enable extension, thêm setup Docker | Tốt nhất nếu nhóm chấp nhận sửa infra |

`Recommendation`

- Nếu mục tiêu là ship nhanh: dùng `FAISS` hoặc `Chroma`.
- Nếu mục tiêu là báo cáo kiến trúc đẹp hơn: dùng `pgvector` trên `recommender-db`.

### Config change plan

`docker-compose.yml`

- Add:
  - `CEREBRAS_API_KEY`
  - `CEREBRAS_PRIMARY_MODEL=qwen-3-235b-a22b-instruct-2507`
  - `CEREBRAS_FALLBACK_MODEL=llama3.1-8b`
  - `RAG_TOP_K=5`
  - `VECTOR_STORE_PATH=/data/vectorstore`
  - `EMBEDDING_MODEL=<langchain-supported embedding model>`

`recommender-ai-service/requirements.txt`

- Add LangChain packages needed for:
  - Cerebras chat model integration
  - embeddings
  - vector store

`recommender-ai-service` runtime code

- Read all config from environment variables.
- Remove hard-coded AI settings from view logic.

### Prompting strategy

- System prompt phải ép model:
  - chỉ trả lời theo bookstore data retrieved
  - nếu thiếu dữ liệu thì nói thiếu dữ liệu
  - không bịa sách không có trong catalog
  - ưu tiên trả lời ngắn, có bullet khi so sánh
- Retrieval prompt nên phân biệt:
  - `catalog QA`
  - `book comparison`
  - `personalized recommendation explanation`

### Security

- Không để lộ `CEREBRAS_API_KEY` trong repo.
- Guest có thể dùng catalog RAG nhưng không được truy cập behavior profile.
- Customer chỉ được hỏi explanation cho chính recommendation của họ.
- Internal indexing endpoints nếu có phải yêu cầu `X-Internal-Token`.

## 5. Planned changes and file impact

| Path | Action | Brief change | Why |
|---|---|---|---|
| `docs/bookstore/AI_RAG_RECOMMENDATION_PLAN.md` | Add | Tài liệu thiết kế và execution plan | Căn chỉnh team trước khi code |
| `recommender-ai-service/requirements.txt` | Modify | Thêm LangChain, vector store, AI deps | Chạy RAG và ranking |
| `recommender-ai-service/app/urls.py` | Modify | Thêm endpoints cho RAG, indexing, behavior recommendations | Expose AI features |
| `recommender-ai-service/app/views.py` | Modify | Tách heuristic cũ và thêm orchestration mới | Entry point cho feature |
| `recommender-ai-service/app/tests.py` | Modify | Thêm unit/integration tests cho AI fallback và contracts | Bảo vệ behavior |
| `recommender-ai-service/app/rag_service.py` | Add | Retrieval + prompt + model fallback | Core RAG logic |
| `recommender-ai-service/app/indexing_service.py` | Add | Build documents và upsert vector index | Ingestion pipeline |
| `recommender-ai-service/app/behavior_service.py` | Add | Build user profile vectors và ranking | Personalized recommendation |
| `recommender-ai-service/app/clients.py` | Add | REST wrappers cho downstream services | Giảm lặp và dễ test |
| `recommender-ai-service/app/models.py` | Modify | Optional thêm tables cho snapshot/profile/cache | Lưu feature hoặc cache |
| `docker-compose.yml` | Modify | Inject AI env vars, persistence volume nếu cần | Runtime config |
| `frontend/src/**` | Modify | Add AI chat panel và personalized recommendation widgets | Demo end-to-end |

### API contract impact

Proposed endpoints:

- `GET /recommendations/<customer_id>/`
  - giữ endpoint cũ nhưng đổi engine bên trong
- `POST /recommendations/explain/`
  - input: `customer_id`, `book_id`
- `POST /rag/query/`
  - input: `question`, optional `customer_id`
- `POST /rag/reindex/`
  - internal/system endpoint

### DB migration impact

- `Optional`
  - `BookKnowledgeSnapshot`
  - `UserBehaviorProfile`
  - `RecommendationCache`

### Observability impact

- Log:
  - retrieval hit count
  - model used
  - fallback used
  - response latency
  - recommendation source mode: `personalized`, `cold_start`, `heuristic_fallback`

### Deployment impact

- Volume cho vector index nếu dùng file-based store.
- Secrets injection cho Cerebras API key.
- Có thể thêm management command để reindex khi seed data xong.

## 6. Definition of done

- User có thể hỏi đáp về catalog sách qua endpoint RAG.
- Câu trả lời có grounding từ dữ liệu sách nội bộ.
- Customer login thấy recommendation cá nhân hóa không còn chỉ là top-rated chung.
- Recommendation có explanation ngắn, không bịa lý do.
- Nếu model chính lỗi, hệ thống fallback sang `llama3.1-8b`.
- Nếu AI path lỗi, hệ thống vẫn degrade an toàn:
  - RAG trả lỗi rõ ràng hoặc retrieval-only response
  - recommendation trả heuristic hiện có
- Tests pass.
- Docker config và tài liệu chạy local được cập nhật.

## 7. Testing and verification

### Unit tests

- document builder từ book + category + review
- fallback model selection
- recommendation ranker với weighted implicit signals
- cold-start fallback

### Integration tests

- reindex flow gọi đủ downstream services
- `/rag/query/` trả `answer` + `sources`
- `/recommendations/<customer_id>/` trả ranked ids + explanation mode

### Lexical tests

Input:
`Sach nao phu hop cho nguoi moi hoc Django?`

Expected anchors:

- mention ít nhất một sách có trong catalog
- có lý do bám title/category/review
- không bịa sách ngoài DB

Forbidden patterns:

- "Tôi không có dữ liệu" khi retrieval có hit
- nêu book không tồn tại trong `book-service`

Input:
`Vi sao he thong goi y cuon sach nay cho toi?`

Expected anchors:

- nhắc tới tín hiệu hành vi như đã mua, đã review, hoặc category tương đồng
- không dùng câu giải thích generic kiểu "vì nó phổ biến"

### Real tests

Input:
`POST /rag/query/`
```json
{
  "question": "Neu toi thich Clean Architecture thi shop con sach nao gan nhu vay?"
}
```

Expected final behavior:

- Hệ thống trả về 1 câu trả lời grounded bằng các sách hiện có.
- Có `sources` hoặc `matched_books`.
- Nếu không có sách đủ gần, hệ thống nói rõ không tìm thấy thay vì bịa.

Input:
`GET /recommendations/7/`

Required fixture state:

- Customer 7 đã mua ít nhất 2 sách technical
- có ít nhất 1 review rating cao

Expected final behavior:

- top recommendations nghiêng về cùng nhóm semantic/category
- không trả lại sách user đã mua

### Manual QA scenarios

- Guest mở chat AI ở trang browse.
- Customer mở chat AI ở trang book detail.
- Customer xem block `Recommended for you`.
- Admin trigger reindex sau khi seed data.

## 8. Sequential implementation plan

### Step 1

- Objective: chốt AI contract và config
- Affected area: `recommender-ai-service`, `docker-compose.yml`
- Dependency: none
- Output artifact: env config + dependency list
- Validation: service boot được với config rỗng có guard rõ

### Step 2

- Objective: build indexing pipeline cho RAG
- Affected area: downstream clients, document builder, vector store
- Dependency: Step 1
- Output artifact: `rag_service.py`, `indexing_service.py`
- Validation: reindex sinh ra vector index hợp lệ

### Step 3

- Objective: expose RAG query endpoint
- Affected area: `app/views.py`, `app/urls.py`
- Dependency: Step 2
- Output artifact: `/rag/query/`
- Validation: lexical + integration tests

### Step 4

- Objective: build behavior feature aggregation
- Affected area: `behavior_service.py`
- Dependency: Step 2
- Output artifact: user profile vectors
- Validation: deterministic ranking tests

### Step 5

- Objective: replace heuristic recommendation bằng personalized ranking
- Affected area: `app/views.py`
- Dependency: Step 4
- Output artifact: upgraded `/recommendations/<customer_id>/`
- Validation: customer-specific scenarios

### Step 6

- Objective: add explanation layer và graceful fallback
- Affected area: RAG prompt chain, recommendation response
- Dependency: Steps 3-5
- Output artifact: explanation contract
- Validation: primary/fallback/error-path tests

### Step 7

- Objective: frontend integration và demo flow
- Affected area: `frontend/src/**`
- Dependency: Steps 3-6
- Output artifact: AI chat + personalized cards
- Validation: manual E2E demo

## 9. Commit plan

### Commit 1

- Commit message: `feat(recommender-ai): add AI runtime config and dependencies`
- Objective: chuẩn bị môi trường Cerebras + LangChain + vector store
- Files/modules affected:
  - `recommender-ai-service/requirements.txt`
  - `docker-compose.yml`
- Config changes included:
  - Cerebras env vars
  - vector store path
- Risk note:
  - dependency mismatch LangChain packages
- Verification:
  - container build thành công

### Commit 2

- Commit message: `feat(rag): add bookstore document ingestion and vector indexing`
- Objective: tạo knowledge base từ book/category/review
- Files/modules affected:
  - `recommender-ai-service/app/indexing_service.py`
  - `recommender-ai-service/app/clients.py`
  - optional model/cache files
- Config changes included:
  - top-k / embedding model
- Risk note:
  - downstream service payload không đồng nhất
- Verification:
  - reindex command chạy xong và có documents

### Commit 3

- Commit message: `feat(rag): add catalog question answering endpoint with model fallback`
- Objective: ship use case RAG chính
- Files/modules affected:
  - `recommender-ai-service/app/rag_service.py`
  - `recommender-ai-service/app/views.py`
  - `recommender-ai-service/app/urls.py`
- Risk note:
  - prompt hallucination nếu retrieval yếu
- Verification:
  - lexical tests cho 5 câu hỏi mẫu

### Commit 4

- Commit message: `feat(recommendation): add behavior-based semantic ranking`
- Objective: thay heuristic bằng personalized AI-lite ranking
- Files/modules affected:
  - `recommender-ai-service/app/behavior_service.py`
  - `recommender-ai-service/app/views.py`
- Risk note:
  - cold-start users ít data
- Verification:
  - tests cho warm user và cold-start user

### Commit 5

- Commit message: `test(recommender-ai): add AI lexical, integration, and fallback coverage`
- Objective: bảo vệ behavior AI paths
- Files/modules affected:
  - `recommender-ai-service/app/tests.py`
  - optional new test modules
- Risk note:
  - flaky nếu test đụng model thật
- Verification:
  - local deterministic tests pass

### Commit 6

- Commit message: `feat(frontend): add AI assistant and personalized recommendations UI`
- Objective: hoàn thiện demo
- Files/modules affected:
  - `frontend/src/**`
- Risk note:
  - UX chưa tốt nếu loading chậm
- Verification:
  - manual end-to-end demo

## 10. Recommended final use case narrative for presentation

### RAG narrative

- Customer vào trang chủ hoặc trang book detail.
- Customer hỏi bằng ngôn ngữ tự nhiên về sách muốn mua.
- Hệ thống tìm các sách phù hợp trong chính catalog của shop.
- LLM tổng hợp câu trả lời grounded bằng metadata và review.
- Customer nhận được câu trả lời có ích hơn search keyword thuần túy.

### User behavior narrative

- Customer mua và review vài cuốn sách.
- Hệ thống gom các tín hiệu hành vi này thành `user taste profile`.
- Mỗi cuốn sách cũng có semantic representation riêng.
- Recommendation engine so khớp hai vector để tìm sách gần sở thích.
- Hệ thống hiển thị top recommendations và giải thích vì sao được gợi ý.

## 11. Open questions

- Embedding model cụ thể sẽ dùng gì với LangChain trong môi trường Cerebras hiện có.
- Nhóm muốn chọn `FAISS/Chroma` để ship nhanh hay `pgvector` để báo cáo đẹp hơn.
- Frontend muốn AI assistant ở:
  - home page
  - browse page
  - book detail page
  - hay cả ba
- Có cần reindex tự động sau khi admin tạo/sửa book hoặc review không, hay manual reindex là đủ cho assignment.

## 12. Risks

- `High`: dữ liệu sách hiện còn mỏng, chưa có description/synopsis thật nên RAG cần enrichment từ
  category + reviews, nếu không câu trả lời sẽ nông.
- `Medium`: nếu dùng model lớn từ Cerebras trực tiếp cho mọi request, latency có thể cao.
- `Medium`: recommendation behavior-based sẽ kém chính xác khi dataset demo quá nhỏ.
- `Low`: fallback heuristic vẫn giữ được khả năng demo nếu AI ranking chưa ổn định.

## 13. Recommendation

Hướng nên chọn để vừa mạnh phần AI vừa kịp ship:

1. Lấy `RAG` làm feature chính để trình bày.
2. Làm `user behavior recommendation` theo semantic embedding + implicit feedback, không train deep
   model riêng.
3. Reuse cùng một `book knowledge representation` cho cả RAG và recommendation.
4. Giữ heuristic cũ làm safety fallback để demo không gãy.

Đây là phương án bao quát nhất nhưng vẫn thực dụng với trạng thái repo hiện tại.
