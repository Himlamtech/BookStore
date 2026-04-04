# Admin Use Cases

## Actor definition

`Admin` là actor quản trị tổng quát. Current repo đang tách actor này thành hai profile:

- `Staff`: thiên về vận hành
- `Manager`: thiên về dashboard và KPI

Target state nên xem đây là một actor chung với permission set khác nhau, không phải hai hệ
identity rời rạc.

## Current state

- Frontend React hiện đã có admin lane và các màn `staff`/`manager`.
- `book-service` và `catalog-service` đã có CRUD.
- `order-service`, `pay-service`, `ship-service` đã có workflow status cơ bản.
- `manager-service` hiện đã có `reports/overview/`, nhưng reporting vẫn còn mỏng.

## Use case map

| Code | Use case | Current support | Owner services | Gap cần lấp |
|---|---|---|---|---|
| BP09 | Manage Books | Partial | `book-service` | Đã có role gate cơ bản, nhưng chưa có audit và admin workspace đầy đủ |
| BP10 | Manage Categories | Partial | `catalog-service` | Đã có role gate cơ bản, nhưng catalog workflow còn mỏng |
| BP11 | Manage Inventory | Partial | `book-service`, `order-service` | Chưa có inventory policy/audit riêng |
| BP12 | Process Customer Orders | Partial | `order-service`, `ship-service`, `pay-service` | Đã có admin auth cơ bản, nhưng workflow vẫn rời rạc |
| BP13 | View Revenue Reports | Partial | `manager-service`, `pay-service`, `order-service` | Reporting đã có owner sơ bộ nhưng read model còn mỏng |

## Detailed current-vs-target notes

### BP09 - Manage Books

`Current state`

- `book-service` hỗ trợ create/update/delete.
- Backend đã chặn write bằng permission `manage_books`.

`Target state`

- Chỉ admin có permission `manage_books` mới được thao tác.
- Nếu cần, tách read model public khỏi admin write model.

`Gap`

- Chưa có audit.
- Chưa có admin catalog workspace đủ sâu.

### BP10 - Manage Categories

`Current state`

- `catalog-service` hỗ trợ CRUD category.
- Backend đã chặn write bằng permission `manage_categories`.

`Target state`

- Chỉ admin có quyền catalog mới được thao tác.

`Gap`

- Chưa có catalog workflow đủ sâu ở frontend admin.

### BP11 - Manage Inventory

`Current state`

- Tồn kho đang là field `stock` trong `Book`.
- `order-service` tự động trừ stock khi checkout và hoàn stock khi cancel.

`Target state`

- Admin có thể điều chỉnh stock có kiểm soát quyền.
- Hệ thống có rule rõ giữa stock adjustment thủ công và stock movement từ order workflow.

`Gap`

- Chưa có audit log.
- Chưa có permission tách biệt giữa `manage_books` và `manage_inventory`.

### BP12 - Process Customer Orders

`Current state`

- Admin có thể update trạng thái order qua `order-service`.
- Shipment và payment có endpoint workflow riêng.
- Frontend admin mới đã ghép một phần order và shipment, nhưng payment workflow vẫn chưa thống nhất.

`Target state`

- Admin dùng một workflow nhất quán: xác nhận đơn, chuyển shipment, hoàn tất payment, cập nhật
  order state.

`Gap`

- Chưa có một coordinator admin workflow rõ ràng.

### BP13 - View Revenue Reports

`Current state`

- Dashboard cũ từng tự cộng revenue từ payment status `CONFIRMED` và `COMPLETED`.
- `manager-service` đã có endpoint KPI `reports/overview/`.

`Target state`

- Reporting thuộc ownership của `manager-service` hoặc reporting module riêng.
- Admin có permission `view_reports` mới xem được KPI.

`Gap`

- Sai service ownership.
- Chưa có read model báo cáo chuẩn.

## Definition of done cho nhóm Admin

- Không có route admin nào truy cập được nếu thiếu admin actor context hợp lệ.
- Permission được tách tối thiểu theo catalog, order, report.
- Reporting không còn là logic rải trong frontend hoặc edge layer.
- Inventory và order workflow có ownership rõ ràng.
