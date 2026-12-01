# GĐ42 — Xem nhanh tệp trong chat (không cần tải về, như Zalo)

> 24/11/2026 · trạng thái: **THIẾT KẾ — chờ user duyệt** · chưa đụng source.
> Phạm vi: hrm-api + hrm-client (nhánh tách từ `origin/gop_db`) + TPE_APP (`develop`).

## 1. Mục đích

Người dùng gửi PDF / Word / Excel… vào nhóm hoặc chat 1–1. Hiện bấm vào tệp thì trình duyệt **tải tệp về máy**
(web) hoặc **mở ra trình duyệt ngoài** (app). User muốn bấm vào là **xem ngay tại chỗ**, đọc xong đóng lại, giống Zalo.
Chỉ khi cần giữ tệp mới bấm Tải xuống.

## 2. Hiện trạng (đọc trên `origin/gop_db` + `origin/develop` ngày 24/11)

- Web `components/chat/ChatMessageItem.vue:177`: tệp không phải ảnh = `<a :href="f.url" target="_blank">`. Tab **Tệp** ở
  panel phải (`ChatSidePanel.vue`) cũng là link `_blank`. Ảnh đã có `ChatImageViewer` (vue-easy-lightbox, portal ra body).
- Tệp nằm trên S3 CMC công khai (`https://tanphat.s3.cloud.cmctelecom.vn/...`), upload bằng API upload chung; BE chỉ ghi
  URL vào bảng `files` (`table = chat_messages`).
- **Lý do web tải về:** đã `curl -I` một PDF trên S3 ⇒ `Content-Type: application/octet-stream` ⇒ trình duyệt tải xuống
  thay vì hiển thị.
- S3 **không bật CORS** (OPTIONS ⇒ 403) ⇒ JS trên trang không đọc được nội dung tệp trực tiếp.
- Dung lượng tệp gửi tối đa 25 MB (`ChatComposer.vue` `MAX_FILE_MB = 25`).
- App `chat_room_page.dart` `_openFile`: `launchUrl(..., externalApplication)`. App đã có `dio`, `open_file`,
  `path_provider`, `flutter_cache_manager`.
- `components/modal/FilePreviewModal.vue` (19 màn đang dùng: Office Online + Google Viewer) — **không sửa**, tránh ảnh
  hưởng màn khác.

## 3. Mục tiêu / không làm / không được xảy ra

**Mục tiêu**
- Web: bấm tệp trong tin nhắn hoặc trong tab Tệp ⇒ mở **ô xem toàn màn** trong trang. PDF, ảnh, txt/csv, mp4, mp3 xem
  trực tiếp; Word / Excel / PowerPoint xem qua Office Online.
- App: bấm tệp ⇒ tải ngầm (có vòng tiến độ) vào bộ nhớ đệm ⇒ mở trình xem của máy. Lần sau mở lại không tải lại.

**Không làm**
- Không sửa `FilePreviewModal`, không sửa API upload chung, không ghi lại metadata S3.
- Không xem trước tệp ở Nhiệm vụ / Vấn đề / màn khác (chỉ chat).
- Không làm thanh lướt qua lại giữa các tệp (←/→) — mỗi lần xem 1 tệp.

**Không được xảy ra**
- API xem tệp trở thành "proxy mở" lấy bất kỳ URL nào (SSRF) hoặc cho người ngoài cuộc trò chuyện xem tệp.
- Tin đã thu hồi vẫn xem được tệp qua API mới.
- Luồng gửi / chuyển tiếp / tải tệp hiện có thay đổi hành vi.

## 4. Cách làm đã chọn (user chốt 24/11: **1 + 3**)

| | Phương án | Được | Mất | Chọn |
|---|---|---|---|---|
| Web 1 | API trung gian hrm-api trả tệp đúng kiểu, xem bằng trình xem trình duyệt; Office qua Office Online | Không đụng S3/dữ liệu cũ; mọi tệp cũ xem được ngay; kiểm được quyền | Tệp đi qua server HRM (tối đa 25 MB/lần) | ✅ |
| Web 2 | Ghi đúng Content-Type khi upload + chạy sửa toàn bộ tệp cũ trên S3 prod | Không tốn tải server | Đụng API upload dùng chung + ghi hàng loạt S3 prod; không kiểm quyền | |
| App 3 | Tải ngầm vào cache ⇒ mở bằng trình xem của máy (`open_file`) | Không thêm thư viện; iPhone xem trong app mọi loại Office/PDF | Android phụ thuộc ứng dụng đọc tệp có trên máy | ✅ |
| App 4 | Màn xem riêng: thư viện PDF + Office Online trong webview | Giống nhau mọi máy | +2 thư viện; Office Online chậm trên 4G, giới hạn dung lượng | |

Đã loại: Google Viewer cho PDF (hay báo không xem được, phụ thuộc Google).

## 5. Thiết kế

### 5.1 hrm-api

- **`GET /chat/conversations/{id}/files/{fileId}/preview-url`** (auth JWT, cùng middleware đọc chat như `side-panel`):
  - Kiểm: `files.table = chat_messages`, tin thuộc đúng cuộc trò chuyện `{id}`, người gọi là thành viên, tin **chưa thu
    hồi**, tin không bị "Xóa phía tôi" với người gọi (theo logic ẩn tin hiện có).
  - Trả `{ url: <link ký tạm 10 phút>, kind: 'inline'|'office'|'none', name, size, mime }`.
    - `inline`: pdf, ảnh, txt, csv, mp4/webm, mp3/wav/m4a.
    - `office`: doc(x), xls(x), ppt(x) — FE dùng chính URL S3 công khai đưa vào Office Online (Office tự lấy tệp).
    - `none`: còn lại (zip, rar, dwg…).
- **`GET /chat/files/{fileId}/raw?expires=..&signature=..`** (middleware `signed`, KHÔNG cần JWT — vì `<iframe>` /
  `<video>` không gửi được header Bearer):
  - Chỉ đọc từ `files.file_path` của đúng `fileId` (không nhận URL từ client ⇒ không SSRF); chỉ chấp nhận host S3 đã cấu
    hình.
  - Stream từ S3 về (không nạp cả tệp vào RAM), header `Content-Type` theo đuôi tệp (txt/csv thêm `charset=utf-8`),
    `Content-Disposition: inline; filename*=UTF-8''<tên>`, `X-Content-Type-Options: nosniff`, cache riêng tư ngắn.
  - Hỗ trợ `Range` để video / PDF lớn tua được (chuyển tiếp header Range sang S3).
- Tin chuyển tiếp: dòng `files` riêng trỏ cùng `file_path` ⇒ dùng `fileId` của tin được chuyển tiếp, không cần xử lý thêm.

### 5.2 hrm-client

- Component mới **`components/chat/ChatFileViewer.vue`**, portal ra `<body>` như `ChatImageViewer` (tránh kẹp z-index
  trong ngăn kéo chat):
  - Nền tối toàn màn. Thanh trên: icon loại tệp · tên tệp · dung lượng · người gửi · giờ · nút **Tải xuống** · **Mở tab
    mới** · **Đóng**. Esc / ✕ đóng.
  - Thân: `inline` pdf/txt ⇒ `<iframe src=raw>`; mp4 ⇒ `<video controls>`; mp3 ⇒ `<audio controls>`;
    `office` ⇒ `<iframe src="https://view.officeapps.live.com/op/embed.aspx?src=<url S3>">`;
    `none` ⇒ ô "Không xem trước được loại tệp này" + nút Tải xuống.
  - Đang lấy link / iframe đang tải ⇒ vòng quay; lỗi (403, mạng) ⇒ thông báo + Tải xuống.
  - Office: tệp > 10 MB ⇒ không gọi Office Online (giới hạn của Microsoft), hiện "Tệp lớn, vui lòng tải xuống".
- `ChatMessageItem.vue`: tệp không phải ảnh bấm thường ⇒ `$emit('open-file', f)`; **Ctrl/Cmd/Shift + bấm** vẫn mở tab
  mới như cũ (giống cách đang làm với ảnh).
- `ChatSidePanel.vue` tab Tệp (tóm tắt + Xem thêm): cùng hành vi.
- `ChatPane.vue`: gắn `ChatFileViewer` (tải lười) cạnh `ChatImageViewer`.
- Tải xuống: dùng URL S3 gốc (S3 đã trả octet-stream ⇒ trình duyệt tự tải).

### 5.3 TPE_APP

> Nền (user chốt 24/11): nhánh mới tách từ `develop` LOCAL `b09d8d8` (đã có GĐ41, chưa push) ⇒ GĐ42 app chỉ lên store
> sau khi GĐ41 đã push + build.

- `_openFile` (phòng chat + màn Ảnh/Tệp/Link): thay `launchUrl` bằng:
  1. Ảnh ⇒ giữ trình xem ảnh hiện có.
  2. Còn lại ⇒ tải bằng `dio` vào thư mục cache (`getTemporaryDirectory()/chat_files/<fileId>_<tên>`), hiện vòng tiến
     độ % ngay trên ô tệp, bấm lại khi đang tải ⇒ huỷ.
  3. Tải xong ⇒ `OpenFile.open(path)`. iOS: QuickLook trong app. Android: chọn ứng dụng; không có ứng dụng phù hợp ⇒
     toast "Máy chưa có ứng dụng đọc loại tệp này" + gợi ý Chia sẻ (share_plus đã có).
  4. Đã có trong cache ⇒ mở ngay. Cache tự dọn theo hệ điều hành (thư mục tạm).
- App lấy thẳng URL S3 công khai (đã có trong payload tin) — không qua API mới.

## 5.3b Bổ sung 24/11 (user chốt sau khi thử web): nút **Xem** / **Tải về** trên ô tệp

- Ô tệp trong **tin nhắn** và mỗi dòng ở **tab Tệp** panel phải có 2 nút: 👁 **Xem** (mở ô xem, như bấm vào ô tệp) ·
  ⬇ **Tải về** (tải thẳng về máy, không mở ô xem). Bấm vào tên / ô tệp vẫn = Xem trước.
- Tải về lấy **tên gốc** (vd "Biên bản bàn giao.pdf"), không lấy tên trên S3: `preview-url?download=1` ký link có
  `download=1` (tham số nằm TRONG chữ ký) ⇒ API trả tệp trả `Content-Disposition: attachment` + tên gốc. Host ngoài
  danh sách (`url = null`) ⇒ tải bằng link gốc như cũ.
- Nút Tải xuống trên thanh ô xem dùng cùng đường tải này.
- App (Task 6): ô tệp cũng có Xem / Tải về; Tải về = tải vào cache rồi mở bảng Chia sẻ / Lưu vào Tệp của máy.

## 5.4 Các quyết định Claude tự chốt (sau vòng soát độc lập 24/11 — user kiểm lại khi đọc)

1. **Host được phép đọc (chống SSRF):** `files.file_path` do client gửi lên lúc gửi tin ⇒ danh sách host cho phép là chốt
   chặn thật. Lấy từ config `chat.preview_hosts` (mặc định = host của `AWS_URL`; local thêm qua `.env`). DB local đang có
   57 tệp trên S3 CMC + 151 tệp `127.0.0.1:3080/3040` (dữ liệu test). URL không thuộc danh sách ⇒ `kind = none`, giữ
   nút Mở như cũ. Chỉ cổng TPE ở đợt này (theo quy tắc làm TPE trước).
2. **Web trên điện thoại** (ngăn kéo chat mở trên trình duyệt di động, màn < 768px): Safari iOS chỉ hiện trang 1 của PDF
   trong `<iframe>` ⇒ màn hẹp không dùng iframe, mở **link ký tạm ở tab mới** (trình duyệt di động tự hiện đủ PDF).
   Office trên màn hẹp cũng mở tab mới tới Office Online.
3. **Server prod:** không đổi cấu hình nginx/PHP. Stream bằng header ứng dụng (`X-Accel-Buffering: no`), tắt giới hạn
   thời gian cho riêng request này; đo thử tệp 25 MB trên dev trước khi deploy TPE.
4. **Link ký tạm không gắn người:** chấp nhận. Lý do: link S3 gốc vốn đã công khai và đã nằm sẵn trong dữ liệu tin
   (Office Online cũng nhận link S3 gốc), nên gắn thêm người vào link ký không tăng mức bảo vệ thật. Thời hạn 10 phút.
   Kiểm thành viên + thu hồi ở bước xin link.

## 6. Kiểm

- hrm-api: PHPUnit cho 2 API — thành viên / không phải thành viên / tin thu hồi / chữ ký hết hạn / fileId của bảng khác.
- hrm-client: Playwright đo DOM: mở PDF (iframe có `src` raw, response `application/pdf` inline), mở docx (iframe
  Office), loại không hỗ trợ, Esc đóng, Ctrl+bấm vẫn mở tab; kiểm từ tin nhắn và từ tab Tệp; ca không phải thành viên.
- App: máy ảo iPhone + Android, `flutter analyze` + test widget cho trạng thái tải.

## 7. Để lại cho người làm

- Danh sách đuôi ↔ mime cụ thể, thời hạn link ký (đề xuất 10 phút), cách stream (Guzzle stream hoặc `Storage::disk`).
- Chi tiết giao diện vòng tiến độ trên ô tệp ở app theo khuôn GĐ36/GĐ41.
