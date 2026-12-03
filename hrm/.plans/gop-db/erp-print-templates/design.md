# Danh mục mẫu in ERP (gộp `report_templates` + `print_templates` vào 1 màn HRM) — @khoipv

> Placeholder — điền sau brainstorming. Spec chi tiết: `docs/superpowers/specs/gop-db/2026-12-03-erp-print-templates-design.md`

## Khảo sát (2026-12-03)
- ERP `/admin/report_templates` (Quản lý mẫu in): bảng `report_templates` (476 dòng). CHỈ có Danh sách + Sửa (mã, tên, nội dung). Không thêm/xoá — id là hằng số `ReportTemplate::XXX` trong code.
- ERP `/admin/print-templates` (Quản lý mẫu in (mới)): bảng `print_templates` (237 dòng). Thêm/Sửa/Xoá; có Loại (`TYPES2`), NCC (bắt buộc khi loại 3), bảng biến mẫu in theo loại. Xoá chỉ khi người tạo = mình.
- Quyền chung: `decision.mau_in.manage` (đã có platform hrm).
- Menu HRM đã khai sẵn (xám): `components/subsystem-menu/admin.js` › Danh mục mẫu in › "Quản lý mẫu in", "Quản lý mẫu in (mới)".

## Chỗ đang dùng — KHÔNG được làm vỡ
- HRM đọc `report_templates` theo **id** (~50 chỗ: ErpReportTemplate::find, DB::table->where('id')) và theo **code** (4 chỗ: WrAssignTask/WrQuotation×2/WrWarranty `TEMPLATE_LIST_CODE`; migration 2026_08_26 insert theo code).
- HRM đọc `print_templates` theo **type** (ErpPrintTemplate BIEN_BAN_GIAO_NHAN_HANG=12, SaleContractPrintTemplatesSeeder type 1/12).
- ERP đọc `print_templates` theo **id** (`PrintTemplate::where('id', $template_id)`), `firm_contracts.template_id` lưu id mẫu.
- Màn HRM riêng `/decision/category/print_templates` (bảng `hrm_print_templates`) — KHÔNG đụng.
