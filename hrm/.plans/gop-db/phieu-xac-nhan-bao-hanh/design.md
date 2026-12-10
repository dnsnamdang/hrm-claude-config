# Phiếu xác nhận bảo hành — port ERP → HRM (gop_db, 10/12/2026)

## Nguồn ERP
- Controller `app/Http/Controllers/Order/FirmWarrantyConfirmController.php` (index 86-100 hành động dòng; store 124…)
- Model `app/Model/Order/FirmWarrantyConfirms/FirmWarrantyConfirm.php` (mã `PXNBH-xxxxx` dòng 400)
- View `resources/views/orders/firm_warranty_confirms/*.blade.php`; menu `layouts/topmenubar.blade.php:1771` (`?type=all`)
- Prod `hrm_erp_gop`: 75 phiếu (id max 75, mới nhất 09/12/2026).

## Quyết định
- Ghi thẳng bảng ERP: `firm_warranty_confirms`, `_products`, `_product_items`, `_product_costs`. Không bảng/cột mới, không migration.
- Quyền dùng lại `purchase.phieu_xac_nhan_bao_hanh.view|create|approve` (thêm platform hrm, catalog-sync local "sửa 3").
- Mã phiếu mới theo chuẩn #12316 `{mã cty}.PXNBH.{YYYY}{id}`; phiếu cũ giữ `PXNBH-xxxxx`.
- Side effect giữ như ERP: Lưu (1) → thư = Đang xác nhận; Gửi (2) → thư = Xác nhận BH + YC = Đã xác nhận; Duyệt → phiếu 3.
- Lệch có chủ đích: Xóa phiếu trả thư 3→2; reject/rejectLine viết đúng (ERP lỗi); ô lý do Không duyệt nhập trong popup; In/Excel không port (route ERP chết); cột trạng thái/hành động từng dòng chỉ ở màn chi tiết; lọc Người duyệt theo `approver_id`; thao tác xong về danh sách (quy ước HRM).
- Không port báo cáo `summary_return_warranty`.
- Trung tâm phê duyệt: `FirmWarrantyConfirmDefinition` (doc_type `firm_warranty_confirm`).
