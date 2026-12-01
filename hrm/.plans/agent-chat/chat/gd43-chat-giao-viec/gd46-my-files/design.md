# GĐ46 — My Documents (lưu trữ cá nhân + hộp nhận thông báo, như "Cloud của tôi" Zalo) — THIẾT KẾ (ĐÃ CHỐT 30/11)

> 28/11/2026 nháp "My Files" · **30/11/2026 user chốt đủ 6 câu, đổi tên thành "My Documents"** · tổng đợt: `../README.md`.
> Ký hiệu: **[U]** user chốt · **[B]** người làm tự quyết.

## 1. Mục đích

Mỗi người có 1 chỗ riêng trong Chat để:
- tự gửi ghi chú, ảnh, tệp, link và lưu lại tin quan trọng từ hội thoại khác;
- **nhận bản sao các thông báo cá nhân** [U 30/11]: bản tin sáng, nhắc việc tự động, thông báo đăng ký cơm nhanh cho
  người tiếp nhận (BGĐ).

Mở được trên máy tính và điện thoại.

**Không làm:** chia sẻ My Documents cho người khác; thư mục/cây tệp kiểu Google Drive; soạn thảo tài liệu; share extension
(đợt sau).

**Thất bại nếu:** người khác (kể cả quản trị, super admin qua API chat) đọc được My Documents của mình; tin tự gửi/tự lưu bắn
push hoặc tính chưa đọc; tin thông báo bắn push chat (trùng push hệ thống); tệp xoá khỏi hội thoại gốc làm mất bản đã lưu.

## 2. Hiện trạng (origin/gop_db 30/11, đã kiểm code)

- Hội thoại có `type`: `space · direct · group`; chưa có chat với chính mình.
- Chuyển tiếp (`MessageService::forward`) thêm dòng `files` **trỏ cùng đường dẫn S3**, không chép file thật; toàn bộ chat
  **không có chỗ nào xoá đối tượng S3** (thu hồi / ẩn / xoá lịch sử chỉ đánh dấu) ⇒ tệp đã lưu không mất khi tin gốc bị xoá —
  không cần làm thêm.
- Thu hồi (`recall`) có giới hạn thời gian; "Xoá ở phía tôi" (`hide`) không giới hạn nhưng **chặn tin hệ thống**.
- 3 nguồn thông báo hiện đi `EmployeeInfoService::sendNotification` (chuông + push):
  - Bản tin sáng cá nhân 07:30 T2–T7 + tổng quá hạn sáng thứ Hai — `WorkReminderService::sendDigests` (KHÁC bản tin nhóm GĐ44);
  - Nhắc việc tự động sắp đến hạn / quá hạn — `WorkReminderService::sendDueReminders` (người tắt nhắc: vào chuông, không push);
  - Cơm nhanh qua AGENT → người tiếp nhận đã cấu hình — `Modules/Rice/Jobs/NotifyAgentQuickReceivers`.

## 3. Quyết định đã chốt

| # | Điểm | Chốt |
|---|---|---|
| 1 | Cách dựng | [U] **Hội thoại loại mới `self`**, mỗi người đúng 1, 1 thành viên; tên **"My Documents"**, biểu tượng riêng. Dùng lại giao diện + tính năng chat (gửi chữ/ảnh/tệp/link/sticker, ghim tin, tìm kiếm, panel Ảnh·Tệp·Link, tạo nhắc việc từ tin, xem nhanh tệp) |
| 1b | Thông báo đổ vào | [U] Bản tin sáng (cả tổng quá hạn thứ Hai) · nhắc việc tự động (sắp đến hạn + quá hạn) · cơm nhanh BGĐ (chỉ người được cấu hình tiếp nhận). **Giữ nguyên** chuông + push hệ thống hiện có, nhắn THÊM vào My Documents |
| 1c | Push / chưa đọc | [U] Tin thông báo: **không push chat, có tính chưa đọc** (đưa hội thoại lên đầu theo tin mới). Tin tự gửi / chuyển tiếp vào: không push, không chưa đọc |
| 1d | Người đã tắt nhắc / tắt bản tin | [U] **Vẫn nhắn vào My Documents** — có trong chuông là có trong My Documents |
| 1f | Mở đối tượng từ thẻ (web) | [U 30/11] Nhiệm vụ / Vấn đề ⇒ panel nổi (TaskPanel / IssuePanel như nhóm chat, không rời chat); loại khác ⇒ tab mới. App giữ nguyên (đã mở màn chi tiết đè lên chat, quay lại về chat). Thẻ hiện ĐỦ tên (`notice_title`, `notice_lines` không cắt); chuông / push vẫn cắt 50/56 ký tự |
| 2 | Xoá tin | [U] **Xoá mọi tin, mọi lúc** (cả tin thông báo), không có thu hồi; trả dung lượng ngay |
| 1e | Trình bày tin thông báo | [U 30/11] **Thẻ có nhãn màu**: nhãn phân hệ (màu/icon chuông) + hành động · tiêu đề đậm · ghi chú xám · bản tin sáng liệt kê ĐỦ việc; tin cũ không có meta.title ⇒ chữ thuần |
| 3 | NV nghỉ việc | [U] Giữ nguyên dữ liệu, không ai xem; ngừng nhận tin thông báo (theo luồng thông báo, NV nghỉ vốn không nhận) |
| 4 | Dung lượng | [U] Mỗi tệp ≤ 200 MB (giới hạn chung); **tổng ≤ 1 GB/người** (để ở `config`, mặc định 1 GB); tính tổng `size` tệp của tin còn trong My Documents — **size đo thật trên S3 (HEAD), không tin số client gửi**; URL ngoài bucket ⇒ 422; kiểm trong transaction có khoá dòng hội thoại (fix 30/11) (tệp chuyển tiếp vào cũng tính); xoá tin trả ngay; đầy ⇒ BE chặn gửi/chuyển tiếp tin có tệp, câu báo "My Documents đã dùng X / 1 GB, không đủ chỗ cho tệp này. Hãy xoá bớt tệp cũ."; chữ/link vẫn gửi được; đầu hội thoại có thanh "Đã dùng X / 1 GB", từ 90% đổi màu cảnh báo |
| 5 | Vị trí trong danh sách | [U 30/11, đổi lần 2] **Mặc định GHIM, luôn đứng ĐẦU khối Đã ghim ngay dưới TPE SMART AGENT**; bỏ ghim được (về xếp theo tin mới), ghim lại ⇒ về đầu khối. Chỉ ghim lúc tạo (bỏ ghim rồi không tự ghim lại). Không xoá / rời / thêm người. Tạo sẵn khi tải danh sách lần đầu; tìm được theo tên "My Documents". (Lần 1 chốt "xếp theo tin mới" — đã thay) |
| 6 | Nền tảng | [U] **BE + web + app TPE cùng đợt**: mục "Lưu vào My Documents" trong menu thao tác tin; My Documents đứng đầu hộp chọn nơi chuyển tiếp. Share extension để đợt sau |

Khác (theo mặc định chat): không "đang soạn", không trạng thái trực tuyến, không xem ai đã đọc. Quyền: chỉ chính chủ đọc/gửi
(`ConversationAccess`), không bypass super admin.

[B] Tin thông báo là tin hệ thống trong hội thoại `self`, nội dung theo `notification-convention` (cùng chữ với chuông),
có liên kết mở đúng màn như thông báo gốc. Ghi tin vào My Documents không được làm hỏng/chậm luồng thông báo gốc (lỗi ghi tin
chỉ log, không chặn gửi chuông/push).

## 4. Kiểm thử (định hướng)

- PHPUnit: mỗi người 1 hội thoại `self`; người khác (kể cả super admin) gọi API đọc/gửi/thành viên/tìm kiếm ⇒ 403; chuyển
  tiếp vào chép bản ghi tệp; tin tự gửi không push/không chưa đọc; tin thông báo không push chat, có chưa đọc; xoá mọi tin
  (kể cả hệ thống, quá hạn thu hồi) + trả dung lượng; vượt 1 GB bị chặn, chữ vẫn gửi; không rời/xoá/thêm người; 3 nguồn
  thông báo ghi tin (kể cả người tắt nhắc); lỗi ghi tin không chặn thông báo gốc.
- e2e web: My Documents có trong danh sách, gửi tệp, "Lưu vào My Documents" từ hội thoại khác, panel Tệp hiện tệp vừa lưu,
  thanh dung lượng, xoá tin; tài khoản thứ 2 không thấy.
- App: kiểm trên máy ảo (danh sách, menu tin, hộp chuyển tiếp, thanh dung lượng, xoá).
