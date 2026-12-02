# Danh mục quy cách vận chuyển — design (tóm tắt)

**Người phụ trách:** @khoipv · Nhánh: `develop` (checkout từ `gop_db`) · Spec chi tiết: `docs/superpowers/specs/gop-db/2026-12-02-delivery-specifications-design.md`

## Mục tiêu
Port màn ERP `DeliverySpecificationController` (menu Danh mục › Mua hàng, 1 chỗ) sang HRM `/purchase/delivery-specifications`.
Danh mục phẳng: Tên quy cách + ĐVT (bảng `units`). Dùng ở báo giá vận chuyển quốc tế (ERP, chưa port).

## Quyết định (user chốt 02/12/2026)
- Như 2 màn anh em (Đơn vị thu ngân sách / Danh mục thu nộp ngân sách): menu Mua hàng › Danh mục, phạm vi **công ty đang làm**,
  không phân quyền theo cấp, có Import Excel; dùng mã ERP `master_data.quy_cach_van_chuyen.manage` (thêm `hrm`), gate cả xem.
- **Xóa** chỉ khi đang Hoạt động VÀ chưa dùng ở `shipping_detail_quotes` / `summary_shipping_specification_prices`
  (ERP xóa mọi lúc — HRM theo chuẩn H2). Khóa được mọi lúc.
- Popup Tạo/Sửa/Xem (danh mục), ô Trạng thái mặc định Hoạt động; ĐVT chỉ liệt kê đơn vị đang hoạt động, đơn vị đã khoá đang gắn hiện kèm 🔒.
- Lọc: ô tìm nhanh (tên quy cách, ĐVT) + Trạng thái (ERP chỉ lọc tên — không thêm ô lọc khác).
- In: mẫu ERP 356. Xuất Excel: `DynamicExport` + popup chọn trường. Lịch sử: `catalog_histories`.
