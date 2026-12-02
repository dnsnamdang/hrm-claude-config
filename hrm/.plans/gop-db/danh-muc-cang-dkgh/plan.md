# Plan — Danh mục cảng đến - Cảng đi + Danh mục điều kiện giao hàng (port ERP)

@dangquang.tom · 02/12/2026 · không task Redmine · nhánh `danh-muc-cang-dkgh` (tách `origin/develop`, no-track)
Khảo sát + quyết định: `khao-sat.md` cùng thư mục (mục 3 = quyết định đã chốt).

**Khuôn bám (copy pattern, không phát minh):** màn Đơn vị thu ngân sách cùng phân hệ —
api `Modules/Purchase/{Entities,Services,Http,Transformers}/*RevenueCollectionAgency*` + `Routes/api.php:30-56`;
client `pages/purchase/revenue-collection-agencies/{index.vue,components/RevenueCollectionAgencyModal.vue}`.
Khác khuôn: 2 bảng KHÔNG có `company_id` (dùng chung toàn hệ thống như ERP — không `scoped()` theo công ty);
trạng thái Khóa = **2** (giá trị ERP, ERP còn đọc chung bảng); In danh sách làm ở FE
(`utils/print/list-targets/purchase.js`, ERP không có mẫu in); đổi số dòng / lọc khi không ở trang 1 chỉ 1 request
(`reloadFromFirstPage`, khuôn màn CTKM).

## Global constraints
- Quyền: 1 mã/màn gate cả xem lẫn ghi — `master_data.cang.manage`, `master_data.dieu_kien_giao_hang.manage` (thêm `hrm` vào platforms).
- Bản ghi Khóa: không Sửa / Xóa — middleware `recordNotLocked` trả 423 (checkPermission đặt TRƯỚC).
- Xóa chỉ khi Hoạt động + chưa có `order_shippings` dùng (cảng: `start_port_id`/`end_port_id`; ĐKGH: `condition_id`); lưới 1451.
- Lịch sử: `LogsCatalogHistory` → `catalog_histories` (đăng ký `CatalogHistoryService`); Khóa/Mở khóa chống thao tác trùng `GuardsCatalogStatus`.
- Message validate theo lang file (không khai `messages()` cho rule phổ biến); câu nghiệp vụ riêng mới khai.
- Không sửa repo ERP.

## Task 1 — BE Danh mục cảng (`/v1/purchase/ports`)
- [x] Catalog: `master_data.cang.manage` + `master_data.dieu_kien_giao_hang.manage` platforms `['erp','hrm']`
- [x] Entity `Modules/Purchase/Entities/Port.php` (BaseModel, STATUS_ACTIVE=1 / STATUS_LOCK=2, GROUP_END_PORTS 1 HN/2 HCM/3 Nước ngoài,
      USAGE_REFERENCES order_shippings.start_port_id + end_port_id, isLocked/isUsed/canDelete/usedIds)
- [x] Request `PortRequest`: name required|max:255|unique:ports,name,{id}; is_end_port boolean; group_end_port required_if is_end_port + in:1,2,3; status nullable in:1,2
- [x] Service `PortService`: listQuery (keyword tên, is_end_port, group_end_port, status, updated_by, sort whitelist, mặc định created_at desc) ·
      paginate · find · create/update (bỏ tick ⇒ group 0) · lock/unlock · delete · validateImportData/validateRows/import · history display
- [x] Resource List/Detail (group_end_port_text đúng cả "Nước ngoài", is_can_delete, người tạo/cập nhật "Tên - Mã phòng")
- [x] Controller + routes + ExportColumnRegistry `purchase_ports` + CatalogHistoryService `ports`
- [x] Test feature `Modules/Purchase/Tests/Feature/PortApiTest.php`: CRUD, unique, required_if nhóm, bỏ tick ⇒ 0, lock ⇒ 423 update/delete,
      delete bị chặn khi order_shippings dùng, unlock, lọc + group text "Nước ngoài", import validate, 403 khi thiếu quyền, lịch sử ghi

## Task 2 — BE Danh mục điều kiện giao hàng (`/v1/purchase/shipping-conditions`)
- [x] Entity `ShippingCondition` (USAGE order_shippings.condition_id), Request (code required|max:255|unique, name required|max:255, status)
- [x] Service (code tự viết HOA khi lưu + import, keyword mã/tên, lọc status/updated_by, sort code/name/created_at/updated_at)
- [x] Resource / Controller / routes / ExportColumnRegistry `purchase_shipping_conditions` / CatalogHistoryService `shipping_conditions`
- [x] Test `ShippingConditionApiTest.php` (như Task 1 + viết HOA + unique không phân biệt hoa thường)

## Task 3 — FE màn Cảng `/purchase/ports`
- [x] `pages/purchase/ports/index.vue` (khuôn revenue-collection-agencies + reloadFromFirstPage) + `components/PortModal.vue`
      (Tên · checkbox Là cảng đến · Nhóm cảng đến chỉ hiện khi tick · Trạng thái; Lưu / Lưu và tiếp tục / Đóng; Xem kèm SystemInfoSection)
- [x] In danh sách: `utils/print/list-targets/purchase.js` + đăng ký `index.js`
- [x] Menu Mua hàng › Danh mục (`components/subsystem-menu/purchase.js`, codes)

## Task 4 — FE màn ĐKGH `/purchase/shipping-conditions`
- [x] `pages/purchase/shipping-conditions/index.vue` + `components/ShippingConditionModal.vue` (Mã viết HOA khi gõ, Tên, Trạng thái)
- [x] In danh sách + menu

## Task 5 — Kiểm & review
- [x] catalog-sync local — KHÔNG cần: 2 mã đã có sẵn trong DB local (bảng permissions local không có cột platforms); deploy chạy catalog-sync
- [x] Playwright 2 tài khoản (có quyền / không quyền): danh sách, lọc, sort, phân trang, tạo/sửa/xem, Lưu và tiếp tục, khóa/mở khóa,
      xóa (chưa dùng / đã dùng), lịch sử, xuất Excel, in, import, menu
- [x] Review toàn nhánh (subagent) → sửa Critical/Important

### Checkpoint — 02/12/2026 12:00
Vừa hoàn thành: BE api `152128e63` (15 test xanh), FE client `a5d1e345e`; Playwright đạt toàn bộ luồng 2 màn + TK không quyền (404 chặn).
Lỗi tìm ra khi test & đã sửa: Làm mới gọi 2 request; vòng lặp page-change 1↔2 vô hạn khi response về sai thứ tự (loadSeq + không gán lại trang); nút toolbar thừa mr-2.
Đang làm dở: review toàn nhánh (subagent).
Bước tiếp theo: sửa phát hiện Critical/Important của review, báo user.
Blocked:

### Checkpoint — 02/12/2026 12:30
Vừa hoàn thành: review toàn nhánh (0 Critical, 1 Important đã sửa: Import kiểm trùng theo collation DB) + 4 Minor đã sửa
(exclude_unless nhóm ẩn, rule string, lịch sử dòng rác, xoá lỗi BE khi gõ lại). api `62aadf679` (21 test xanh), client `7ba8025aa`.
Minor để lại: khôi phục bộ lọc (filterStateMixin) không bao giờ chạy vì màn không có trang chi tiết — giống khuôn;
popup Xem: ô chọn disabled nền trắng (style chung V2BaseSelectInModal); màn khuôn Đơn vị thu ngân sách có cùng rủi ro lặp page-change.
Đang làm dở:
Bước tiếp theo: chờ user quyết push nhánh + merge develop. Deploy: catalog-sync (bật hrm cho 2 mã) + cấp quyền ở /admin/roles; không có migration.
Blocked:

### Checkpoint — 02/12/2026 16:50
Vừa hoàn thành:
- [x] 02/12/2026 — Theo user "chạy lại chụp ảnh đầy đủ, check kỹ": chụp lại + xem từng ảnh 2 màn cảng / ĐKGH, sửa 3 lỗi giao diện: popup cảng nhảy bố cục khi tick "Là cảng đến" (nay bố cục cố định 3 hàng); file mẫu Import ra 2 dòng ví dụ giống hệt (FOB trùng) ⇒ 2 dòng khác nhau + cột Mã ghi "Bắt buộc"; bỏ `mr-1` icon nút popup. Client `a4f3c042b`. Lỗi CSS chung ép nền trắng ô select2 bị khoá ⇒ user để sau.
- [x] 02/12/2026 — Làm chuyển đổi erp->hrm: Danh mục địa chỉ lấy hàng - 100% (Mua hàng › Danh mục): danh sách cây 2 tầng NCC ▸ địa chỉ (chỉ 356 NCC có địa chỉ, phân trang theo NCC), popup Tạo/Sửa/Xem theo NCC nhiều dòng (chọn NCC đã có địa chỉ thì nạp sẵn), mỗi địa chỉ có Trạng thái / Người tạo / Khóa / Mở khóa / Xóa / Lịch sử, lưu chỉ sửa dòng đổi (không xoá-ghi-lại như ERP), In / Xuất Excel / Import / Cấu hình cột. Migration thêm `status`, `created_by`, `updated_by` vào `pick_up_addresses`; mã quyền `master_data.dia_chi_lay_hang.update`. Thử Playwright + xem ảnh; sửa 4 lỗi tự tìm ra (chân bảng đếm cả dòng con, ô chọn lỗi không viền đỏ + câu lỗi lặp, bản in gãy chữ "Hoạt / động", màn 1280px cắt cột Hành động). Api `c0f476a96` (29 test xanh), client `7ac85b0eb`.
- [x] 02/12/2026 — Merge `--no-ff` nhánh `danh-muc-cang-dkgh` vào `develop` (không xung đột): api `7c05473c9`, client `dd34e0fdc`; nhánh đã push.
Đang làm dở: —
Bước tiếp theo: deploy dev (`php artisan migrate` + `permission:catalog-sync` + cấp 3 mã `master_data.cang.manage`, `master_data.dieu_kien_giao_hang.manage`, `master_data.dia_chi_lay_hang.update`); chờ user quyết phần ERP (trỏ menu ERP địa chỉ lấy hàng sang HRM + lọc địa chỉ Khóa ở form vận chuyển). Chưa lên gop_db.
Blocked:
