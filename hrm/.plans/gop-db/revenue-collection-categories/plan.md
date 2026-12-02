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
