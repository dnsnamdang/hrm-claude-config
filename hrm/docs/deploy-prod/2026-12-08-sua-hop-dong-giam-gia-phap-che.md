# Sửa hợp đồng bán: nhập giảm giá và chuyển Pháp chế nhầm; file đính kèm Yêu cầu xuất hàng

- **Thời gian cập nhật:** 08/12/2026 11:24
- **Ai bị ảnh hưởng:** người lập hợp đồng bán; người xem Yêu cầu xuất hàng
- **Phải làm trước khi báo người dùng:** Không

## 1. Có gì mới
- **Nhập giảm giá khi sửa hợp đồng:** người lập sửa hợp đồng "Đang tạo" hoặc "Không duyệt" nay nhập được giảm giá, vượt trội, khuyến mại mà không cần quyền "Sửa hợp đồng". Trước đây người lập thiếu quyền này không thấy ô **Giảm giá:**.
- **Không chuyển Pháp chế nhầm:** hợp đồng không sửa mẫu in không còn bị gắn "Cần pháp chế duyệt" do tiện ích bảo vệ trên trình duyệt tự chèn mã ẩn vào trang soạn. Sửa lời văn thật vẫn phải qua Pháp chế.
- **File đính kèm Yêu cầu xuất hàng:** file đính kèm ở phiếu tạo bên ERP nay hiện trên HRM, và file thêm ở HRM hiện bên ERP.

## 2. Việc IT cần làm
### Cấp quyền
Không có. Không cần cấp quyền "Sửa hợp đồng" cho người lập chỉ để nhập giảm giá.

### Cấu hình
Không có.

## 3. Kiểm lại trước khi thông báo
1. Người lập mở hợp đồng **Đang tạo** có báo giá nguồn "Không GG", bấm Sửa, tải lại trang → tab **Chi tiết hợp đồng** có ô **Giảm giá:** ở bên phải; chọn "GG mặt hàng" → hiện ô nhập giảm giá.
2. Mở một Yêu cầu xuất hàng tạo bên ERP có file đính kèm → HRM hiện file.

## 4. Nội dung gửi người dùng

> HRM vừa cập nhật: (1) người lập hợp đồng nhập được giảm giá khi sửa hợp đồng đang tạo hoặc không được duyệt; (2) hợp đồng không sửa mẫu in không còn bị chuyển Pháp chế nhầm; (3) file đính kèm của Yêu cầu xuất hàng hiện ở cả ERP và HRM. Trang đang mở từ trước, anh/chị tải lại để dùng bản mới.

## 5. Hỏi đáp thường gặp và lưu ý
- **Không thấy ô "Giảm giá:"?** Ô này chỉ có khi báo giá nguồn là "Không GG". Báo giá đã chọn cách giảm giá thì hợp đồng dùng theo báo giá.
- **Hợp đồng đã bị gắn "Cần pháp chế duyệt" nhầm từ trước** không tự gỡ. Người lập mở sửa, vào tab **Mẫu in**, bấm **Khôi phục mẫu gốc** rồi lưu; hoặc Pháp chế duyệt luôn.

## 6. Thông tin kỹ thuật (cho đội phát triển)
- hrm-api `faf6e8c5e` → `5df56b472` · hrm-client `077cf741e` → `fd9d6b2af`.
- Commit: Pháp chế api `5df56b472`, client `c0b5e9176`; giảm giá client `fd9d6b2af`; file đính kèm api `dfb17efd0` (nguyentrancu97).
- Không có migration, mã quyền hay cấu hình mới. Kéo code lúc 11:18–11:19, build xong 11:24; lần deploy này do phiên / người khác chạy, không phải phiên soạn phiếu.
- Kiểm sau deploy: 2 repo trùng `origin/gop_db`, không còn migration chờ, trang chủ trả 200, worker TPE đang chạy, file giao diện đang phục vụ có bản sửa.
- **Chưa** bấm thử trên bản chính thức. Chưa chạy lại test tự động của phụ lục, khuyến mại, đồng nhất báo giá – hợp đồng. Phần file đính kèm không do phiên này kiểm.
- Các lần deploy khác trong sáng 08/12 (09:28, 10:14, 11:10) không thuộc phiếu này.
