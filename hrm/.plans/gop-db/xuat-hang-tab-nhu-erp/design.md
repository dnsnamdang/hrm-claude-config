# Luồng xuất hàng: Thông tin chung / Vận chuyển / Bốc xếp chia tab như ERP

## Hiện trạng
7 màn (6 file) ở `hrm-client/pages/finance/` dàn 3 khối ra trang: PXK Lập / Sửa / Chi tiết / Xuất lại, PXH Lập / Sửa / Chi tiết.
Luồng nhập (PNK, PNH) đã chia tab như ERP.

## Quyết định đã chốt
- 09/12/2026, user: "sửa về để tab như erp hết". Thay quyết định cũ ở #12374 / #12395 (tách khối, không chia tab); theo hướng #12415.
- Tiêu đề card = tên loại phiếu, góc phải là người tạo. Tab: Thông tin chung · Vận chuyển (chỉ khi có giao hàng) · Bốc xếp (luôn hiện). PXH Chi tiết thêm tab Hạch toán (giữ điều kiện `can_view_cost_price`).
- Card hàng hoá bên dưới giữ nguyên.
- Lỗi validate: tab có lỗi đổi chữ đỏ, tự mở tab lỗi đầu tiên rồi cuộn tới ô lỗi.
- Xuất lại: ERP dùng chung form nên có Bốc xếp; HRM chưa có ⇒ bổ sung FE + BE, nạp sẵn bốc xếp của phiếu gốc (ERP `getDataForEdit`).
  Không thêm bảng nhóm hàng theo HĐ (`tabs`) ở Xuất lại: ngoài phạm vi.
