# Plan — Danh mục quy cách vận chuyển (port ERP → HRM)

**Người phụ trách:** @khoipv · Design: [design.md](design.md)

## Phase 1 — Port màn (2026-12-02)

### Khảo sát
- [x] Đọc ERP: controller, model, blade index/modal/class JS, menu (1 chỗ: Danh mục › Mua hàng), mẫu in 356
- [x] Rà DB: 9 bản ghi (cty 1), tham chiếu `shipping_detail_quotes` + `summary_shipping_specification_prices` (cả 9 đều đã dùng)
- [x] Chốt 2 câu hỏi với user (xóa khi chưa dùng · như màn anh em)

### BE (`hrm-api/Modules/Purchase`) — copy pattern từ RevenueCollectionAgency*
- [x] Catalog quyền: thêm `hrm` vào `master_data.quy_cach_van_chuyen.manage`
- [x] Entity `DeliverySpecification` (isLocked, USAGE_REFERENCES, usedIds, canDelete)
- [x] FormRequest (tên unique toàn bảng như ERP, ĐVT bắt buộc + đang hoạt động / giữ ĐVT cũ đã khoá)
- [x] Service: list/lọc/sort, CRUD, khóa/mở khóa, xóa cứng, lịch sử, import, in, options ĐVT
- [x] Resource list/detail
- [x] Controller + routes (`checkPermission` trước `recordNotLocked`)
- [x] Đăng ký `catalog_histories` + `ExportColumnRegistry`

### FE (`hrm-client`)
- [x] `pages/purchase/delivery-specifications/index.vue`
- [x] `components/DeliverySpecificationModal.vue`
- [x] Menu `components/subsystem-menu/purchase.js`

### Verify
- [x] `php -l` + smoke API
- [x] Compile FE
- [x] Grep checklist skill erp-to-hrm-screen

### Kết quả verify (02/12/2026)
- Smoke API qua HTTP kernel (user 13, role tạm "Quản trị (local)" + bật `on_hrm` tạm cho mã 5848, cty 1, trong transaction rồi ROLLBACK — DB sạch):
  list 200 (9 dòng, cả 9 `is_can_delete=false` vì đã dùng ở báo giá) · options ĐVT 141 đơn vị đang hoạt động, `include_ids=137` trả kèm ĐVT khoá `is_locked` ·
  tạo trống 422 đủ 2 ô cùng lúc · trùng tên 422 · ĐVT khoá / không tồn tại 422 · tạo 201 (unit_name snapshot, company 1) ·
  giữ ĐVT cũ đã khoá vẫn lưu 200 · đổi ĐVT 200 · tìm nhanh theo tên / ĐVT · sort tên · xoá quy cách đã dùng 400 "đang được sử dụng" ·
  khoá 200 / khoá lại 400 xung đột · sửa + xoá bản khoá 423 · lọc Khóa · mở khoá · lịch sử ghi create/update/lock/unlock (ĐVT lưu chữ) ·
  xoá 200 · xem bản đã xoá 404 · in 200 (mẫu 356) · xuất Excel · import validate + import 207 (2 thành công, 2 dòng lỗi) · không quyền 403.
- Compile FE (vue-template-compiler + babel): OK. Grep checklist erp-to-hrm-screen: sạch; khoá màn (`purchase_delivery_specifications`, id popup) không trùng màn khác.
- CHƯA làm: `php artisan permission:catalog-sync` (mã `master_data.quy_cach_van_chuyen.manage` local còn `on_hrm=0`) + cấp mã cho vai trò; chưa mở trình duyệt.

### Checkpoint — 2026-12-02
Vừa hoàn thành: Phase 1 BE + FE + smoke API + compile FE
Đang làm dở: —
Bước tiếp theo: user chốt chạy `permission:catalog-sync` + cấp mã local → mở `/purchase/delivery-specifications` kiểm UI trên trình duyệt
Blocked:

### E2E Playwright (02/12/2026)
- [x] Chạy `permission:catalog-sync` (dry-run chỉ đổi đúng mã này) + cấp mã 5848 cho vai trò "Quản trị (local)" (role 100216, cty 1) của user 13.
  Gỡ: `DELETE FROM role_has_permissions WHERE permission_id=5848 AND role_id=100216`.
- [x] Spec `e2e/tests/purchase/delivery-specifications.spec.ts` — 15 case: menu Mua hàng › Danh mục mở màn · đủ cột/nút, số dòng khớp API ·
  trống 2 ô báo lỗi cùng lúc · tạo mới (DB đúng ĐVT/trạng thái/công ty) · Lưu và tiếp tục + tên trùng + cảnh báo chưa lưu ·
  tìm theo ĐVT / sort tên / bảng rỗng · Xem (ô khoá + Lịch sử) · Sửa đổi ĐVT (snapshot unit_name) · ĐVT khoá đang gắn hiện 🔒 vẫn lưu được ·
  Khoá/Mở khoá (API sửa bản khoá 423) · Lịch sử 4 mốc · In · Xuất .xlsx · quy cách đã dùng không có nút Xóa (API 400) + xoá bản test ·
  user không quyền API 403 + không thấy nút. **15/15 PASS** (lần 1 fail case 06 do spec bấm giữa ô th thay vì chữ tiêu đề — sửa spec). Dữ liệu test dọn sạch theo id.

## Fix #12400 — Đồng bộ màu chữ, viết rõ ĐVT, tách lọc ĐVT thành dropdown 🔒 (03/12/2026)
Nguồn: http://quanly.dnsmedia.vn/issues/12400
- [x] FE: cột Người cập nhật / Ngày cập nhật thiếu slot `field-line` → chữ đen, khác các cột khác (#475569) → thêm slot
- [x] FE + BE: đổi nhãn "ĐVT" → "Đơn vị tính" (cột bảng, popup Tạo/Sửa, Import, Xuất trường, ExportColumnRegistry)
- [x] BE: `keyword` chỉ tìm theo tên quy cách; thêm lọc `unit_id`; `/units?for=filter` trả ĐVT hoạt động + ĐVT khoá đang được quy cách của công ty dùng (`LockedCatalogOptions::activeOrUsed`)
- [x] FE: ô lọc "Đơn vị tính" (select, `keepLockedOptions` → công tắc 🔒), placeholder tìm nhanh "Tìm theo tên quy cách"
- [x] Verify: php -l + smoke API, compile FE

### Kết quả verify (03/12/2026)
- `php -l` 3 file BE OK. Compile FE (vue-template-compiler + babel) 2 file OK. Line ending giữ LF.
- Smoke API (HTTP kernel, user 13): `/units?for=filter` 141 ĐVT · danh sách 9 dòng · `unit_id=150` (Shipment) ra 4 · tìm nhanh bằng tên ĐVT "Shipment" giờ ra 0 (chỉ tìm tên quy cách) · tìm theo tên ra đủ.
- Khoá tạm ĐVT 147 (đang dùng) + ĐVT 39 (không ai dùng) trong transaction rồi ROLLBACK: ô lọc trả 147 kèm `is_locked=true`, KHÔNG trả 39; popup Tạo mới không có 147; lọc `unit_id=147` ra 1 dòng. DB sạch.
- Đổi chữ "ĐVT" -> "Đơn vị tính": cột bảng, ô lọc, popup Tạo/Sửa, cột Import, popup chọn trường xuất, tiêu đề cột Excel (`ExportColumnRegistry` chỉ dòng của màn này), bản in danh sách, câu lỗi validate/import.
- CHƯA kiểm trên trình duyệt (user tự mở).

### Checkpoint — 2026-12-03
Vừa hoàn thành: Fix #12400 (BE + FE)
Đang làm dở: —
Bước tiếp theo: user mở `/purchase/delivery-specifications` kiểm màu chữ 2 cột cập nhật (bật trong Cấu hình cột), ô lọc Đơn vị tính + công tắc 🔒
Blocked:
