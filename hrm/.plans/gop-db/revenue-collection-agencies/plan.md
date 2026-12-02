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

### Checkpoint — 2026-12-02
Vừa hoàn thành: Phase 1 BE + FE + smoke API; bật phân hệ Mua hàng (hub); cấp quyền local; wrap up (spec + design đầy đủ); commit + push `develop` 2 repo
Đang làm dở: —
Bước tiếp theo: user mở `/purchase/dashboard` → Danh mục → kiểm UI trên trình duyệt; deploy chạy `permission:catalog-sync` + cấp mã cho vai trò; merge về `gop_db` khi được duyệt
Blocked:
