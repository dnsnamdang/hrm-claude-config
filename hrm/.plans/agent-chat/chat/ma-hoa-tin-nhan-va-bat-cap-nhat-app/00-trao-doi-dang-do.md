# Mã hoá dữ liệu chat + Bắt buộc cập nhật app — trao đổi đang dở

> Trạng thái 02/12/2026: đã chốt hết, thiết kế ở `design.md` + spec đầy đủ. CHƯA đụng source.

## Đã chốt với user
1. **Phương án mã hoá: 1 + 2**
   - (1) Hạ tầng: HTTPS/WSS, mã hoá ổ đĩa DB + backup.
   - (2) Server tự mã hoá trước khi lưu, server giữ khoá ⇒ mọi chức năng đọc tin phía server vẫn chạy.
   - Không làm E2EE.
2. **Phạm vi mã hoá:** nội dung tin (`chat_messages.body`, `body_text`, `meta`), link (`chat_message_links.url`), tệp đính kèm.
   **Không mã hoá:** tên nhóm (`chat_conversations.name`), bình chọn.
3. **Tìm kiếm:** cách 1, giải mã rồi lọc trong PHP. Lấy tin của hội thoại từ mới về cũ theo từng đợt, giải mã, lọc tới khi đủ 30 kết quả; có giới hạn số tin quét (đề xuất 5.000 tin gần nhất).
   Hiện tại: `MessageService::search` (`MessageService.php:518`) dùng `COALESCE(body_text, body) LIKE`, chỉ tìm trong 1 hội thoại.
4. **Tệp:** cách 1. Chuyển tệp chat sang riêng tư trên S3, xem/tải qua link ký tạm của API (đã có route `chat.file.raw`, `ChatFileRawController`). Không tự mã hoá nội dung tệp.
5. **Triển khai đồng thời với chức năng bắt buộc cập nhật app** (không làm hướng tương thích ngược cho app cũ).

## Phát hiện khi đọc code (hrm-api gop_db, TPE_APP develop)
- Tin lưu dạng chữ đọc được trong DB.
- Tệp chat nằm trên CMC S3, bucket `tanphat` (`config/services.php:41`). Hàm upload chung `CmcS3Helper` đặt `ACL => 'public-read'` (`CmcS3Helper.php:71`) ⇒ có link là tải được.
  **CHƯA KIỂM XONG:** route upload mà chat gọi (`ChatComposer.vue` → store `uploadImage`) có đi qua đúng hàm này không.
- API trả thẳng đường dẫn S3 cho client (`ChatPresenter.php:181`). App tải trực tiếp và đoán loại tệp theo đuôi đường dẫn (`image_viewer_page.dart:164`). Chưa đọc `chatIsImage`.
- App gửi sẵn phiên bản trong mọi request: `User-Agent: ios - 2.4.0(120)` (`header_interceptor.dart:28,38`) ⇒ server nhận ra và chặn được cả app đã cài.
  App cũ hiển thị lỗi server (đọc 02/12 trên TPE_APP develop; bản 2.4.0(120) build từ `tpe` ec09f93, chưa đối chiếu nhánh đó):
  - `dio_exception_mapper.dart` → `JsonObjectErrorResponseMapper` lấy câu theo thứ tự `message_mobile` → `meta.message` → `message`.
  - `remote_exception_handler.dart`: HTTP 500 ⇒ thay bằng câu chung `AppMessages.system`; mã khác (vd 426) ⇒ hiện toast đỏ đúng câu server trả.
    401 không `code` ⇒ coi là hết phiên, đăng xuất ⇒ KHÔNG được dùng 401 để chặn.
  - Không có màn chặn: mỗi API bị chặn hiện 1 toast, màn vẫn mở nhưng trống dữ liệu. Không có nút mở store.
  - API chạy ngầm (vị trí, đếm badge…) bị chặn thì có thể không hiện gì.
- TPE_APP chưa có kiểm phiên bản. hrm-api / hrm-client chưa có cấu hình "bản tối thiểu".
- 14 flavor = 14 app trên store (mỗi app một applicationId/bundle id riêng), mỗi app trỏ về một server riêng.
- Laravel 8.65 đã có kiểu cột `encrypted` cast.

## Đề xuất của Claude (user chưa phản đối, cần xác nhận khi viết thiết kế)
- **Thứ tự triển khai:**
  1. Phát hành app bản N gồm màn bắt cập nhật (hỏi server bản tối thiểu theo iOS/Android; nút mở store đúng flavor) và đọc tệp bằng link ký tạm.
  2. Chờ bản N lên cả App Store lẫn CH Play.
  3. Deploy server một lượt: mã hoá tin và link, chuyển tệp sang riêng tư, đặt bản tối thiểu = N.
- **Bản tối thiểu khai theo từng server** (bảng cấu hình trong DB), mỗi cổng bật riêng.
- **Khoá:** khoá chat riêng trong `.env` máy API, tách khỏi máy MySQL, không dùng `APP_KEY`. Backup khoá giữ riêng, không để chung với backup DB.
- **Dữ liệu cũ:** mã hoá lại tin cũ và link cũ theo đợt (backup trước, có lệnh đảo ngược); đổi ACL tệp cũ sang riêng tư.
- **Link ký tạm:** hạn khoảng 24 giờ, đuôi giữ tên tệp.
- **Push:** giữ nguyên nội dung như hiện tại.
- **Phạm vi cổng:** làm TPE trước.

## CÂU HỎI MỞ — ĐÃ CHỐT 02/12: phương án 1 (chặn toàn bộ API)
Với app cũ dưới bản N, server chặn tới đâu?
1. Chặn toàn bộ API (Claude nghiêng về phương án này; mở chặn vào buổi trưa hoặc cuối tuần để tránh giờ chấm công).
2. Chỉ chặn API chat.

## Bước tiếp
Trả lời câu hỏi mở → viết thiết kế đầy đủ (2 phần: bắt cập nhật app + mã hoá) → builder check → user duyệt → plan.
Code thì phải hỏi riêng (repo · nhánh · file · migration).
