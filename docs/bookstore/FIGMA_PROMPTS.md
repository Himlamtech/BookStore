# Bookstore Figma Prompt Bundle

## Overview

Tài liệu này là bundle prompt để team dùng với agent sinh wireframe hoặc Figma cho Bookstore.
Mục tiêu không phải tạo UI "đẹp chung chung", mà tạo ra một bộ màn hình bám sát current-state của
repo và target-state của bundle tài liệu hiện tại.

Bundle này ưu tiên ba nhóm màn hình:

- `User`: storefront, cart, checkout, order, review, recommendation
- `Admin`: catalog, order operations, payment, shipment
- `Manager / BI`: executive dashboard, funnel, revenue, operational insight

## Current state

Các nhận định dưới đây bám theo repo hiện tại:

- Frontend Django cũ đã bị xoá; các màn hình demo trước đây từng tồn tại dưới dạng template server-side.
- Legacy UI từng có các màn hình: home, customer dashboard, book list, book detail, cart, orders,
  order detail, reviews, recommendations, staff dashboard, manager dashboard, books management,
  category management, payments, shipments, staff orders.
- Legacy UI đủ để chứng minh flow nhưng còn thiên về template demo:
  - nhiều bảng và form thẳng hàng
  - visual hierarchy còn mỏng
  - phần manager/reporting mới chỉ là KPI thô
  - funnel và BI chưa có data storytelling
- Current backend đã có `auth-service` và permission-aware API boundary, nhưng browser entry hiện
  vẫn đang trộn customer và admin trong cùng một shell.

## Target state

UI/UX target cho Bookstore nên đi theo hướng:

- `editorial commerce` cho trải nghiệm mua sách
- `operations cockpit` cho staff/admin
- `premium BI workspace` cho manager/reporting

Nghĩa là cùng một product family, nhưng mỗi actor có bầu không khí riêng:

- `User`: ấm, giàu cảm hứng đọc sách, dễ mua hàng
- `Admin`: rõ ràng, hành động nhanh, ít nhiễu
- `Manager / BI`: sắc nét, data-first, sang nhưng không nặng nề

## Assumptions

- Prompt bên dưới dùng tiếng Anh để tăng chất lượng sinh Figma của agent.
- Copy trong UI mặc định là English.
- Customer flow cần cả desktop và mobile.
- Admin và BI ưu tiên desktop-first với canvas rộng `1440px`.
- Dữ liệu funnel/BI hiện chưa đầy đủ trong backend; Figma được phép dùng realistic mock data để
  kể chuyện, nhưng không được bịa tính năng ngoài scope Bookstore.

## Design Direction

### Visual concept

`A modern bookstore control tower`: cảm giác giao giữa hiệu sách cao cấp, magazine editorial, và
workspace BI hiện đại.

### Color palette

Dùng palette ấm và trưởng thành, tránh tím và tránh vibe SaaS generic:

| Token | Hex | Usage |
|---|---|---|
| `Ink` | `#1F1A17` | main text, chart labels, headline |
| `Paper` | `#F7F1E8` | main background |
| `Porcelain` | `#FFFDF9` | cards, panels |
| `Walnut` | `#7C4A2D` | primary CTA, active chart highlight |
| `Amber` | `#C58B39` | accent, revenue highlight |
| `Forest` | `#2F6B57` | success, completed state |
| `Brick` | `#A5483F` | warning/drop-off/risk |
| `Slate` | `#5C6874` | secondary labels |
| `Mist` | `#E7DDD0` | borders, separators |
| `Midnight Green` | `#143A36` | BI hero panels, dark contrast zone |

### Typography

- Heading font: `Fraunces` or `Cormorant Garamond`
- UI/body font: `Manrope`
- Data/metric font: `IBM Plex Sans` or `JetBrains Mono` for compact labels and numbers

### Layout system

- Desktop grid: `12 columns`, `80px` outer margin, `24px` gutters
- Tablet grid: `8 columns`
- Mobile grid: `4 columns`, `20px` side padding
- Base spacing scale: `4 / 8 / 12 / 16 / 24 / 32 / 48 / 64`
- Radius: `16px` cards, `12px` inputs, `999px` pills
- Shadows: soft, warm, low-contrast; no heavy neumorphism

### Visual language rules

- Use layered paper-like surfaces, not flat white rectangles.
- Use generous whitespace and sharp hierarchy.
- Mix cards, shelves, timeline strips, annotated charts, and editorial banners.
- Keep tables readable, but never let the whole page become "a spreadsheet in Figma".
- Use charts only when they answer a concrete business question.
- Use subtle illustration motifs: page edges, bookmarks, shelf lines, chapter dividers.
- Avoid stock-photo hero sections.

### State colors

- `Success / delivered / completed`: Forest on pale mint
- `Pending / reserved / processing`: Amber on warm sand
- `Risk / cancelled / stockout / drop-off`: Brick on pale rose
- `Neutral / draft / no data`: Slate on soft gray-beige

## Prompting Rules For The Figma Agent

Always include these constraints when generating:

- Create real product wireframes, not moodboards.
- Show meaningful content density and realistic e-commerce + analytics modules.
- Keep the layout elegant but operationally believable.
- Use bookstore-specific copy, not generic startup placeholders.
- Use realistic chart titles and data labels.
- Design components so they can become a reusable design system.
- Distinguish clearly between customer surfaces and admin/BI surfaces.
- Never use purple gradients, glassmorphism overload, or crypto-dashboard styling.
- Prefer warm neutrals, editorial typography, and premium commerce details.

## Screen Inventory

| ID | Screen | Actor | Purpose | Priority |
|---|---|---|---|---|
| `S01` | Global entry / actor router | All | Chọn luồng User, Admin, Manager | High |
| `S02` | Customer home dashboard | User | Tóm tắt hoạt động mua sách | High |
| `S03` | Browse and search books | User | PLP/storefront | High |
| `S04` | Book detail | User | PDP + reviews + recommendation hints | High |
| `S05` | Cart and checkout | User | Chốt mua hàng | High |
| `S06` | Orders and order detail | User | Theo dõi purchase lifecycle | High |
| `S07` | Reviews and recommendations | User | Community + discovery | Medium |
| `S08` | Staff operations dashboard | Admin | Điều phối tác vụ vận hành | High |
| `S09` | Catalog and inventory management | Admin | CRUD sách, danh mục, stock | High |
| `S10` | Order, payment, shipment operations | Admin | Workflow xử lý đơn | High |
| `S11` | Manager executive dashboard | Manager | KPI tổng quan | High |
| `S12` | Funnel analytics dashboard | Manager | Phân tích chuyển đổi end-to-end | High |
| `S13` | Revenue and retention dashboard | Manager | Doanh thu, cohort, repeat purchase | Medium |
| `S14` | System workflow monitor | System/Admin | Quan sát automation và failures | Medium |

## Current Template Mapping

| Legacy flow or screen | Target prompt | Upgrade focus |
|---|---|---|
| Legacy landing screen | `S01` | từ demo console thành actor-aware entry experience |
| Legacy customer dashboard | `S02` | từ switch-customer demo thành customer home thật |
| Legacy browse screen | `S03` | từ filter grid cơ bản thành curated storefront |
| Legacy product detail screen | `S04` | từ detail page cơ bản thành PDP có sức thuyết phục |
| Legacy cart screen | `S05` | từ form thao tác thành checkout trải nghiệm tốt |
| Legacy order list + detail | `S06` | từ list/detail rời thành purchase tracking flow rõ |
| Legacy reviews + recommendations | `S07` | nối community với discovery trong một trải nghiệm |
| Legacy staff dashboard | `S08` | từ shortcut dashboard thành operations cockpit |
| Legacy catalog management | `S09` | từ CRUD form thành workspace quản lý catalog |
| Legacy operations tables | `S10` | hợp nhất workflow thay vì chia nhỏ bảng ngây thơ |
| Legacy manager dashboard | `S11` | nâng từ KPI thô thành executive BI |
| reporting/funnel chưa có màn hình riêng | `S12` + `S13` | bổ sung BI storytelling và conversion analysis |
| service-to-service runtime chưa có UI riêng | `S14` | làm rõ `System` actor trong vận hành |

## Master Prompt

Dùng prompt này khi muốn agent sinh một pack tổng thể trước:

```text
Design a premium Figma wireframe pack for a microservice-based online bookstore called BookStore.

The product has three actor groups:
1. Customer: browse books, search, view book details, add to cart, checkout, track orders, review purchased books, view recommendations.
2. Admin/Staff: manage books, categories, inventory, customer orders, payment workflow, and shipment workflow.
3. Manager/BI: monitor executive KPIs, funnel conversion, revenue, top products, operational bottlenecks, and fulfillment health.

Current product reality:
- The existing system already had these flows in a rough server-rendered demo before the frontend reset: home, customer dashboard, books, book detail, cart, orders, reviews, recommendations, staff dashboard, manager dashboard, catalog management, payments, shipments, and staff order operations.
- Authentication and actor claims already exist in the backend, so the design should reflect separate customer and admin entry lanes instead of a single shared login surface.
- The BI layer is currently naive and underdesigned, so the new design should significantly upgrade the information architecture, layout clarity, and visual storytelling.

Design direction:
- Blend editorial bookstore aesthetics with modern BI workspace clarity.
- Warm neutral palette, premium paper-like surfaces, elegant serif headlines, clean sans-serif UI text, and compact data labels.
- Avoid generic SaaS purple, crypto style, neon gradients, or cluttered dashboards.
- Use a 12-column desktop grid and reusable cards, filters, charts, data tables, and workflow modules.

Deliverables:
- Desktop-first screens for all admin and BI experiences at 1440px width.
- Desktop and mobile variants for core customer flows.
- Consistent component system with navigation, KPI cards, tables, chart modules, status chips, forms, and action bars.
- Realistic placeholder content specific to bookstore commerce and operations.

Please generate:
- one cohesive design system direction
- a global shell/navigation pattern
- customer storefront screens
- admin operation screens
- a sophisticated BI dashboard suite
- clear empty, loading, error, and no-permission states
- wireframes that are detailed enough for engineering handoff
```

## Detailed Screen Prompts

### `S01` Global Entry / Actor Router

```text
Design a 1440px desktop landing screen for BookStore that acts as a role-aware entry point into the product.

Purpose:
- Let a viewer immediately understand that this bookstore has separate experiences for Customer, Admin/Staff, and Manager/BI.
- Present the system as a polished platform, not a student CRUD demo.

Layout:
- Left side: large editorial hero panel with a refined bookstore visual mood, headline, short product narrative, and subtle metrics.
- Right side: three large pathway cards for Customer Journey, Staff Operations, and Manager Intelligence.
- Below the fold: a compact operations snapshot with recent orders, payment state, shipment state, and service health summary.

Visual tone:
- Premium bookstore meets control center.
- Warm paper background, dark ink text, walnut CTAs, forest/amber/brick status accents.

Required modules:
- Brand mark and top navigation
- Hero banner
- Three actor entry cards with summaries and example tasks
- Quick KPI strip: books, customers, orders, categories
- Recent orders snapshot table or cards
- Service notices / alerts area

Interaction cues:
- Each actor card should feel like entering a distinct workspace.
- Manager card must visually suggest analytics and BI sophistication.
```

### `S02` Customer Home Dashboard

```text
Design a customer dashboard for an online bookstore at both desktop 1440px and mobile 390px.

Purpose:
- Give the customer a calm, premium, highly usable home base after login.
- Highlight active cart, latest orders, recommendations, and next actions.

Layout requirements:
- Personalized welcome banner with the customer's name, current reading mood, and one clear CTA.
- KPI row: items in cart, active orders, wishlist/recommendation count, delivered orders.
- Main content split into:
  - continue shopping / featured books
  - latest orders with order status
  - recommendation carousel or shelf
  - quick access to reviews and account activity

UI style:
- More editorial and lifestyle-oriented than admin screens.
- Use bookshelf metaphors lightly: shelf rows, book-card rhythm, warm textures.

Required states:
- First-time user with no orders
- Returning user with recent orders
- Empty recommendation state

Design constraints:
- Keep hierarchy clean and mobile-friendly.
- Do not overload with analytics; this is a customer experience screen, not a dashboard for operators.
```

### `S03` Browse And Search Books

```text
Design a premium bookstore product listing page for desktop and mobile.

Purpose:
- Help customers browse, search, filter, and compare books quickly.
- Make the catalog feel curated, not like a plain grid.

Required modules:
- Search bar with elegant filter tray
- Filter chips for category, stock, price sort, rating, and recommendation tags
- Category rail or tab system
- Product grid with strong book-card identity
- Active cart summary floating module
- Optional editorial highlight banner such as "Staff Picks" or "New Arrivals"

Book card content:
- cover placeholder
- title
- author
- price
- rating and review count
- stock state
- add-to-cart control
- save/share affordance

Behavior:
- Desktop should support rich filter + compare behavior.
- Mobile should collapse filters into a bottom sheet or modal.
- Show no-result state with useful recovery actions.

Aesthetic:
- Use whitespace, shelf rhythm, and premium commerce styling.
- Avoid generic marketplace visuals.
```

### `S04` Book Detail

```text
Design a 1440px desktop and 390px mobile product detail page for a bookstore.

Purpose:
- Convince the user to purchase the book.
- Surface reviews, metadata, and related recommendations without clutter.

Information architecture:
- Primary area: large book cover, title, author, price, stock, format, category, rating, short synopsis
- Purchase box: quantity selector, add to cart, buy now, delivery estimate
- Lower sections:
  - full description
  - review summary with rating breakdown
  - selected review cards
  - "you may also like" recommendations

Interaction:
- Review call-to-action should only appear as a contextual affordance for eligible customers.
- Out-of-stock state should still preserve recommendation and notify-me interactions.

Visual direction:
- Elegant editorial composition with strong typography.
- The book itself should feel like the hero object.
```

### `S05` Cart And Checkout

```text
Design a combined cart and checkout experience for a bookstore, with desktop 1440px and mobile 390px variants.

Purpose:
- Make checkout feel trustworthy, calm, and efficient.
- Reduce friction while still exposing the order workflow clearly.

Desktop layout:
- Left: cart items grouped in a clear list with thumbnails, quantity steppers, item totals, remove controls
- Right: sticky order summary card with subtotal, shipping, payment method selector, promo placeholder, total, and primary checkout CTA
- Secondary section for shipping address and delivery notes

Required states:
- Normal cart with multiple items
- Empty cart
- Low stock warning
- Payment method selection
- Validation error for address

Design details:
- Use clean separators, strong price hierarchy, and trustworthy checkout language.
- Show a subtle order lifecycle hint such as stock reserved, payment reserved, shipment prepared.

Avoid:
- Long intimidating forms
- Hard-to-scan multi-column chaos on mobile
```

### `S06` Orders And Order Detail

```text
Design two related customer screens:
1. Order history listing
2. Detailed order tracking page

Purpose:
- Let customers see what they purchased and exactly where each order is in the workflow.

Order history requirements:
- Filter by status
- Compact order cards or rows with total, date, item count, payment state, shipment state
- Clear CTA to open detail

Order detail requirements:
- Timeline for order lifecycle: placed, payment reserved, payment confirmed, shipment processing, shipped, delivered
- Order item breakdown
- Payment panel
- Shipment panel
- Delivery address panel
- Contextual review CTA after delivery

Visual tone:
- Customer-friendly tracking, not a back-office logistics screen.
- Use calm progress timelines and status chips.

States:
- Pending
- Confirmed
- Cancelled
- Delivered
- Partial failure / support-needed state
```

### `S07` Reviews And Recommendations

```text
Design a customer-facing community and recommendation screen for BookStore.

Purpose:
- Combine review writing, review history, and personalized recommendation discovery in one coherent experience.

Layout:
- Left side: review composer with rating control, purchased-book selector, text area, and posting rules
- Right side: recommendation shelf with "because you bought..." logic
- Lower section: review history table or cards with edit/delete affordances

Important UX note:
- The screen should communicate that only delivered purchases can be reviewed.
- Recommendations should feel curated and intelligent even if the underlying system is heuristic.

Visual direction:
- Warm, elegant, editorial.
- Mix social proof and discovery without feeling like a social network.
```

### `S08` Staff Operations Dashboard

```text
Design a 1440px staff operations dashboard for BookStore.

Purpose:
- Give staff a clear operational cockpit for the day.
- Prioritize actions over passive metrics.

Top modules:
- KPI row: books, categories, customers, orders
- Operational queue cards: reserved payments, pending shipments, low-stock books, orders needing attention
- Shortcut cards: manage books, categories, customers, orders, payments, shipments
- Recent orders panel with workflow status

Layout:
- Header with date range and branch / channel filters
- Main area split into urgent queue, live workflow summary, and recent operational events
- Right rail or lower strip for notices, anomalies, and manual actions

Style:
- More disciplined and efficient than customer screens.
- Still use the same brand family, but reduce editorial flourish.
```

### `S09` Catalog And Inventory Management

```text
Design a catalog and inventory management workspace for bookstore staff.

Purpose:
- Let staff create, update, and review books and categories without the interface feeling like raw admin CRUD.

Required modules:
- Split view or tab system for Books and Categories
- Book inventory table with stock health, price, category, and last update
- Side panel or modal form for create/update
- Bulk actions for stock adjustment, category assignment, archive
- Search, filters, and sort

Important UX details:
- Make stock health visible using badges, mini bars, or risk indicators
- Distinguish catalog editing from inventory adjustment
- Preserve readability when the table becomes dense

Visual direction:
- Structured and efficient, with refined panels and compact forms
- Avoid plain database-table aesthetics
```

### `S10` Order, Payment, And Shipment Operations

```text
Design a unified operations screen for bookstore staff to manage orders, payments, and shipments.

Purpose:
- Replace separate naive tables with a coordinated workflow workspace.
- Help staff move an order from pending to completed with full visibility.

Layout idea:
- Top filter and search bar
- Center: order list or Kanban-like workflow table
- Right detail drawer for selected order
- Bottom or secondary strip for payment and shipment actions

Required data modules:
- order id, customer, items, total
- payment status and next payment action
- shipment status and next shipment action
- order status update control
- notes / audit trail / system warnings

Interaction:
- Selecting an order should reveal all dependent workflow objects.
- Actions must be obvious: confirm payment, complete payment, mark processing, mark shipped, mark delivered, cancel when allowed.

Tone:
- Operational command center, not consumer UI.
```

### `S11` Manager Executive Dashboard

```text
Design a high-end BI executive dashboard for the manager of an online bookstore.

Canvas:
- 1440px desktop

Business purpose:
- Give the manager a fast, elegant overview of bookstore performance.
- Show both business health and operational risk in one screen.

Required KPI cards:
- total orders
- confirmed revenue
- pending payments
- pending shipments
- active customers
- average order value

Required visual modules:
- revenue trend line chart
- order status distribution
- top-selling books
- category performance bar chart
- operational alerts panel
- recent critical events or approvals queue

Layout:
- Strong executive hero row
- Mixed chart and insight cards below
- One area for actionable items, not just passive charts

Design direction:
- Premium BI, warm but sharp.
- Dark green or deep ink highlight zones are allowed for contrast.
- Use annotated insights, not charts floating without explanation.
```

### `S12` Funnel Analytics Dashboard

```text
Design a sophisticated funnel analytics dashboard for BookStore that explains customer conversion from discovery to post-purchase engagement.

Canvas:
- 1440px desktop

Funnel stages to visualize:
1. Home / landing visits
2. Search or category exploration
3. Book detail views
4. Add to cart
5. Checkout started
6. Order placed
7. Payment confirmed
8. Shipment delivered
9. Review posted or repeat visit

Business goal:
- Help the team understand where customers drop off and where the bookstore should improve UX or operations.

Required modules:
- large funnel visualization with stage-by-stage conversion
- drop-off annotations with red or amber callouts
- side panel for segmented filters such as channel, category, customer type, date range
- supporting charts: conversion by category, conversion by device, cart abandonment trend, repeat purchase trend
- an insight panel with 3-5 written observations

Narrative expectations:
- Make the dashboard feel like a real BI product, not a simple stack of bars.
- Use labels that tell a story: "High intent but weak checkout completion", "Delivery success strong, post-purchase review weak", etc.

Visual direction:
- Strong hierarchy, refined chart system, elegant filter architecture, premium analytics styling.
```

### `S13` Revenue And Retention Dashboard

```text
Design a manager-facing revenue and retention dashboard for BookStore.

Purpose:
- Go beyond simple revenue totals and show the health of repeat purchasing.

Required metrics:
- gross revenue
- confirmed revenue
- average order value
- repeat customer rate
- reviews per delivered order
- revenue by category

Required chart modules:
- monthly revenue trend
- category revenue contribution
- top books by revenue
- retention cohort heatmap
- repeat vs first-time customer split

Layout:
- Executive metric band
- Two-column chart zone
- Lower cohort and customer quality section

Style:
- Serious BI, but still aligned to bookstore branding.
- Use warm neutrals and polished chart cards with concise annotations.
```

### `S14` System Workflow Monitor

```text
Design a workflow monitoring screen for internal system operations in BookStore.

Purpose:
- Visualize the system actor and service-to-service automations that happen behind the scenes.
- Help operators understand reserve, confirm, ship, cancel, and compensation flows.

Required modules:
- service map or workflow timeline for customer-service, cart-service, order-service, pay-service, ship-service, comment-rate-service, recommender-ai-service
- event or request log stream
- status cards for reserve stock, reserve payment, reserve shipment, restore stock, verify review eligibility, recommendation compute
- failure and retry panel
- compensation flow panel

Visual direction:
- More technical than the manager dashboard, but still clean and polished.
- Think "internal operations observability" with bookstore branding restraint.

Do not turn this into a DevOps cloud dashboard.
It should stay tied to business workflows.
```

## Wireframe-Only Modifier

Nếu team muốn ra wireframe trước khi lên visual đầy đủ, thêm đoạn này vào cuối prompt:

```text
Generate this as a mid-fidelity wireframe first.
Use grayscale and muted warm neutrals only.
Focus on layout, hierarchy, chart placement, navigation, component rhythm, and annotated interaction notes.
Do not spend detail budget on final illustrations or decorative textures.
```

## High-Fidelity Modifier

Nếu team muốn đi thẳng lên visual polished, thêm đoạn này:

```text
Generate this as a high-fidelity product design.
Apply the warm editorial bookstore palette, premium serif headlines, refined data cards, subtle texture, and realistic analytics/chart styling.
Keep it implementation-friendly and avoid purely artistic presentation boards.
```

## Component Guidance Prompt

Dùng prompt này nếu agent sinh component library riêng:

```text
Create a reusable design system component sheet for BookStore covering:
- top navigation
- sidebar navigation
- section headers
- KPI cards
- chart cards
- data tables
- status chips
- product cards
- order cards
- timeline/progress tracker
- forms and input fields
- filter bars
- drawers, modals, and empty states

The system must support three moods within one brand family:
- Customer: warm editorial commerce
- Staff/Admin: efficient operations workspace
- Manager/BI: premium analytics and executive oversight

Use the same spacing scale, card radii, status semantics, and typography family throughout.
```

## Practical Usage Notes

- Sinh `S11`, `S12`, `S13` trước nếu team đang ưu tiên BI và funnel.
- Sinh `S08`, `S10` ngay sau đó để operations UI không bị lệch khỏi reporting UI.
- Sinh `S02` tới `S07` sau khi đã chốt visual language chung.
- Nếu agent yếu về storytelling, hãy chạy `Master Prompt` trước rồi chạy từng screen prompt riêng.
- Nếu agent mạnh về layout nhưng yếu về chart semantics, giữ nguyên title chart và module names như
  trong bundle này.

## Definition Of Done

Bundle prompt được xem là dùng tốt khi:

- Agent sinh ra màn hình khác biệt rõ giữa `User`, `Admin`, `Manager`.
- BI screen có storytelling, funnel, và insight chứ không chỉ là vài KPI card.
- Customer flow nhìn ra chất bookstore, không giống generic marketplace.
- Admin flow nhìn ra operations control, không giống plain CRUD forms.
- Toàn bộ pack có thể dùng làm đầu vào trực tiếp cho Figma iteration tiếp theo.
