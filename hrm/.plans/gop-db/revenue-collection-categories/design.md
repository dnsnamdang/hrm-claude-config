# Danh mục thu nộp ngân sách (port ERP → HRM)

**Người phụ trách:** @khoipv — 2026-12-02
**Nhánh:** `develop` (checkout từ `gop_db`) ở cả 2 repo
**Spec chi tiết:** [docs/superpowers/specs/gop-db/2026-12-02-revenue-collection-categories-design.md](../../../docs/superpowers/specs/gop-db/2026-12-02-revenue-collection-categories-design.md)
**Plan:** [plan.md](plan.md)

## Mục tiêu

Chuyển màn ERP `RevenueCollectionCategory` (menu Danh mục › Mua hàng › "Danh mục thu nộp ngân sách") sang HRM,
khuôn màn anh em **Danh sách đơn vị thu ngân sách** (`/purchase/revenue-collection-agencies`, port 02/12/2026).

## Quyết định (user chốt 02/12/2026)

| # | Quyết định |
|---|---|
| Q1 | Xóa cứng khi **đang Hoạt động VÀ không có mục con** (không bảng nào khác trỏ tới bảng này). Khóa được mọi lúc |
| Q2 | Danh sách **phẳng như ERP**: mục cha rồi các mục con ngay dưới, STT `1` / `1.1`; phân trang + sort theo mục cha, con luôn đi kèm cha |
| Q3 | **Có Import Excel** (ERP không có) — chỉ thêm mới; cột Mục cha nhập bằng tên Loại hình nộp của cha |
| Q4 | Phạm vi + quyền giống màn anh em: chỉ công ty đang làm, không phân quyền theo cấp; mã ERP `master_data.thu_nop_ngan_sach.manage` (thêm `hrm`); menu Mua hàng › Danh mục |

## Nghiệp vụ lấy từ ERP

- Bảng `revenue_collection_categories`: `parent_id` (cây 2 cấp), `type_name` (Loại hình nộp, unique toàn bảng),
  `account_number` (Tài khoản, INT NOT NULL), `subsection_code` (Mã tiểu mục, INT nullable), `status` 1/0, `company_id`.
- Chọn Mục cha → tự chép Tài khoản của cha (JS class `chooseParent`). Mục cha chỉ là mục cấp 1.
- Cột ERP: STT · Loại hình nộp · Tài khoản · Mã tiểu mục · Người lập · Ngày lập · Trạng thái · Hành động.
- Lọc ERP: Loại hình nộp (chứa chuỗi) → ô tìm nhanh.
- In: mẫu `report_templates` id 355 (`{{HEADER}}`, `{{CHI_TIET}}`). Xuất Excel.
