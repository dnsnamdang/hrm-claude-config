# Khai báo Chương trình khuyến mại (CTKM) — tóm tắt

- Phụ trách: @dangquang.tom · Nhánh: tách từ `gop_db` (api + client)
- Spec đầy đủ: `docs/superpowers/specs/gop-db/2026-12-01-khai-bao-ctkm-design.md`
- Khảo sát: `khao-sat.md` cùng thư mục

## Mục tiêu

Port màn ERP `newComboCategory` (khai báo CTKM tặng hàng) sang HRM, phân hệ Tài chính → Quản lý giá - CTKM → Giá bán.
Ghi thẳng các bảng `combo_*` của ERP ⇒ phần áp dụng KM ở báo giá/HĐ HRM (đã có) dùng được ngay, ERP vẫn đọc được.

## Quyết định đã chốt (30/11–01/12/2026)

1. Menu: Tài chính → "Quản lý giá - CTKM" → "Giá bán" + mục xám ở phân hệ Tra cứu trỏ cùng link.
2. Xem: như ERP, ai cũng xem hết. Tạo/sửa: `sale.khuyen_mai.manage` (+ platform `hrm`), chỉ người tạo được sửa.
3. Duyệt **1 cấp** (QA chốt 01/12), mã mới `sale.khuyen_mai.approve`; **duyệt theo công ty** — CTKM ghi `company_id` =
   công ty đang thao tác của người tạo, người duyệt phải đang ở công ty đó và có quyền.
4. Gia hạn phải duyệt; Tạm dừng/Tiếp tục làm ngay. Từ chối (bắt buộc lý do) → người tạo sửa và gửi lại.
5. ERP giữ nguyên logic (chỉ đổi menu, xem mục 8); CTKM cũ đã tự duyệt bên ERP giữ nguyên trạng thái.
6. Thêm Xuất Excel, Cấu hình cột, Lịch sử thay đổi. Không có Xoá (như ERP).
7. Trạng thái chờ duyệt lưu ở bảng HRM `hrm_combo_category_requests`; `combo_categories.approved = 1` chỉ khi duyệt.
8. Ẩn màn CTKM bên ERP: chỉ đổi 2 link menu ERP sang màn HRM "(HRM)", không đổi logic ERP.
9. Người tạo / người gửi KHÔNG được tự duyệt. Công ty duyệt = công ty người tạo (không theo phạm vi áp dụng).
