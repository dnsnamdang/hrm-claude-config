# Ô tìm kiếm chung trong Chat: tìm hội thoại, nội dung tin nhắn và nhân sự

- **Thời gian cập nhật:** 08/12/2026 09:08 (tìm được đủ tin cũ từ 09:16)
- **Ai bị ảnh hưởng:** mọi người dùng Chat trên web
- **Phải làm trước khi báo người dùng:** Không có cấu hình bắt buộc. Nên thử theo mục 3 trước khi gửi.

## 1. Có gì mới

**Làm được thêm**
- Bấm ô **Tìm** ở đầu cột hội thoại (hoặc Ctrl K) để mở khung tìm kiếm có 2 tab **Chat** và **Nhân sự**.
- **Tab Chat:** tìm theo tên hội thoại và theo **nội dung tin nhắn**, tên tệp gửi kèm. Bấm vào tin là mở đúng tin đó.
- **Tab Nhân sự:** tìm theo tên, mã nhân viên, mã phòng ban. Rê chuột vào một người có nút **Nhắn tin**, **Gọi thoại**, **Gọi video**.
- Gõ tên kiểu dấu nào cũng ra: "Thuý" và "Thúy" như nhau, gõ không dấu cũng được.

**Đổi trên màn cũ**
- **Tin nhắn mới** mở tab Nhân sự của khung tìm kiếm, thay cho cửa sổ danh bạ cũ.
- Gõ ở ô Tìm hiện kết quả trong khung tìm kiếm, không lọc tại chỗ danh sách hội thoại như trước.

## 2. Việc IT cần làm

### Cấp quyền
Không có quyền mới.

### Cấu hình
Không có. Khoá của phần tìm kiếm đã đặt sẵn trên máy chủ.

## 3. Kiểm lại trước khi thông báo
1. Mở Chat trên web, tải lại trang, bấm ô **Tìm** → phải thấy 2 tab Chat và Nhân sự.
2. Ở tab Chat, gõ một từ có trong tin cũ của mình → phải thấy tin ở khối **Tin nhắn**; bấm vào phải mở đúng tin đó.
3. Ở tab Nhân sự, gõ tên một đồng nghiệp không dấu → phải thấy người đó; bấm vào dòng phải mở cửa sổ nhắn tin.
4. Gửi một tin mới rồi tìm lại một từ trong tin → phải ra.

## 4. Nội dung gửi người dùng

> **Tiêu đề: HRM — Chat trên web có ô tìm kiếm mới**
>
> Chào anh/chị,
>
> Chat trên web HRM vừa có ô tìm kiếm mới. Anh/chị bấm ô **Tìm** ở đầu danh sách hội thoại:
>
> 1. Tab **Chat**: tìm theo tên hội thoại và nội dung tin nhắn. Bấm vào kết quả để mở đúng tin.
> 2. Tab **Nhân sự**: tìm đồng nghiệp theo tên, mã nhân viên hoặc mã phòng ban, rồi nhắn tin hoặc gọi ngay.
>
> Gõ có dấu hay không dấu đều tìm được. Trang đang mở từ trước thì tải lại để dùng bản mới. Cần hỗ trợ, anh/chị liên hệ bộ phận IT.

## 5. Hỏi đáp thường gặp và lưu ý
- **Gõ đúng mà không ra tin?** Tìm nội dung khớp từ đầu của từ: "báo" ra "báo giá", còn "áo" thì không. Cần gõ ít nhất 2 ký tự.
- **Có tìm được tin của nhóm mình không tham gia không?** Không. Tin đã thu hồi cũng không tìm ra.
- **Không tìm trong:** bình chọn, thẻ nhiệm vụ / vấn đề, tin hệ thống, ghi chú, vị trí.
- **Ứng dụng điện thoại:** chưa có ô tìm kiếm này, **đừng thông báo về app trong đợt này**.

## 6. Thông tin kỹ thuật (cho đội phát triển)
- hrm-api `09ed4d878` → `9ac995b07` · hrm-client `70cde32de` → `3e706a014` (nhánh `gop_db`).
- 1 migration đã chạy: `2026_12_08_000001_create_chat_message_terms_table` (bảng mới).
- `.env` hrm-api thêm `CHAT_SEARCH_KEY`. KHÔNG đổi khoá; đổi thì phải chạy lại `php artisan chat:search-index`. Bản `.env` trước khi sửa: `~/env-backup/` trên máy chủ.
- KHÔNG chạy `config:cache`: prod không dùng config cache và code còn nhiều chỗ gọi `env()` ngoài `config/`.
- `chat:search-index`: 23.837 tin, 7 phút 37 giây, 579.681 dòng, 97 MB. Không tin nào có từ tìm được mà thiếu chỉ mục; 2 tin gửi sau đó cũng được ghi chỉ mục.
- Kiểm sau deploy: script thoát 0, trang 200, không còn migration chờ, 9 tiến trình nền chạy, 0 việc hàng đợi lỗi. **Chưa** đăng nhập bấm thử trên bản chính thức.
- Hồ sơ: `.plans/agent-chat/chat/gd51-tim-kiem-chat/`.
