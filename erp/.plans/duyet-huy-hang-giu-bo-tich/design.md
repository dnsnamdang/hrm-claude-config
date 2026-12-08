# Duyệt yêu cầu huỷ hàng giữ: bỏ tích vẫn bị huỷ + chặn khác công ty (@dnsnamdang, 08/12/2026)

## Lỗi
Kế toán bỏ tích "Cần hủy" một dòng khi lập phiếu huỷ (PHHG) nhưng dòng đó vẫn bị trừ số giữ. `PrepickCancel::syncProducts` chỉ bỏ qua dòng khi vừa bỏ tích vừa có SL 0, trong khi form vẫn gửi SL cũ của dòng bỏ tích.

## Sửa (chỉ backend, không migration)
- `PrepickCancel::syncProducts`: bỏ tích hoặc SL 0 đều không huỷ.
- KHÔNG chặn duyệt vượt SL yêu cầu: đã thêm rồi gỡ trong ngày 08/12, user chốt giữ đúng Redmine #11202 (kế toán được huỷ nhiều hơn số đề nghị nếu còn hàng giữ), giống HRM.
- `PrepickCancelRequest::canApprove`: công ty của yêu cầu phải trùng công ty đang thao tác. Áp cho cả nút trên danh sách, màn xem, nạp dữ liệu lập phiếu, không duyệt và duyệt.

## Chưa sửa (ngoài phạm vi user chọn)
- So SL theo đơn vị đang chọn với số giữ theo đơn vị gốc.
- Không khoá phiếu khi duyệt đồng thời.
- Gửi yêu cầu không báo kế toán (code tìm theo `warehouse_id`, cột đã bỏ).
- Lý do không duyệt không hiện ở màn xem / sửa.
- Quyền "Xem phiếu hàng giữ" thấy danh sách nhưng không mở được phiếu người khác lập.
