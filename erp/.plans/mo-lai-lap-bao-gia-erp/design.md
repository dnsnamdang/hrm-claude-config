# Mở lại lập báo giá trên ERP (gop_db)

**11/12/2026 — user chốt:** mở lại LẬP MỚI báo giá trên ERP (đã bị chặn ở `b31e15df50` 07/12, "chuyển sang HRM").

## Phạm vi
Mở mọi loại báo giá: thường, sửa chữa (cost-fix), thanh lý, dịch vụ, dự án/mẫu dự án, báo giá hãng (+ API CRM), màn "Tất cả báo giá", báo giá dịch vụ SC-BH.

**Vẫn chặn:** lập HĐ mới (`contract-create`), tạo HĐ bảo hành (`wr-contract-create`, `wr-contracts`). Các nút "Lập/Tạo hợp đồng" trong danh sách báo giá + lựa chọn HĐ trong popup "Lập đơn hàng, hợp đồng" GIỮ ẩn.

## Cơ chế (ngược b31e15df50, phần báo giá)
1. Gỡ `productMovedToHrm:quotation-create` (11 route web + 1 API) và `productMovedToHrm:wr-quotation-create` (2 route).
2. Trả lại nút Tạo mới (create_link) ở 8 màn danh sách + nút Sao chép báo giá ở datatable/controller/view chi tiết.
3. Xoá target `quotation-create`, `wr-quotation-create` khỏi TARGETS + SALE_DOC_TARGETS.

Chỉ trên nhánh gop_db (lệnh chặn chỉ tồn tại ở đây).
