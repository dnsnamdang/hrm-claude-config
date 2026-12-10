# PXH lập phiếu — gõ tìm "Vụ việc"/"Mã phí" báo "Bạn không có quyền thực hiện chức năng này"

## Nguyên nhân
Màn `/finance/product-exports/create` gọi `finance/works` / `finance/cost-debts` để tìm Vụ việc / Mã phí. Hai route này là API
màn quản lý danh mục, gate bằng quyền quản lý danh mục (`finance.danh_muc_vu_viec.*`, `finance.danh_muc_ma_phi.*`) ⇒ kế toán kho
không có quyền danh mục (vd Nguyễn Thị Thu Trang — TPE) gõ là ra 403 + toast đỏ (mỗi lần gõ 1 toast).

## Cách sửa (bám pattern `product-imports/arrange-form-options`, `bill-adjust-depts/form-options` — endpoint form không gate danh mục)
- [x] BE `ProductExportController::formCatalogs()` trả kèm `works` + `cost_debts` (status=1, id/code/name, prod ~23 + 25 dòng) cho MỌI loại phiếu
- [x] FE `create.vue`: `fetchWorks`/`fetchCostDebts` lọc tại chỗ trên `catalogs` (code/name, tối đa 50) — không gọi API gate nữa
- [x] Nút "+" thêm nhanh Vụ việc / Mã phí (4 chỗ: header + tab Bốc xếp) chỉ hiện khi có `finance.danh_muc_vu_viec.manage` / `finance.danh_muc_ma_phi.manage`; thêm xong đẩy vào catalogs
- [x] Kiểm: tinker formCatalogs type 1 & 9 có works/cost_debts; Playwright PXK 30258 — không còn request `finance/works|cost-debts`, `fetchWorks('gh')` ra GGHH/GHANG, 21 vụ việc / 22 mã phí
- [x] Commit + push gop_db 09/12: hrm-api 341ddedf6, hrm-client f3dede4c1

### Checkpoint — 09/12/2026
Vừa hoàn thành: code + kiểm local + push gop_db
Bước tiếp theo: chờ deploy, nhờ chị Thu Trang (TPE) thử lại trên phiếu Xuất ghép
