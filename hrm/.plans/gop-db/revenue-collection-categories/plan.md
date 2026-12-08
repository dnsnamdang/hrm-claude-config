# Plan — Danh mục thu nộp ngân sách (port ERP → HRM)

**Người phụ trách:** @khoipv · Design: [design.md](design.md)

## Phase 1 — Port màn (2026-12-02)

### Khảo sát
- [x] Đọc ERP: controller, model, blade index/modal/class JS, menu (chỉ 1 chỗ: Danh mục › Mua hàng)
- [x] Rà DB: 1 bản ghi local; không bảng nào tham chiếu; mẫu in 355
- [x] Chốt 4 câu hỏi với user (xóa khi không có con · danh sách phẳng · có Import · phạm vi như màn anh em)

### BE (`hrm-api/Modules/Purchase`) — copy pattern từ RevenueCollectionAgency*
- [x] Catalog quyền: thêm `hrm` vào `master_data.thu_nop_ngan_sach.manage`
- [x] Entity `RevenueCollectionCategory`
- [x] FormRequest
- [x] Service (list cây, CRUD, khóa/mở khóa, xóa, lịch sử, import, in, options mục cha)
- [x] Resource list/detail
- [x] Controller + routes
- [x] Đăng ký `catalog_histories` + `ExportColumnRegistry`

### FE (`hrm-client`)
- [x] `pages/purchase/revenue-collection-categories/index.vue`
- [x] `RevenueCollectionCategoryModal.vue`
- [x] Menu `components/subsystem-menu/purchase.js`

### Verify
- [x] `php -l` + smoke API
- [x] Compile FE
- [x] Grep checklist skill erp-to-hrm-screen

### Kết quả verify (02/12/2026)
- Smoke API qua HTTP kernel (role tạm + bật `on_hrm` tạm cho mã, cty 1, trong transaction rồi ROLLBACK — DB sạch):
  list 200 (STT 1 / 2.1 / 2.2, total đếm mục cha) · tạo trống 422 cả 2 ô cùng lúc · chữ ở Tài khoản / vượt INT 422 ·
  trùng Loại hình nộp 422 · con của con 422 · tự làm cha 422 · mục có con gắn vào cha khác 422 · tạo/sửa 201/200 ·
  tìm nhanh "khac" ra mục con + mục cha của nó · sort + phân trang theo mục cha · xoá mục còn con 400 · khoá 200 / khoá lại 400 xung đột ·
  sửa bản ghi khoá 423 · chọn mục cha đã khoá 422 (giữ mục cha cũ thì được) · options mục cha có `include_id` kèm 🔒 ·
  lọc Khóa · mở khoá · xoá 200 · xem bản đã xoá 404 · lịch sử ghi create/update (Mục cha lưu chữ) · in 200 có dòng 1.1 ·
  xuất Excel · import validate + import 207 (mục cha ở dòng trên trong file được tạo trước, dòng con gắn đúng) · không quyền 403.
- Compile FE (vue-template-compiler + babel): OK. Grep checklist erp-to-hrm-screen: sạch; khoá màn không trùng.
- CHƯA làm: `php artisan permission:catalog-sync` (mã `master_data.thu_nop_ngan_sach.manage` local còn `on_hrm=0`) + cấp mã cho vai trò; chưa mở trình duyệt.
- Excel dùng `DynamicExport` chung (cột STT luôn 1..N) -> STT phân cấp không có trong file, thay bằng cột "Mục cha". Bản in giữ STT 1 / 1.1 như ERP.

### Checkpoint — 2026-12-02
Vừa hoàn thành: Phase 1 BE + FE + smoke API + compile FE
Đang làm dở: —
Bước tiếp theo: user chốt chạy `permission:catalog-sync` + cấp mã local → mở `/purchase/revenue-collection-categories` kiểm UI trên trình duyệt
Blocked:

---

## Fix — Mã tiểu mục tối đa 50 ký tự (04/12/2026)

Ảnh user: nhập Mã tiểu mục dài báo "Tối đa 2,147,483,647" (cột INT). Yêu cầu: tối đa 50 ký tự.
ERP không validate ô này (input text thường) -> chỉ đổi schema + HRM, ERP không cần sửa code.

- [x] Migration `ALTER revenue_collection_categories MODIFY subsection_code VARCHAR(50) NULL` (giữ số 0 đầu)
- [x] FormRequest: chỉ chữ số + `max:50` ("Tối đa 50 ký tự"); import validate cùng luật
- [x] Service lưu chuỗi (bỏ ép int cho subsection_code); doc Entity
- [x] FE modal: `maxlength="50"` ở ô Mã tiểu mục (vẫn chặn chữ lúc gõ)

- [x] Verify: `php -l` 4 file · migrate local (cột đã `varchar(50)`) · validate 50 số OK / 51 số "Tối đa 50 ký tự" / có chữ "Chỉ được nhập số" / "0012" giữ nguyên (cả FormRequest lẫn import). Chưa mở trình duyệt.

---

## Fix #12461 — 5 góp ý QA màn DM thu nộp ngân sách (04/12/2026)

Redmine: http://quanly.dnsmedia.vn/issues/12461

- [x] 1. Nút × xoá nhanh ở ô Loại hình nộp / Tài khoản / Mã tiểu mục (khuôn `har-clear` HandoverAcceptanceRecordForm)
- [x] 2. Tài khoản tối đa 50 ký tự như Mã tiểu mục: migration `account_number` INT -> VARCHAR(50) NOT NULL, FormRequest + import cùng luật (chỉ chữ số, ≤ 50), FE `maxlength`
- [x] 3. Rule khoá mục cha: chỉ khoá khi KHÔNG còn mục con Hoạt động — BE chặn ở `lock()` + popup Sửa chọn Khóa; cờ `is_can_lock` (list + detail); FE ẩn nút Khóa, khoá ô Trạng thái kèm ⓘ (khuôn customer-scope-groups)
- [x] 4. Bỏ text thừa "(mục cấp 1 trong hệ thống hoặc dòng phía trên trong file)" ở lỗi import Mục cha
- [x] 5. Tài khoản tự chép theo mục cha: user chốt GIỮ NHƯ ERP (`chooseParent` ghi đè) — không sửa code
- [x] Verify: php -l, migrate local, smoke validate/lock, compile FE

Kết quả verify (04/12/2026): `php -l` 6 file · migrate local (`account_number` đã `varchar(50)`) · smoke tinker trong transaction rồi ROLLBACK (DB sạch):
50 số OK / 51 số "Tối đa 50 ký tự" / có chữ "Chỉ được nhập số" (form + import) · "0123" giữ số 0 đầu · lỗi Mục cha import đã bỏ text thừa ·
`lock()` mục cha còn con Hoạt động -> chặn đúng câu báo · popup Sửa chọn Khóa -> 422 ở ô Trạng thái · khoá con xong thì khoá cha được.
Compile FE 2 file OK. CHƯA mở trình duyệt (nút ×, ẩn nút Khóa, ô Trạng thái bị khoá kèm ⓘ).
Deploy: chạy migration `2026_12_04_000002_change_account_number_to_varchar_on_revenue_collection_categories`.

### Checkpoint — 2026-12-04
Vừa hoàn thành: Fix #12461 (mục 1-4), mục 5 giữ như ERP; đã trả lời Redmine
Đang làm dở: —
Bước tiếp theo: đã push develop 04/12 (api d8d3084d7, client 2fe02050f); deploy chạy migration 2026_12_04_000002; kiểm trình duyệt
Blocked:

---

## Fix #12461 phản hồi 05/12 — Rule MỞ KHOÁ (08/12/2026)

QA: "Chỉ cho phép mở khóa danh mục khi danh mục cha trực tiếp (nếu có) ở trạng thái Hoạt động." Làm trên nhánh **develop** (2 repo; client stash gop_db bill-payments ở `stash@{0}`).

- [x] Entity: `canUnlock()` + `lockedIdsOf()` (1 query cho cả trang) + `PARENT_LOCKED_MESSAGE` "Danh mục cha đang ở trạng thái Khóa, vui lòng mở khóa danh mục cha trước."
- [x] Service `unlock()`: chặn khi mục cha trực tiếp đang Khóa (gọi thẳng API vẫn bị chặn)
- [x] Resource list + detail: cờ `is_can_unlock`
- [x] FE index.vue: nút Mở khóa chỉ hiện khi `is_can_unlock` (popup Sửa không cần — bản ghi Khóa bị `recordNotLocked` chặn sửa)
- [x] Verify: `php -l` 4 file · smoke tinker trong transaction rồi ROLLBACK: cha + con đều khoá -> con `canUnlock=false`, gọi unlock con bị chặn đúng câu báo, list/detail `is_can_unlock` con=false / cha=true · mở cha xong thì con `is_can_unlock=true` và mở được · compile FE OK. CHƯA mở trình duyệt.

### Checkpoint — 2026-12-08
Vừa hoàn thành: rule mở khoá #12461 (BE + FE, chưa commit, nhánh develop)
Đang làm dở: —
Bước tiếp theo: đã push develop 08/12 (api 9b4abaf0e + ea970b494 [#12400 DeliverySpecification, gộp theo yêu cầu], client b9ef255a2); trả lời Redmine; quay lại gop_db + `git stash pop` ở hrm-client
Blocked:
