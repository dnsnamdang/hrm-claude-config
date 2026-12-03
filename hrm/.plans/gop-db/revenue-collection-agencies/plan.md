# Plan — Danh sách đơn vị thu ngân sách (port ERP → HRM)

**Người phụ trách:** @khoipv · Design: [design.md](design.md)

## Phase 1 — Port màn (2026-12-02)

### Khảo sát
- [x] Đọc ERP: `RevenueCollectionAgencyController`, model, blade index/modal/class JS, menu `topmenubar` (Mua hàng)
- [x] Rà DB: 8 bản ghi (công ty 1), tham chiếu `custom_declarations.revenue_unit_id`, mẫu in 354
- [x] Chốt 4 câu hỏi với user (menu Mua hàng · phạm vi công ty · xóa khi chưa dùng · có Import)

### BE (`hrm-api/Modules/Purchase`)
- [x] Catalog quyền: thêm `hrm` vào `master_data.don_vi_thu_ngan_sach.manage`
- [x] Entity `RevenueCollectionAgency` (isLocked, USAGE_REFERENCES, usedIds, canDelete)
- [x] FormRequest (mã unique, mã ≠ mã kho bạc, kho bạc là NCC)
- [x] Service: list/lọc/sort, CRUD, khóa/mở khóa (GuardsCatalogStatus), xóa cứng, lịch sử (LogsCatalogHistory), import, in, options kho bạc
- [x] Resource list/detail (status_text, is_can_delete, Người tạo/cập nhật)
- [x] Controller + routes (`checkPermission` trước `recordNotLocked`)
- [x] Đăng ký `catalog_histories` (CatalogHistoryService::TABLES) + `ExportColumnRegistry`

### FE (`hrm-client`)
- [x] `pages/purchase/revenue-collection-agencies/index.vue` (khuôn Nguồn vốn)
- [x] `RevenueCollectionAgencyModal.vue` (Tạo/Sửa/Xem + Lịch sử, kho bạc `V2BaseSelectRemote`)
- [x] Menu `components/subsystem-menu/purchase.js` nhóm "Danh mục" (`codes`)

### Verify
- [x] `php -l` + smoke API qua tinker (list, CRUD, khóa, xóa, in, export, import)
- [x] Compile FE (vue-template-compiler + babel) — OK
- [x] Grep checklist skill erp-to-hrm-screen

### Kết quả verify (02/12/2026)
- Smoke API qua HTTP kernel (role tạm có mã quyền, cty 1, toàn bộ trong transaction rồi ROLLBACK — DB sạch):
  list/sort/lọc 200 · tạo trống 422 đủ 3 ô cùng lúc · trùng mã 422 · mã = mã kho bạc 422 · tạo 201 · sửa 200 ·
  khoá 200 / khoá lần 2 400 xung đột · sửa + xoá bản ghi khoá 423 · mở khoá 200 · lịch sử ghi create/update/lock/unlock ·
  xoá đơn vị đã có tờ khai (id 1) 400 "đang được sử dụng" · xoá 200 · in 200 · xuất Excel đúng cột chọn ·
  import validate + import 207 (1 thành công, 2 lỗi dòng) · không có quyền 403.
- Grep checklist skill erp-to-hrm-screen: sạch.
- CHƯA làm: `php artisan permission:catalog-sync` (thêm `hrm` vào platforms — ghi DB, chờ user); chưa mở trình duyệt.

### Check — bấm phân hệ Mua hàng vẫn sang ERP (02/12/2026)
- [x] Điều tra: `components/subsystems.js` mục `purchase` còn `hidden: true` + `erpGhost: true` + `erpPath`
  (user chốt 17/09/2026) → màn chọn phân hệ / dropdown chuyển phân hệ mở thẳng ERP, không vào menu HRM.
  Kho (19/10) và Vận chuyển (23/10) đã gỡ 3 cờ này khi port màn đầu tiên. Đề xuất gỡ tương tự — chờ user chốt.
- [x] User chốt sửa: gỡ `hidden` / `erpGhost` / `erpPath` / `note` khỏi mục `purchase` (subsystems.js) → bấm Mua hàng vào
  `/purchase/dashboard` + menu HRM; khối quyền Mua hàng (type 20) hiện ở màn Phân quyền.
- [x] UI Tổng quan Mua hàng lệch các phân hệ khác: `pages/purchase/dashboard/index.vue` còn `SubsystemDashboardPlaceholder`
  + layout `subsystem` (màn giữ chỗ thời chưa bật) → đổi sang `SubsystemHubOverview` + layout `default-sidebar` (khuôn Kho / Vận chuyển).
- [x] Vẫn lệch Kho (user gửi ảnh: không sidebar hub xanh, không thẻ nhóm chức năng): `purchase` chưa có trong
  `HUB_SUBSYSTEMS` (`components/subsystem-menu/hub.js`) → thêm vào + sửa docblock.
- [x] Menu Danh mục không hiện: tài khoản DNS Admin (employee 13, cty 1) chưa có mã `master_data.don_vi_thu_ngan_sach.manage`
  (HRM không bypass Super admin cho mã; quyền chỉ lấy từ vai trò có `company_id` = cty đang làm). Catalog đã sync (`on_hrm=1`).
  User yêu cầu cấp local → INSERT `role_has_permissions` (5846, role 100216 "Quản trị (local)", cty 1, scope NULL);
  `PermissionChecker::for(13,1)` đã có mã. Gỡ: `DELETE FROM role_has_permissions WHERE permission_id=5846 AND role_id=100216`.

### E2E Playwright (02/12/2026)
- [x] Spec `e2e/tests/purchase/revenue-collection-agencies.spec.ts` — 15 case, user 13 (quyền qua vai trò "Quản trị (local)"):
  tổng quan Mua hàng có thẻ Danh mục → menu mở màn · đủ cột/nút, số dòng khớp API · trống 3 ô báo lỗi cùng lúc ·
  mã = mã kho bạc bị chặn · tạo mới (DB đúng treasury/status/company) · Lưu và tiếp tục + mã trùng + cảnh báo chưa lưu ·
  sort theo Mã + bảng rỗng · Xem (ô khoá) · Sửa · Khoá/Mở khoá (API sửa bản khoá 423) · Lịch sử 4 mốc · In · Xuất .xlsx ·
  Xoá + đơn vị đã dùng `is_can_delete=false` · user không quyền API 403 + không thấy nút. **15/15 PASS**, dữ liệu test dọn sạch theo id.
- Ghi chú chạy: API local đơn luồng → timeout 120s; `fill()` không bắn keydown nên phải click ô trước khi điền (unsavedModalMixin);
  ẩn overlay lỗi build webpack (màn `revenue-collection-categories` phiên khác đang làm dở).

### Check — Kho bạc ở bộ lọc khác ô Kho bạc trong popup Tạo mới (02/12/2026)
- [x] Điều tra: 2 nguồn khác nhau. Bộ lọc (`treasuryFilterOptions`) = chỉ 7 kho bạc ĐÃ GẮN với đơn vị thu, nhãn lấy
  SNAPSHOT `treasury_code - treasury_name` lúc lưu (khớp cột Kho bạc của bảng). Popup (`searchTreasuries`) = tìm trong
  9.537 NCC đang hoạt động, nhãn theo mã/tên NCC HIỆN TẠI, tối đa 30 dòng. Snapshot lệch hẳn NCC hiện tại: 36236 "0164" vs
  "43TPHAHA"; 11884 "0309616813 - KBNN QUẬN PHÚ NHUẬN" vs "50TPHPPH - PGD SỐ 6 - KBNN KHU VỰC 2"; 11799 có 2 snapshot.
  ERP: ô lọc Kho bạc dùng `Supplier::getForSelect()` = cùng nguồn với popup → HRM đang lệch ERP. Đề xuất, chờ user chốt.
- [x] User chốt A (theo ERP): ô lọc Kho bạc = `V2BaseSelectRemote` (slot `#field-treasury_id`, ≥ 2 ký tự) gọi chung
  `/treasuries` với popup. BE bỏ `/filter-options` + `treasuryFilterOptions()`, thêm `/treasuries?id=` (`treasuryOptionById`,
  kể cả NCC khoá → 🔒) để hiện lại nhãn khi khôi phục bộ lọc từ localStorage.
- [x] Verify: `php -l` 3 file · compile FE (vue-template-compiler + babel) · tinker: id 36236 → "43TPHAHA - KHO BẠC NHÀ NƯỚC SƠN TRÀ",
  id không phải NCC → [], tìm "kho bạc" 9 dòng. CHƯA mở trình duyệt.

### Fix Redmine #12397 (03/12/2026)
- [x] 1. Thêm ô lọc "Đơn vị thu" ở bộ lọc ngoài danh sách: BE `GET /revenue-collection-agencies/options`
  (`filterOptions()` — mọi đơn vị thu của cty đang làm, nhãn "Mã - Tên", kèm `is_locked`) + lọc `revenue_unit_id` ở
  `listQuery` (In / Xuất dùng chung nên cũng ăn). FE: field `revenue_unit_id` (select, `keepLockedOptions`) đứng đầu bộ lọc,
  nằm trong `initialStateForm` (Làm mới xoá, lưu localStorage), options nạp lại ở `onMutated` (thêm/sửa/khoá/xoá/import).
- [x] 2. Popup Xem: ô Kho bạc + Trạng thái (select2 khoá) nền TRẮNG, ô input khoá nền xám. Nguyên nhân: `custom-theme.scss`
  `.select2-container--default.select2-container--disabled .select2-selection--single { background: white !important }`
  (0,3,0) đè rule chung `body .select2-container--disabled .select2-selection` (0,2,1) ở `default.scss` → mọi ô chọn khoá
  toàn hệ thống đều trắng. User chốt sửa CHUNG: thêm `body .select2-container--default.select2-container--disabled
  .select2-selection` (0,3,1) vào khối ô khoá ở `assets/scss/default.scss`.
- [x] 3. Mã đơn vị thu theo chuẩn mã danh mục: FE `code_chars|max:50`; BE `new CodeChars()` + `max:50` (Tạo + Sửa) và
  cả Import (`validateRows`: "Mã đơn vị thu: Chỉ gồm chữ không dấu, số, dấu - và _", tối đa 50). 8/8 mã local đã đúng chuẩn.
- [x] Verify: `php -l` 4 file · tinker: options 8 dòng, lọc id → 1/8, rule mã (`AB-01_x` OK; có dấu / dấu cách / `@` / 51 ký tự
  bị chặn), import báo lỗi mã sai · compile FE 2 file · biên dịch `default.scss` OK. CHƯA mở trình duyệt.

### Phản hồi Redmine #12397 (03/12/2026 13:47)
- [x] QA: popup Xem nền đã đồng bộ (dev đã deploy ed21070b7) nhưng CHỮ lệch: ô nhập khoá #475569, ô chọn khoá (Kho bạc,
  Trạng thái) #0f172a (đo pixel ảnh QA). Nguyên nhân: `V2BaseSelect`/`V2BaseSelectInModal` ép
  `.v2-select .select2-selection--single .select2-selection__rendered { color:#0f172a !important }` (0,3,0) thắng rule
  chung `body .select2-container--disabled .select2-selection__rendered` (0,2,1). Sửa CHUNG ở `assets/scss/default.scss`:
  thêm selector `body .v2-select .select2-container--disabled .select2-selection__rendered` (0,3,1) — mọi ô chọn khoá
  toàn hệ thống chữ xám như ô nhập khoá.
- [x] Verify: biên dịch `default.scss` bằng node-sass OK, rule có trong CSS ra. CHƯA mở trình duyệt.

### Fix Redmine #12398 (03/12/2026)
- [x] 1. Popup Import: bỏ tooltip ⓘ ở cột "Tên viết tắt" (bỏ `hint` của cột `ShortName`).
- [x] 2. Check: bảng ghi "KBNNQN" nhưng lọc / import bằng KBNNQN báo không tìm thấy. Nguyên nhân: cột Kho bạc hiện
  SNAPSHOT `revenue_collection_agencies.treasury_code/treasury_name` (chép từ ERP lúc lưu), còn ô lọc + import tra
  `customers.code` HIỆN TẠI. id 5: snapshot "KBNNQN" ↔ NCC 33363 mã "14TQUDKH"; local 8/8 bản ghi lệch mã. User chốt: CHỈ TRẢ LỜI QA, không sửa code.
- [x] 3. Cột Người tạo / Ngày tạo màu xám (`.field-line` #475569) lệch các cột khác → bỏ 2 slot, render mặc định.
- [x] 4. Ô lọc Kho bạc thêm tooltip ⓘ (`hint` của filter field) giải thích nhập mã / tên nhà cung cấp.
- [x] 5. Xuất Excel: cột Mã đơn vị thu, Người cập nhật, Người tạo quá rộng → class con `RevenueCollectionAgencyExport`
  (kế thừa `DynamicExport`, KHÔNG sửa class chung) chặn trần bề rộng 3 cột đó, chữ dài tự xuống dòng.
- [x] 5 (đã làm). `Modules/Purchase/Exports/RevenueCollectionAgencyExport.php`: trần Mã 16 · Người tạo 20 · Người cập nhật 20.
- [x] Verify: `php -l` · dựng file .xlsx thật qua tinker, đọc lại: G (Người tạo) 42 → 20, I (Người cập nhật) 34 → 20, B ≤ 16 ·
  compile FE. CHƯA mở trình duyệt.

### Checkpoint — 2026-12-02
Vừa hoàn thành: Phase 1 BE + FE + smoke API; bật phân hệ Mua hàng (hub); cấp quyền local; wrap up (spec + design đầy đủ); commit + push `develop` 2 repo
Đang làm dở: —
Bước tiếp theo: user mở `/purchase/dashboard` → Danh mục → kiểm UI trên trình duyệt; deploy chạy `permission:catalog-sync` + cấp mã cho vai trò; merge về `gop_db` khi được duyệt
Blocked:

### Bổ sung #12398 — cột Kho bạc hiện mã HIỆN TẠI (03/12/2026)
- [x] User chốt (đổi ý mục 2 ở trên): danh sách hiện mã mới, không hiện mã snapshot cũ. BE `listQuery` leftJoin
  `customers as treasury_now` (theo `treasury_id`), alias `treasury_code_now/treasury_name_now`; hàm
  `treasuryText($row)` = "mã - tên" hiện tại, NCC đã mất thì rơi về snapshot. Dùng cho cột danh sách
  (`RevenueCollectionAgencyListResource` -> cũng ăn Xuất Excel) + bản In; sắp xếp cột Kho bạc theo mã hiện tại
  (`orderBy(DB::raw(COALESCE(...)))`). Popup Xem vốn đã hiện mã hiện tại. Snapshot trong DB giữ nguyên, không sửa dữ liệu.
- [x] Verify: `php -l` 2 file · tinker HTTP kernel: 8/8 dòng hiện mã hiện tại (id 5 KBNNQN -> 14TQUDKH), sort tăng dần đúng
  theo mã mới, bản In có 14TQUDKH, không còn KBNNQN. FE không đổi. CHƯA mở trình duyệt.

### Checkpoint — 2026-12-03 15:40
Vừa hoàn thành: phản hồi #12397 — chữ ô chọn khoá về xám #475569 (rule chung default.scss); #12398 cột Kho bạc hiện mã hiện tại
Đang làm dở: —
Bước tiếp theo: user mở popup Xem đơn vị thu ngân sách kiểm màu chữ; commit khi user yêu cầu
Blocked:
