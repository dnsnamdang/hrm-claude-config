# Plan — Danh mục hợp đồng mua đầu kỳ (port ERP → HRM)

**Người phụ trách:** @khoipv · Design: [design.md](design.md)

## Phase 1 — Port màn (2026-12-02)

### Khảo sát
- [x] Đọc ERP: `Contract\BuyDebtBeginningController`, model `BuyDebtContractBeginning`, 2 FormRequest, blade index/form/show, class JS, import, mẫu in 402, menu (Danh mục › Mua hàng `?type=all`)
- [x] Rà DB: 1.431 HĐ, `company_id` luôn NULL; 11 bảng tham chiếu morph; 1.404 HĐ đã được dùng, 516 HĐ ERP vẫn cho sửa/xóa (lỗi nhầm class)
- [x] Chốt 3 câu hỏi với user (chặn sửa/xóa khi đã dùng · phân cấp như ERP · quyền ghi như ERP)

### BE (`hrm-api/Modules/Purchase`)
- [x] Catalog quyền: thêm `hrm` vào `purchase.hop_dong_mua_dau_ky.view`
- [x] Entity `BuyDebtContractBeginning` (USAGE_REFERENCES 11 bảng, usedIds)
- [x] Service: phạm vi `owner_members`, lọc, sort, tạo/sửa/xóa + lịch sử, NCC, import, in mẫu 402
- [x] FormRequest (số HĐ unique 5 bảng như ERP, ngày ký, NCC tồn tại)
- [x] Resource + Controller + routes; `ExportColumnRegistry` + `CatalogHistoryService::TABLES`

### FE (`hrm-client`)
- [x] `pages/purchase/buy-debt-contract-beginnings/` index · add · `_id/index` · `_id/edit` + form dùng chung (khuôn màn anh em `pages/sale/opening-contracts`)
- [x] Menu `components/subsystem-menu/purchase.js`

### ERP (sửa lỗi cả 2 bên)
- [x] `BuyDebtContractBeginning::checkCanEdit()` dò đúng class morph — 4 truy vấn đổi `BuyDebtBeginningRequest::class` → `BuyDebtContractBeginning::class`; riêng `account_details` đổi luôn cột `invoiceable_*` → `contractable_*` (dữ liệu thật: 4.248 bút toán ghi HĐ ở `contractable_*`, `invoiceable_*` = 0)

### Verify
- [x] `php -l` + smoke API
- [x] Compile FE + grep checklist

### Kết quả verify (2026-12-02)
- `php -l` BE + ERP OK; compile FE (vue-template-compiler + babel) 5 file + menu OK; Nuxt dev build lại không thêm cảnh báo, 4 route trả 200; grep `can*=true` sạch.
- Smoke API qua HTTP kernel trong transaction (rollback, DB sạch — 0 dòng `ZZ-%`, 0 dòng cấp mã):
  - Không có mã → chỉ HĐ của mình (1 dòng), meta toàn false. Cấp mã mức 4 → 1.431 dòng, `is_big_boss`; mức 1 → 12 dòng (bộ phận), HĐ ngoài phạm vi → 404.
  - Lọc từ khoá / NCC / người tạo / khoảng ngày ký / phòng ban khớp SQL; sort ngày ký, NCC.
  - 422 đủ 3 ô cùng lúc; trùng số HĐ ở bảng HĐ mua khác (chữ thường) → 422 "Đã tồn tại"; ngày dd/mm/yyyy + KH không phải NCC → 422.
  - Tạo → số HĐ viết HOA, tự điền địa chỉ/SĐT NCC, company/department theo người tạo; sửa; lịch sử create/update.
  - HĐ đã khai công nợ → sửa/xóa 400; HĐ ERP vẫn cho xóa (chỉ có bút toán) → HRM 400.
  - Xuất Excel OK; in danh sách (mẫu 402) có số HĐ; import 207 (1 ghi / 3 lỗi đúng câu, người tạo = mã NV trong file); xóa → 404.
- Chưa mở trình duyệt.

### Checkpoint — 2026-12-02
Vừa hoàn thành: BE + FE + menu + sửa ERP, smoke API đạt, compile FE đạt
Đang làm dở: —
Bước tiếp theo: user mở `/purchase/buy-debt-contract-beginnings` kiểm trình duyệt (không cần quyền để vào; muốn xem rộng hơn HĐ của mình thì cấp mã `purchase.hop_dong_mua_dau_ky.view` kèm mức); có thể viết e2e như 2 màn anh em
Blocked:
