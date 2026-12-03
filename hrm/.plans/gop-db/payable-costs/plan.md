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

### Check — 2026-12-03: ô "Loại chi phí" có danh mục riêng không? (@khoipv)
- [x] Tra nguồn dữ liệu ô chọn Loại chi phí — KHÔNG sửa code
- Kết luận: KHÔNG có bảng danh mục. 8 loại hard-code ở hằng `PayableCostService::TYPES` (hrm-api), chép nguyên hằng ERP `COST_TYPES` (`erp/public/js/constant.js:290`). FE gọi `GET .../types` → BE trả từ hằng. Cột `costs.type` lưu số 1–8.

### Check — 2026-12-03: cột "ĐM giảm giá", "% Tính giá vốn" lấy từ đâu? (@khoipv)
- [x] Tra nguồn 2 cột — KHÔNG sửa code
- ĐM giảm giá: subselect `company_costs.discount` theo `cost_id` + công ty của người đăng nhập (`PayableCostService::listQuery`), như ERP `Cost::getDiscountAttribute()`.
- % Tính giá vốn: cột `costs.rate_value_capital`; form kind_of=1 luôn ghi null (`payloadOf`).
- ERP: 2 ô này chỉ hiện trên form khi `kind_of == 2` → với chi phí phải trả không ai nhập được. Local: 57 dòng kind_of=1, 0 dòng có % giá vốn, 0 dòng company_costs → 2 cột luôn trống. Giữ cột vì user chốt 02/12 "cột đủ như ERP".

### Check — 2026-12-03: sao ô "Kiểu" không chọn được "Chi phí dịch vụ khác"? (@khoipv)
- [x] Tra — KHÔNG sửa code
- Đúng thiết kế, giống ERP: `costs/index.blade.php:84` ô Kiểu `disabled`, kind_of lấy từ URL (`?kind_of=1` / `?kind_of=2`) — mỗi kiểu là 1 màn riêng.
- HRM: kind_of=1 = màn này (Mua hàng › /purchase/payable-costs); kind_of=2 = màn "Dịch vụ sửa chữa và chi phí khác" ở menu CSKH (`components/subsystem-menu/customer-care.js:54`).

### Check — 2026-12-03: màn "Chi phí dịch vụ khác" (kind_of=2) bên ERP nằm menu nào? (@khoipv)
- [x] Tra `erp/resources/views/layouts/topmenubar.blade.php` — KHÔNG sửa code
- kind_of=2: Danh mục › Dịch vụ › "Danh mục dịch vụ sửa chữa và chi phí khác" (dòng 66).
- kind_of=1: Danh mục › Mua hàng › "Danh mục chi phí phải trả" (dòng 170); dòng 234 "Danh mục chi phí bán hàng" (Danh mục › Kế toán) cũng trỏ kind_of=1 nhưng nằm trong khối comment `{{-- --}}` → không hiện.

## Fix #12403 — Thiếu bộ lọc Kiểu, đồng bộ màu chữ (03/12/2026)
Nguồn: http://quanly.dnsmedia.vn/issues/12403
- [x] FE: thêm ô lọc "Kiểu" (select, 1 lựa chọn "Chi phí phải trả" — màn chỉ chứa kind_of=1); gửi `kind_of`
- [x] BE: `listQuery` nhận `kind_of` — khác 1 thì trả rỗng (phòng thủ, không lộ kiểu khác)
- [x] FE: cột Người cập nhật / Ngày cập nhật thiếu slot `field-line` → chữ đen → thêm slot
- [x] Verify: php -l + smoke API, compile FE

### Kết quả verify (03/12/2026)
- `php -l` OK; compile FE (vue-template-compiler + babel) OK, giữ LF.
- Smoke API (user 13): không lọc 57 · `kind_of=1` 57 · `kind_of=2` 0 · `kind_of=1&status=0` 2. Xuất Excel dùng chung `buildParams` nên cũng theo ô Kiểu.
- ERP: ô lọc Kiểu liệt kê cả 2 kiểu (KINDS_OF) nhưng request luôn bị ép `kind_of` theo URL -> chọn gì cũng ra như nhau. HRM chỉ để 1 lựa chọn "Chi phí phải trả".
- CHƯA kiểm trên trình duyệt (user tự mở).

### Checkpoint — 2026-12-03
Vừa hoàn thành: Fix #12403 (BE + FE)
Đang làm dở: —
Bước tiếp theo: user mở `/purchase/payable-costs` kiểm ô lọc Kiểu + màu chữ 2 cột cập nhật (bật trong Cấu hình cột)
Blocked:

## Fix #12406 — Tạo mới: ô % VAT, import chuyển trang đơ, thứ tự cột, màu ô popup Xem (03/12/2026)
Nguồn: http://quanly.dnsmedia.vn/issues/12406
- [x] FE popup: ô % VAT đổi `V2BaseInput` -> `V2BaseCurrencyInput` (chặn gõ chữ, gõ "." thứ 2 bị trả về, kẹp trần 100)
- [x] FE danh sách: cột Trạng thái dời về ngay trước Hành động (cấu hình cột mặc định; user đã lưu cấu hình riêng giữ nguyên)
- [x] Màu ô popup Xem (select khoá trắng, input khoá xám): ĐÃ có rule chung `default.scss` từ #12397 (commit ed21070b7, lên origin/develop 11:00 03/12) — QA chụp 11:13 khi dev chưa deploy. Không sửa thêm.
- [x] FE dùng chung `components/V2BaseImportTable.vue` (user chốt 03/12 "dựng select2 khi bấm"): ô chọn trong bảng xem trước import hiện ô tĩnh giống select2, bấm mới dựng `V2BaseSelectInModal` + mở luôn; đóng thì gỡ. Nguyên nhân đơ: 50 dòng × 2 cột chọn = 100 select2 bị huỷ/dựng lại mỗi lần đổi trang (mỗi cái còn tự `renderKey++` trong modal -> dựng 2 lần).
- [x] Verify: compile FE

### Kết quả verify (03/12/2026)
- Compile FE (vue-template-compiler + babel): `index.vue`, `PayableCostModal.vue`, `V2BaseImportTable.vue` OK, giữ LF.
- Khung tĩnh của ô chọn dùng lại khuôn `V2BaseLazySelect` (#12330: markup + class select2 thật) — không dùng thẳng được vì nó bọc `V2BaseSelect`, còn bảng import nằm trong popup phải dùng `V2BaseSelectInModal`.
- Ảnh hưởng: MỌI màn import có cột kiểu `select` (bảng xem trước dùng chung). Mỗi lúc chỉ còn tối đa 1 select2 thật.
- CHƯA kiểm trên trình duyệt (user tự mở): bấm ô chọn mở ngay danh sách, chọn xong ô hiện đúng nhãn, dòng khoá không bấm được, đổi trang 50 dòng không còn đơ.

### Checkpoint — 2026-12-03
Vừa hoàn thành: Fix #12406 (4 ý)
Đang làm dở: —
Bước tiếp theo: user mở `/purchase/payable-costs` — gõ chữ / 2 dấu chấm ở ô % VAT, import file > 50 dòng rồi chuyển trang qua lại, kiểm thứ tự cột (xoá cấu hình cột đã lưu nếu có), popup Xem sau khi dev deploy commit ed21070b7
Blocked:
