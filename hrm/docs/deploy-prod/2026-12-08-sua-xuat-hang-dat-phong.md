# Sửa Yêu cầu xuất hàng và đặt phòng họp dài ngày

- **Thời gian cập nhật:** 08/12/2026 09:08
- **Ai bị ảnh hưởng:** người lập Yêu cầu xuất hàng từ hợp đồng; người đặt phòng họp
- **Phải làm trước khi báo người dùng:** Không

## 1. Có gì mới
- **Yêu cầu xuất hàng:** hợp đồng thiếu ngày mốc hoặc thời hạn thực hiện nay chọn được khi lập yêu cầu. Trước đây bấm "Yêu cầu xuất hàng" ở hợp đồng này thì form trống. Yêu cầu loại này đi qua Trưởng phòng rồi Ban giám đốc duyệt.
- **Đặt phòng họp:** phiếu đặt qua đêm hoặc dài ngày không còn bị giới hạn 72 giờ. Vẫn không đặt được khi trùng phiếu đã duyệt.

## 2. Việc IT cần làm
### Cấp quyền
Không có.

### Cấu hình
Không có.

## 3. Kiểm lại trước khi thông báo
1. Mở một hợp đồng đang có hiệu lực mà thiếu ngày mốc thực hiện, bấm **Yêu cầu xuất hàng** → form phải có sẵn hợp đồng.
2. Đặt phòng họp dài hơn 3 ngày ở phòng đang trống → không còn báo lỗi quá 72 giờ. Thử xong nhớ huỷ phiếu.

## 4. Nội dung gửi người dùng

> HRM vừa cập nhật: (1) hợp đồng thiếu ngày mốc thực hiện đã lập được Yêu cầu xuất hàng; (2) đặt phòng họp dài ngày không còn giới hạn 72 giờ. Trang đang mở từ trước, anh/chị tải lại để dùng bản mới.

## 5. Hỏi đáp thường gặp và lưu ý
- Phiếu đặt phòng trong 1 ngày vẫn theo giờ mở cửa của phòng như trước.
- Không còn giới hạn thời lượng nên một phiếu có thể giữ phòng rất lâu. Người quản lý phòng nên để ý các phiếu dài ngày.

## 6. Thông tin kỹ thuật (cho đội phát triển)
- hrm-api `09ed4d878` → `9ac995b07` · hrm-client `70cde32de` → `3e706a014` (cùng lần deploy với [tìm kiếm chat](2026-12-08-tim-kiem-chat.md)).
- Commit: xuất hàng `5ce748359`; đặt phòng api `9ac995b07`, client `3e706a014` (khoipv).
- Không có migration, quyền hay cấu hình mới cho hai phần này.
- **Chưa** bấm thử trên bản chính thức.
- 09:11:36 có 1 lượt lập Yêu cầu xuất hàng lỗi deadlock (hợp đồng id 16), đã huỷ trọn, không để lại phiếu dở. Đoạn code ghi phiếu không đổi trong đợt này; chưa rõ giao dịch nào tranh khoá. Cùng hợp đồng có phiếu PYCXH-49677 (09:11:05) và PYCXH-49681 (09:11:46).
