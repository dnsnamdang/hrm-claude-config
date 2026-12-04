# Quản lý thiết bị theo khách hàng — màn thật (tóm tắt)

> @khoipv · Bắt đầu 03/12/2026 · Demo gốc: `demos/demo-quan-ly-thiet-bi-theo-khach-hang.html`
> Spec chi tiết: [docs/superpowers/specs/2026-12-03-quan-ly-thiet-bi-theo-khach-hang-design.md](../../docs/superpowers/specs/2026-12-03-quan-ly-thiet-bi-theo-khach-hang-design.md)

## Mục tiêu
Theo dõi thiết bị đã xuất cho KH (HĐ, PXK, hạn BH, lịch sử BH) và cho KTV ghi nhận từng lần bảo hành.

## Phạm vi
1. **Hợp đồng**: dòng hàng thêm Thời hạn BH (số + Ngày/Tháng/Năm), **bắt buộc với hàng mảng Thiết bị** (mã mảng `TB`, config). HĐ đã duyệt có nút **Cập nhật thời hạn BH** (bù HĐ cũ + dòng thêm bằng phụ lục).
2. **Kho → Xuất kho → Thiết bị theo khách hàng** (V2): danh sách Thu gọn / Chi tiết, màn thiết bị của 1 KH, popup thiết bị, ghi nhận / sửa / xóa lần BH.

## Quyết định lớn
- Hạn BH = **ngày xuất kho** (PXK đã duyệt) + thời hạn dòng HĐ; tính khi đọc, không lưu → sửa thời hạn ở HĐ là cập nhật ngay.
- Bảng mới `customer_devices` (sổ thiết bị, ghi khi duyệt PXK + lệnh sync dựng lại), `device_warranties`, `device_warranty_employees`. `contract_products` thêm `warranty_time`, `warranty_time_unit`.
- Không phân quyền theo cấp. Sửa / xóa lần BH: người tạo hoặc quyền quản lý BH.
- Ngoài phạm vi đợt 1: hàng NCC giao thẳng KH, nối Giao việc, thiết bị trả / đổi / thu hồi.

## Giả định đã chốt (user OK 04/12/2026)
G1 cập nhật thời hạn HĐ đã duyệt: người lập HĐ hoặc quyền "Lập hợp đồng" · G2 bắt buộc mọi loại HĐ (**BB thương thảo bỏ** — 0 bản ghi, HĐ không lập từ BB) · G3 nhiều dòng HĐ → lấy thời hạn dài nhất · G4 quyền 539/540/541 · G5 ngưỡng sắp hết 30 ngày · G6 NV BH = mọi NV đang làm.
Lịch sử cập nhật thời hạn ghi vào `history_approved_contracts` (action "Cập nhật thời hạn bảo hành").
