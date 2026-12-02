# Demo — Quản lý thiết bị theo khách hàng (tóm tắt)

> @khoipv · 02/12/2026 · Demo: `demos/demo-quan-ly-thiet-bi-theo-khach-hang.html`
> Spec đầy đủ: [docs/superpowers/specs/2026-12-02-demo-quan-ly-thiet-bi-theo-khach-hang-design.md](../../docs/superpowers/specs/2026-12-02-demo-quan-ly-thiet-bi-theo-khach-hang-design.md)

## Mục tiêu
Theo dõi KH đang có những thiết bị nào do công ty cung cấp. Với từng thiết bị: xuất ngày nào, theo HĐ nào, hạn BH đến khi nào, đã bảo hành mấy lần, ngày nào, ai làm.

## Scope demo
- **Danh sách V2** — 1 danh sách, nút **Thu gọn | Chi tiết** (không dùng tab): *Thu gọn* (mặc định — mỗi KH 1 dòng: số thiết bị, còn / sắp hết / hết, lượt BH, gộp từ thiết bị khớp lọc) và *Chi tiết* (mỗi seri 1 dòng, **nhóm theo KH kiểu báo cáo**: dòng nhóm có mã KH + số TB + đếm trạng thái BH + lượt BH, đóng / mở được, STT đánh lại mỗi nhóm, phân trang theo KH). Bộ lọc dùng chung lọc trên thiết bị (tìm seri được ở cả 2 chế độ); ô lọc số liệu gộp chỉ ở Thu gọn; cột / trang / Excel riêng theo chế độ. Có bộ lọc đủ cột, cấu hình cột, xuất Excel. Không có nút Tạo mới.
- **Màn thiết bị của 1 KH**: thông tin KH, ô KPI bấm để lọc. Có **2 chế độ xem**: *Thu gọn* (mặc định — mỗi dòng 1 hàng hóa × 1 HĐ: SL, khoảng ngày xuất / hạn BH, số thiết bị theo trạng thái BH, lượt BH, lần gần nhất; mở dòng ra từng seri) và *Chi tiết* (mỗi seri 1 dòng, nhóm theo Hàng hóa / HĐ / không nhóm, mở dòng xem lịch sử BH). Mở tất cả / Thu gọn tất cả chỉ ở Thu gọn, Excel theo chế độ.
- **Popup thiết bị**: thông tin xuất, HĐ, hạn BH và lịch sử BH.
- **Popup Ghi nhận / Sửa lần BH**: Ngày*, Hình thức*, Kết quả*, NV thực hiện* (chọn nhiều), Tình trạng*, Nội dung xử lý*, Ghi chú. Validate realtime, tự báo trong / ngoài hạn. Có popup Xóa.
- **Thanh DEMO**: đổi người đăng nhập (KTV / NV kinh doanh chỉ xem), mốc tính BH, ngưỡng "sắp hết BH".

## Quyết định lớn (tạm — chờ chốt)
- Thiết bị lấy từ **PXK đã duyệt** (seri). Hàng không seri gộp 1 dòng có SL.
- **Thời hạn BH (tháng) là trường mới trên dòng hàng HĐ bán**. Hạn BH = mốc + số tháng, tính động. HĐ chưa khai thời hạn thì hiện "Chưa có hạn BH" — **tạm ẩn** (02/12/2026): bỏ 4 thiết bị mẫu chưa có hạn, ẩn KPI / cột / ô lọc qua cờ `SHOW_NONE`.
- Lần BH là **bảng mới**, ghi nhận tay, NV nhiều người. Lần BH ngoài hạn vẫn ghi được.
- Quyền: KTV ghi nhận; chỉ người tạo được sửa / xóa. Chưa phân quyền theo cấp.

## Câu hỏi mở — xem spec mục 10
Q1 phân quyền theo cấp · Q2 hàng nào là thiết bị · Q3 mốc tính hạn BH · Q4 thời hạn theo dòng hay cả HĐ · Q5 quyền sửa/xóa + `is_can_delete` · Q6 nối giao việc / phiếu công tác · Q7 thiết bị trả / đổi / thu hồi · Q8 vị trí menu.
