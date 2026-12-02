# Plan — Danh mục chi phí phải trả (port ERP → HRM)

**Người phụ trách:** @khoipv · Design: [design.md](design.md)

## Phase 1 — Port màn (2026-12-02)

### Khảo sát
- [x] Đọc ERP: `CostsController`, model `Cost`, blade `accounting/costs/index` (kind_of=1), hằng `COST_TYPES`, menu (1 lối sống: Danh mục › Mua hàng)
- [x] Rà HRM: màn kind_of=2 đã port (`Modules/CustomerCare` Cost/CostService/CostRequest, `pages/customer-care/costs`) — service viết theo tham số kind_of
- [x] Rà DB: 56 chi phí phải trả, tên trùng giữa các Loại (unique theo `type`), "Chi phí vận chuyển" (id 72) là chi phí hệ thống đang Khóa
- [x] Chốt 2 câu hỏi với user (xóa như màn DV sửa chữa · giữ đủ cột như ERP)

### BE (`hrm-api/Modules/Purchase`)
- [x] Catalog quyền: thêm `hrm` vào `accounting.danh_muc_chi_phi.manage`
- [x] `PayableCostService extends CostService` (list/lọc/sort, tạo/sửa có Tên TA + Loại, lịch sử, import)
- [x] FormRequest `PayableCostRequest` (tên unique trong cùng Loại như ERP, Loại 1..8, % VAT 0–100)
- [x] Resource + Controller + routes (`checkPermission` trước `recordNotLocked`)
- [x] `ExportColumnRegistry['payable_costs']` + nhãn `en_name` / `type` cho `catalog_histories['costs']`

### FE (`hrm-client`)
- [x] `pages/purchase/payable-costs/index.vue`
- [x] `components/PayableCostModal.vue`
- [x] Menu `components/subsystem-menu/purchase.js`

### Verify
- [x] `php -l` + smoke API
- [x] Compile FE + grep checklist

### Kết quả verify (2026-12-02)
- `php -l` 7 file BE OK; compile FE (vue-template-compiler + babel) 3 file OK.
- Smoke API qua HTTP kernel trong transaction (rollback, DB sạch): danh sách 57 dòng kind_of=1, `/types` 8 loại; 422 đủ 3 ô cùng lúc, trùng tên CÙNG Loại → 422, cùng tên khác Loại → tạo được, `8,5` → 8.5; lọc từ khoá theo tên TA, lọc Loại, sort Loại/% VAT; bản ghi kind_of=2 → 404 (không sửa nhầm màn DV sửa chữa); khoá → khoá lại 400 → sửa/xoá 423 → mở khoá; lịch sử ghi create/update/status; xoá → 404; xuất Excel OK; import 207 (2 ghi / 3 lỗi đúng câu); bỏ quyền → 403.
- Local đã chạy `permission:catalog-sync` (chỉ đổi `accounting.danh_muc_chi_phi.manage` sang có `hrm`). CHƯA cấp mã cho vai trò nào.
- Chưa mở trình duyệt.

### E2E Playwright (2026-12-02)
- [x] `e2e/tests/purchase/payable-costs.spec.ts` — 14 case: 14/14 PASS (13 case chạy cả bộ; case 14 PASS khi chạy lại sau lúc Nuxt dev sập giữa chừng và được bật lại — lỗi môi trường, không phải lỗi màn).
- Local: đã cấp mã cho vai trò test `role_has_permissions (5432, 100216, 1, NULL)` — gỡ: `DELETE FROM role_has_permissions WHERE permission_id=5432 AND role_id=100216`.

### Checkpoint — 2026-12-02
Vừa hoàn thành: BE + FE + menu, smoke API đạt, compile FE đạt, e2e 14/14 PASS
Đang làm dở: —
Bước tiếp theo: user kiểm lại trên trình duyệt rồi commit; deploy cần `permission:catalog-sync` + cấp mã `accounting.danh_muc_chi_phi.manage` cho vai trò
Blocked:
