# Danh sách đơn vị thu ngân sách (port ERP → HRM)

**Người phụ trách:** @khoipv — 2026-12-02
**Nhánh:** đang đứng `develop` (checkout từ `gop_db`) ở cả 2 repo
**Spec chi tiết:** [docs/superpowers/specs/gop-db/2026-12-02-revenue-collection-agencies-design.md](../../../docs/superpowers/specs/gop-db/2026-12-02-revenue-collection-agencies-design.md)
**Plan:** [plan.md](plan.md)

## Mục tiêu

Chuyển màn ERP `RevenueCollectionAgency` (menu Danh mục › Mua hàng › "Danh sách đơn vị thu ngân sách")
sang HRM theo chuẩn màn danh mục (khuôn Nguồn vốn / Quận-Huyện): danh sách + popup Tạo/Sửa/Xem,
Khóa/Mở khóa, Xóa cứng, Lịch sử, In, Xuất Excel, Import Excel, Cấu hình cột.

## Quyết định (user chốt 02/12/2026)

| # | Quyết định |
|---|---|
| Q1 | Menu: phân hệ **Mua hàng**, thêm nhóm **"Danh mục"**. Route FE `/purchase/revenue-collection-agencies`, API `v1/purchase/revenue-collection-agencies` |
| Q2 | Phạm vi: **giữ như ERP** — chỉ bản ghi của công ty đang làm (`CurrentCompany::id()`), tạo mới gán `company_id` công ty đang làm. Không phân quyền theo cấp, không ô lọc Công ty |
| Q3 | Xóa cứng khi **đang Hoạt động VÀ chưa được dùng** — tham chiếu duy nhất: `custom_declarations.revenue_unit_id` (Tờ khai hải quan, 658 dòng dùng 5/8 đơn vị). Khóa được cả khi đã dùng |
| Q4 | **Có thêm Import Excel** (ERP không có) — chỉ thêm mới, trùng mã báo lỗi dòng |
| Q5 | Quyền: dùng lại mã ERP `master_data.don_vi_thu_ngan_sach.manage` (1 mã, gate cả xem lẫn thao tác như ERP), thêm `hrm` vào `platforms` |

## Nghiệp vụ lấy từ ERP

- Bảng `revenue_collection_agencies` (ERP, DB gộp): mã / tên / tên viết tắt đơn vị thu, kho bạc
  (`treasury_id` → `customers.id` là NCC, snapshot `treasury_code` + `treasury_name`), trạng thái 1/0.
- Mã đơn vị thu **unique toàn bảng**; Mã đơn vị thu ≠ Mã kho bạc ("Đơn vị thu đang trùng với Kho bạc!").
- Cột danh sách ERP: STT · Mã ĐV thu · Tên ĐV thu · Kho bạc (`mã - tên`) · Người lập · Ngày lập · Trạng thái · Hành động.
- Lọc ERP: Đơn vị thu (lọc `revenue_unit_id` luôn NULL → ô chết, thay bằng ô tìm nhanh mã/tên) · Kho bạc.
- In: mẫu ERP `report_templates` id 354 (`{{HEADER}}`, `{{CHI_TIET}}`). Xuất Excel.

## Bật phân hệ Mua hàng (02/12/2026)

Màn đầu tiên port về Mua hàng → bật phân hệ như Kho / Vận chuyển: gỡ `hidden`/`erpGhost`/`erpPath` (`subsystems.js`),
thêm `'purchase'` vào `HUB_SUBSYSTEMS`, Tổng quan dùng `SubsystemHubOverview`. Bấm Mua hàng không còn sang ERP.

## Ngoài scope

- Màn "Danh mục thu nộp ngân sách" (`RevenueCollectionCategory`) — màn khác.
- Port màn Tờ khai hải quan (nơi tiêu thụ danh mục).
