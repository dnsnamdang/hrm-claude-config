# Design — Ẩn phiếu luồng HRM khỏi ERP (danh sách + chi tiết)

## Intent / Why
Trên gop_db (ERP + HRM dùng chung DB), các luồng **xuất hàng / xuất bán hàng mượn / nhập hàng** do HRM
lập ghi thẳng vào bảng kho của ERP. Hiện ERP đã **chặn ghi** (Phase 29/39: "Phiếu thuộc hợp đồng HRM —
thao tác trên HRM") nhưng vẫn **hiển thị** các phiếu này trong danh sách và cho xem chi tiết.
User chốt 08/12/2026: các phiếu luồng HRM **không hiện bên ERP nữa** — ẩn khỏi danh sách và chặn cả xem chi tiết.

## Goals
- Ẩn phiếu HRM khỏi **danh sách** (DataTable `searchData`) của 10 màn.
- **Chặn xem chi tiết** (`show`) — kể cả mở bằng link trực tiếp — chuyển về danh sách kèm thông báo + link HRM.

## Non-goals / Anti-goals
- KHÔNG đụng số liệu kho/kế toán: phiếu vẫn tồn tại trong DB, vẫn hạch toán/trừ tồn. Chỉ ẩn khỏi màn.
- KHÔNG sửa báo cáo kho/tồn/sổ (phản ánh tồn thực tế — ngoài phạm vi).
- KHÔNG sửa popup "chọn phiếu nguồn" (đã lọc sẵn `exclude_hrm_contract`).
- KHÔNG đụng develop_02 — chỉ gop_db (tích hợp HRM chỉ có ở gop_db).

## Phạm vi — 10 màn (mỗi màn: searchData + show)
| Luồng | Controller | Phiếu | Marker phiếu HRM |
|---|---|---|---|
| Xuất | ProductExportRequestsController | YCXH | `isHrmContract()` |
| Xuất | WarehouseExportRequestsController | ĐNXK | `isHrmContract()` |
| Xuất | WarehouseExportsController | PXK | `isHrmContract()` |
| Xuất | ProductExportsController | PXH | `isHrmContract()` |
| Mượn | BorrowSellRequestsController | YCXBHM | `contractable_type = HRM_CONTRACT_TYPE` |
| Mượn | BorrowSellsController | PXBHM | `contractable_type = HRM_CONTRACT_TYPE` |
| Nhập | ProductImportRequestsController | YCNH | `emplement_contract_id != null` |
| Nhập | WarehouseImportRequestsController | ĐNNK | truy ngược PIR `emplement_contract_id` |
| Nhập | WarehouseImportsController | Phiếu nhập kho | `getIsHrmContractImportAttribute` / type `20` |
| Nhập | ProductImportsController | PNK | truy ngược PIR `emplement_contract_id` |

### Marker gốc (hằng số có sẵn)
- `ExportModel::HRM_CONTRACT_TYPES = [20,21,22]`, `HRM_CONTRACT_TYPE = 'Modules\Assign\Entities\Contract\Contract'`,
  `ExportModel::isHrmContract()` (type ∈ types HOẶC emplement_contract_type = HRM).
- Import: `ImportModel::NHAP_SAN_XUAT_HOP_DONG = 20`; `WarehouseImport::getIsHrmContractImportAttribute`
  (trace WI → WIR → product_import_request, check `emplement_contract_id`).
- Borrow-sell: cột polymorphic `contractable_type` (HRM = `HRM_CONTRACT_TYPE`).

## Approach (một hướng)
Mỗi model phiếu có **1 query scope** `scopeExcludeHrmContract()` (loại bỏ phiếu HRM) + **1 helper instance**
`isHrmContract()` (export đã có; borrow-sell/import thêm mới, thống nhất tên). Dùng lại ở:
1. `searchData`: `->excludeHrmContract()` trên query danh sách.
2. `show`: đầu method — nếu `isHrmContract()` → `redirect()->route('<list>')->with('error', ...)` (kèm link HRM nếu có).

Loại hướng middleware-per-route (như `productMovedToHrm` luồng phụ lục): không lọc được danh sách, chỉ chặn từng URL.

## Để builder tự quyết
- Tên route redirect của từng màn (lấy theo route `index` hiện có).
- Với luồng nhập/mượn: scope loại bỏ dùng `whereHas`/`whereNotIn`/subquery tùy quan hệ sẵn có của từng model,
  miễn đúng ngữ nghĩa marker ở bảng trên. Phải KIỂM tới gốc query `searchData` từng màn trước khi thêm.

## STATUS
Mới viết design/plan — chưa code.
