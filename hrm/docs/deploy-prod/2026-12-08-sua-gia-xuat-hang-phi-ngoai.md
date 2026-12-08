# Sửa giá xuất hàng của hợp đồng có vượt trội; lập Đề nghị xuất kho hàng khuyến mại

- **Thời gian cập nhật:** 08/12/2026 13:40
- **Ai bị ảnh hưởng:** người lập Yêu cầu xuất hàng từ hợp đồng bán, người lập Đề nghị xuất kho, kế toán
- **Phải làm trước khi báo người dùng:** Không

## 1. Có gì mới
- **Yêu cầu xuất hàng loại "Xuất bán hợp đồng":** hợp đồng có vượt trội (phí ngoài) nay lấy đúng đơn giá sau giảm, gồm cả phần vượt trội. Trước đây phần vượt trội bị tính thành giảm giá nên công nợ khách sẽ thiếu đúng phần đó. Hợp đồng không có vượt trội không đổi.
- **Đề nghị xuất kho hàng khuyến mại** (loại "Xuất khuyến mại" và "Xuất khuyến mại hợp đồng"): ô **Kho xuất** tự điền kho khuyến mại của yêu cầu, cột **SL được xuất** tính theo tồn hàng khuyến mại. Trước đây ô Kho xuất trống và bị khoá.

## 2. Việc IT cần làm
### Cấp quyền
Không có.

### Cấu hình
Không có.

## 3. Kiểm lại trước khi thông báo
1. Mở lập Yêu cầu xuất hàng cho hợp đồng có vượt trội → đơn giá sau giảm = giá niêm yết + vượt trội − giảm giá. Không cần lưu.
2. Mở lập Đề nghị xuất kho từ một yêu cầu xuất khuyến mại đã duyệt → ô Kho xuất có sẵn kho khuyến mại. Không cần lưu.

## 4. Nội dung gửi người dùng

> HRM vừa cập nhật: (1) Yêu cầu xuất hàng của hợp đồng có vượt trội đã lấy đúng đơn giá sau giảm; (2) Đề nghị xuất kho hàng khuyến mại tự điền kho khuyến mại. Trang đang mở từ trước, anh/chị tải lại để dùng bản mới.

## 5. Hỏi đáp thường gặp và lưu ý
- **Phiếu đã lập sai giá trước đó?** Chỉ có PYCXH-49708, đã sửa số liệu lúc 13:33, kế toán xử lý tiếp bình thường.
- **Yêu cầu xuất bán hàng mượn của hợp đồng HRM** lấy sai giá khi hợp đồng có giảm giá: đã sửa ở lần cập nhật 13:50, xem [phiếu xuất bán hàng mượn](2026-12-08-xuat-ban-hang-muon-hop-dong.md).

## 6. Thông tin kỹ thuật (cho đội phát triển)
- hrm-api `cb46ba2c8` → `88b31d6f4` · hrm-client `0f916c784` → `f89757c93`.
- Commit: giá xuất hàng api `88b31d6f4`; khuyến mại api `1dfd942a9`, client `f89757c93` (nguyentrancu97).
- Không có migration, mã quyền hay cấu hình mới.
- Kiểm sau deploy: commit trùng `origin/gop_db`, không còn migration chờ, trang chủ 200, worker TPE đang chạy, quét không còn yêu cầu xuất hàng sai giá.
- Phần giá: test tự động + thử trình duyệt trên local, **chưa** bấm thử trên bản chính thức. Phần khuyến mại: chỉ đọc code, **chưa** chạy thử.
- Số liệu đã sửa tay (cũ/mới): `.plans/gop-db/muon-ban-don-nguyen-tac/sua-du-lieu-prod-0812.md`.
