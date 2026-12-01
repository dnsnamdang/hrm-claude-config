# GĐ42 Xem nhanh tệp trong chat — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Bấm tệp trong chat là xem ngay (web: ô xem toàn màn; app: tải ngầm vào cache rồi mở trình xem của máy), không phải tải về.

**Architecture:** hrm-api cấp link ký tạm (kiểm thành viên + tin còn hiện) và stream tệp từ S3 với đúng Content-Type + `inline`. hrm-client dựng `ChatFileViewer` (portal ra body như `ChatImageViewer`) nhúng link đó, Office đi qua Office Online bằng URL S3 gốc. TPE_APP tải bằng `dio` vào thư mục tạm rồi `OpenFile.open`.

**Tech Stack:** Laravel 8 / PHP 7.4 (Guzzle, signed route) · Nuxt 2 / Vue 2 · Flutter (dio 4, open_file, path_provider).

**Spec:** `HRM/.plans/agent-chat/chat/gd42-xem-nhanh-tep/design.md`

**Nhánh:** hrm-api + hrm-client: `gop_db-chat-xem-nhanh-tep` tách từ `origin/gop_db` (worktree riêng `websites/wt-xem-nhanh-tep/`). TPE_APP: `feature/chat-xem-nhanh-tep` tách từ `develop` LOCAL `b09d8d8`. **Chưa được phép code — hỏi user riêng trước Task 1.**

## Global Constraints

- Không sửa `components/modal/FilePreviewModal.vue`, API upload chung, metadata S3.
- Chỉ chat (tin nhắn + panel phải/màn Ảnh·Tệp·Link). Không làm ←/→ lướt giữa các tệp.
- Link ký tạm hạn **10 phút**; Office Online chỉ khi tệp ≤ **10 MB**; tệp chat tối đa 25 MB.
- `kind`: `inline` = pdf, jpg/jpeg/png/gif/webp/bmp/svg, txt, csv, mp4, webm, mp3, wav, m4a · `office` = doc, docx, xls, xlsx, ppt, pptx · còn lại `none`.
- Host cho phép = `config('services.chat_preview.hosts')` (env `CHAT_PREVIEW_HOSTS`, phân cách dấu phẩy; mặc định = host của `AWS_URL`). URL ngoài danh sách ⇒ `kind = none`, `url = null`.
- Không đổi cấu hình nginx/PHP prod. Màn web < 768px: không iframe, mở tab mới.
- UI theo CLAUDE.md HRM: `V2BaseIconButton`/`V2BaseButton`, chữ xám `#6b7280` (không `.text-muted`), tiếng Việt.

## Review Focus

1. Tên tệp tiếng Việt có dấu/khoảng trắng ⇒ header `Content-Disposition` không vỡ, tên hiển thị đúng → Task 2 `test_raw_utf8_filename`.
2. Tin đã thu hồi / "Xóa phía tôi" / trước mốc xoá lịch sử ⇒ xin link trả 404 → Task 1 `test_preview_url_hidden_messages_404`.
3. Đuôi chữ HOA (`BAOCAO.PDF`) hoặc URL có `?query` ⇒ vẫn nhận đúng loại → Task 1 `test_kind_of`.
4. Mở ô xem trong ngăn kéo chat (z-index 1035) ⇒ ô xem nằm trên thanh menu, không bị che → Task 4 ca "trong ngăn kéo" đo z-index/toạ độ.
5. App: bấm tệp hai lần khi đang tải ⇒ huỷ, không mở 2 lần; mạng rớt ⇒ xoá tệp dở, toast lỗi → Task 5 `cancel` + `failed download removes partial`.

---

### Task 1: API xin link xem tệp (hrm-api)

**Files:**
- Create: `Modules/Assign/Services/Chat/ChatFilePreviewService.php`
- Modify: `Modules/Assign/Http/Controllers/Api/V1/Chat/ChatController.php` (thêm `filePreviewUrl`)
- Modify: `Modules/Assign/Routes/Chat/api.php` (trong nhóm `/conversations/{id}`, middleware `$chatRead`)
- Modify: `config/services.php` (khoá `chat_preview.hosts`)
- Test: `Modules/Assign/Tests/Feature/Workspace/ChatFilePreviewTest.php` (khuôn `ChatSidePanelTest`: `DatabaseTransactions`, `ME = 13`, `group()`, `send()`)

**Interfaces:**
- Produces:
  - `ChatFilePreviewService::kindOf(string $nameOrUrl): string` — `'inline'|'office'|'none'`
  - `ChatFilePreviewService::mimeOf(string $nameOrUrl): string` — txt/csv kèm `; charset=utf-8`; không biết ⇒ `application/octet-stream`
  - `ChatFilePreviewService->isAllowedUrl(string $url): bool`
  - `ChatFilePreviewService->findVisibleFile(ChatConversation $c, int $me, int $fileId): ?\App\Models\File` — dùng đúng lọc như `ChatResourceService::scopeVisible` (tách thành `public static function scopeVisible` hoặc gọi lại, KHÔNG chép logic)
  - Route `GET /api/v1/assign/chat/conversations/{id}/files/{fileId}/preview-url` ⇒ `data: {url: string|null, source_url: string, kind, name, size: int|null, mime}`; `url` là đường dẫn TƯƠNG ĐỐI `/api/v1/assign/chat/files/{fileId}/raw?expires=…&signature=…` (ký `absolute = false` vì FE gọi API qua proxy `/api`)

- [x] **Step 1: Viết test hỏng**
  - `test_kind_of`: `kindOf('a.PDF') === 'inline'`, `kindOf('https://x/y/b.docx?v=1') === 'office'`, `kindOf('c.zip') === 'none'`, `kindOf('d.MP4') === 'inline'`.
  - `test_preview_url_member_ok`: nhóm có ME, gửi tin `files: [{url: 'https://<host cho phép>/t/bao-cao.pdf', name: 'Báo cáo.pdf', size: 1000}]` ⇒ 200, `kind = inline`, `url` bắt đầu `/api/v1/assign/chat/files/`, có `signature=`.
  - `test_preview_url_non_member_403`: actAs NV không trong nhóm ⇒ 403 (middleware `$chatRead`).
  - `test_preview_url_hidden_messages_404`: tin đã thu hồi ⇒ 404; tin ME "Xóa phía tôi" ⇒ 404.
  - `test_preview_url_file_of_other_conversation_404`: `fileId` thuộc tin hội thoại khác, hoặc `files.table != chat_messages` ⇒ 404.
  - `test_preview_url_host_not_allowed`: URL `https://evil.test/a.pdf` ⇒ 200, `kind = none`, `url = null`.
- [x] **Step 2: Chạy, xác nhận hỏng** — `php artisan test Modules/Assign/Tests/Feature/Workspace/ChatFilePreviewTest.php` ⇒ FAIL (class/route chưa có).
- [x] **Step 3: Cài đặt** service + route + `ChatController::filePreviewUrl(Request $r, $id, $fileId, ChatFilePreviewService $svc)`; `URL::temporarySignedRoute('chat.file.raw', now()->addMinutes(10), ['fileId' => $file->id], false)`. Route `chat.file.raw` khai tạm ở Task 2 — làm Task 1 thì khai luôn tên route trỏ tới controller rỗng.
- [x] **Step 4: Chạy lại** ⇒ PASS; chạy thêm `ChatSidePanelTest` (nếu tách `scopeVisible`) ⇒ PASS.
- [x] **Step 5: Commit** `feat(chat): API xin link xem nhanh tệp (GĐ42)`

### Task 2: API stream tệp qua link ký (hrm-api)

**Files:**
- Create: `Modules/Assign/Http/Controllers/Api/V1/Chat/ChatFileRawController.php`
- Modify: `Modules/Assign/Routes/Chat/api.php` — route NGOÀI nhóm `auth:api`: `GET v1/assign/chat/files/{fileId}/raw`, name `chat.file.raw`, middleware `signed:relative` (Laravel 8.65 có tham số `relative` — test Step 1 chứng minh; nếu không có thì tự kiểm `$request->hasValidSignature(false)` trong controller)
- Test: `Modules/Assign/Tests/Feature/Workspace/ChatFilePreviewTest.php` (thêm ca)

**Interfaces:**
- Consumes: `ChatFilePreviewService::mimeOf`, `->isAllowedUrl` (Task 1)
- Produces: response stream, status 200 hoặc 206; header `Content-Type`, `Content-Disposition: inline; filename="<ascii>"; filename*=UTF-8''<rawurlencode>`, `X-Content-Type-Options: nosniff`, `Cache-Control: private, max-age=600`, `X-Accel-Buffering: no`, chuyển tiếp `Content-Length`/`Content-Range`/`Accept-Ranges` từ S3.
- Guzzle client lấy qua container (`app(\GuzzleHttp\Client::class)`) để test thay bằng `MockHandler`.

- [x] **Step 1: Viết test hỏng**
  - `test_raw_requires_valid_signature`: không chữ ký / chữ ký sai / hết hạn (`Carbon::setTestNow(+11 phút)`) ⇒ 403.
  - `test_raw_streams_inline_pdf`: bind Guzzle mock trả `200`, body `%PDF-1.4`, header `Content-Type: application/octet-stream` ⇒ response 200, `Content-Type: application/pdf`, `Content-Disposition` bắt đầu `inline;`, body `%PDF-1.4`.
  - `test_raw_utf8_filename`: tên `Báo cáo tháng 11.pdf` ⇒ header chứa `filename*=UTF-8''B%C3%A1o%20c%C3%A1o%20th%C3%A1ng%2011.pdf`.
  - `test_raw_range_passthrough`: request `Range: bytes=0-3`, mock nhận đúng header Range và trả 206 + `Content-Range: bytes 0-3/8` ⇒ response 206 cùng header.
  - `test_raw_host_not_allowed_404`: `file_path` ngoài danh sách host ⇒ 404, mock KHÔNG bị gọi.
- [x] **Step 2: Chạy, xác nhận hỏng.**
- [x] **Step 3: Cài đặt** `ChatFileRawController::raw(Request $r, int $fileId): StreamedResponse` — `File::where('table', ChatMessage::FILE_TABLE)->findOrFail`, kiểm host, Guzzle `['stream' => true, 'http_errors' => false, 'headers' => ['Range' => …]]`, `set_time_limit(0)`, đọc 64 KB/lượt ra output. S3 trả ≥ 400 ⇒ 502.
- [x] **Step 4: Chạy cả file test** ⇒ PASS. Gọi tay trên local: `curl -sI "http://127.0.0.1:8000<url từ Task 1>"` với 1 PDF S3 thật ⇒ `Content-Type: application/pdf`.
- [x] **Step 5: Commit** `feat(chat): stream tệp chat qua link ký tạm (GĐ42)`

### Task 3: Ô xem tệp trên web (hrm-client)

**Files:**
- Create: `components/chat/ChatFileViewer.vue`
- Modify: `components/chat/ChatMessageItem.vue:177` (tệp không phải ảnh), `components/chat/ChatSidePanel.vue` (mục tệp ở tóm tắt + "Xem thêm"), `components/chat/ChatPane.vue` (gắn viewer, tải lười cạnh `ChatImageViewer` dòng ~206/284), `utils/chat/chatFormat.js` (thêm `previewKindOf` cho đồng bộ BE — chỉ dùng hiển thị icon/nhãn, quyết định cuối lấy `kind` BE)

**Interfaces:**
- Consumes: API Task 1 qua `chatApi(this.$axios).get('chat/conversations/{id}/files/{fileId}/preview-url')`
- Produces:
  - `ChatFileViewer` method `open({ conversationId: number, file: {id, name, url, size}, senderName?: string, createdAt?: string })`, `close()`; `data-testid`: `chat-file-viewer`, `chat-file-frame`, `chat-file-video`, `chat-file-audio`, `chat-file-unsupported`, `chat-file-download`, `chat-file-newtab`, `chat-file-close`
  - `ChatMessageItem` emit `open-file` (payload = file object); `ChatSidePanel` emit `open-file` (payload `{id, name, url, size, sender_name, created_at}`)

- [x] **Step 1: Dựng `ChatFileViewer`** — portal ra `<body>` như `ChatImageViewer.vue` (comment GĐ18 lý do z-index), nền tối, thanh trên: `iconOf(file)` · tên · `sizeOf` · người gửi · giờ · Tải xuống (`<a :href="file.url" download>`) · Mở tab mới (`url` ký nếu có, không thì `file.url`) · Đóng; Esc đóng (gỡ listener khi đóng). Thân theo `kind`: pdf/txt/csv ⇒ `<iframe :src="url">`; video ⇒ `<video controls>`; audio ⇒ `<audio controls>`; office ≤ 10 MB ⇒ iframe `https://view.officeapps.live.com/op/embed.aspx?src=` + `encodeURIComponent(source_url)`, > 10 MB ⇒ khối "Tệp lớn, vui lòng tải xuống"; none ⇒ "Không xem trước được loại tệp này" + Tải xuống. Đang chờ API/iframe ⇒ spinner; lỗi API ⇒ `firstError(err)` + Tải xuống.
- [x] **Step 2: Màn hẹp** — `window.innerWidth < 768`: không mở ô xem; xin link rồi `window.open(kind==='office' ? officeUrl : url, '_blank')` (mở tab rỗng ĐỒNG BỘ trước khi gọi API rồi gán `location`, tránh trình duyệt chặn popup).
- [x] **Step 3: Nối sự kiện** — `ChatMessageItem`: thay `<a target=_blank>` bằng `<a :href="f.url" @click="onFileClick($event, f)">`; Ctrl/Cmd/Shift/nút giữa ⇒ để mặc định; còn lại `preventDefault` + emit. `ChatSidePanel` tương tự cho mục tệp. `ChatPane` nhận `open-file` từ cả 2 nơi ⇒ `$refs.fileViewer.open({...})`.
- [x] **Step 4: Kiểm tay bằng Playwright MCP** (`http://127.0.0.1:3000`, tài khoản namdangit): mở PDF, docx, zip; đo `getBoundingClientRect` ô xem phủ toàn viewport và `z-index` > thanh menu khi mở trong ngăn kéo chat.
- [x] **Step 5: Commit** `feat(chat): ô xem nhanh tệp trong chat web (GĐ42)`

### Task 4: E2E web

**Files:**
- Create: `HRM/e2e/tests/assign/chat-xem-tep.spec.ts` (khuôn `chat-panel-phai.spec.ts`: tạo nhóm + gửi tin có tệp qua API, serial)

- [x] **Step 1: Viết các ca** — (a) PDF từ tin: bấm ⇒ `chat-file-viewer` hiện, `chat-file-frame` có `src` chứa `/files/` + `signature=`, request đó trả `content-type` `application/pdf` và `content-disposition` bắt đầu `inline`; (b) docx ⇒ iframe `src` bắt đầu `https://view.officeapps.live.com/`; (c) zip ⇒ `chat-file-unsupported` + nút Tải xuống; (d) Esc đóng; (e) Ctrl+bấm ⇒ có tab mới, không mở ô xem; (f) từ tab Tệp panel phải; (g) mở trong ngăn kéo chat: hộp ô xem phủ viewport, `elementFromPoint` ở góc trái trên trả phần tử thuộc `chat-file-viewer`; (h) viewport 390×844 ⇒ không có `chat-file-viewer`, có tab mới; (i) NV không thuộc nhóm gọi API xin link ⇒ 403.
- [x] **Step 2: Chạy TOÀN BỘ bộ chat liên quan** — `cd e2e && PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH" npx playwright test chat-xem-tep chat-panel-phai chat-core chat-drawer` ⇒ đọc dòng tổng kết: 0 failed, 0 did not run.
- [x] **Step 3: Commit** (repo chứa e2e) `test(chat): e2e xem nhanh tệp (GĐ42)`

### Task 5: Trình mở tệp có cache (TPE_APP)

**Files:**
- Create: `app/lib/ui/chat/service/chat_file_opener.dart`
- Test: `app/test/ui/chat/chat_file_opener_test.dart`

**Interfaces:**
- Produces:
  - `class ChatFileOpener { ChatFileOpener({Dio? dio, Future<Directory> Function()? tempDir, Future<OpenResult> Function(String path)? opener}); String cacheKey(ChatFile f); Future<File?> cached(ChatFile f); Future<ChatFileOpenOutcome> open(ChatFile f, {void Function(double progress)? onProgress, CancelToken? cancel}); }`
  - `enum ChatFileOpenOutcome { opened, cancelled, failed, noApp }`
  - Đường dẫn cache: `<temp>/chat_files/<id hoặc md5(url)>_<tên đã lọc ký tự / \ : * ? " < > |>`

- [x] **Step 1: Viết test hỏng** (Dio mock bằng `HttpClientAdapter` giả, `tempDir` = thư mục tạm test, `opener` giả):
  - `downloads once then reuses cache`: lần 1 gọi adapter 1 lần + opener nhận đúng path; lần 2 không gọi adapter.
  - `reports progress`: onProgress nhận dãy tăng, giá trị cuối `1.0`.
  - `cancel`: huỷ giữa chừng ⇒ `cancelled`, không còn tệp ở cache, opener không được gọi.
  - `failed download removes partial`: adapter ném lỗi ⇒ `failed`, không còn tệp dở.
  - `noApp`: opener trả `ResultType.noAppToOpen` ⇒ `noApp`.
  - `cacheKey sanitizes name`: `a/b:c?.pdf` ⇒ không còn `/ : ?`.
- [x] **Step 2: Chạy** `cd app && flutter test test/ui/chat/chat_file_opener_test.dart` ⇒ FAIL.
- [x] **Step 3: Cài đặt** — tải vào `<path>.part` rồi `rename` khi xong (để cache không nhận tệp dở).
- [x] **Step 4: Chạy lại** ⇒ PASS; `flutter analyze` sạch.
- [x] **Step 5: Commit** `feat(chat): tải tệp vào cache rồi mở bằng trình xem của máy (GĐ42)`

### Task 6: Nối vào phòng chat + màn Ảnh·Tệp·Link (TPE_APP)

**Files:**
- Modify: `app/lib/ui/chat/room/chat_room_page.dart:863` (`_openFile`), `:956` (màn tài nguyên), `:2703`
- Modify: `app/lib/ui/chat/widget/message_bubble.dart:657` (ô tệp: thêm tham số `double? fileProgress` theo `url` ⇒ vòng tiến độ thay icon), `app/lib/ui/chat/room/resources_page.dart:457` (cùng hành vi)
- Test: `app/test/ui/chat/message_bubble_file_progress_test.dart`

**Interfaces:**
- Consumes: `ChatFileOpener.open`, `ChatFileOpenOutcome` (Task 5)
- Produces: state trang `Map<String, double> _fileProgress` + `Map<String, CancelToken> _fileCancel` (khoá = `file.url`); `MessageBubble({..., Map<String, double>? fileProgress})`

- [x] **Step 1: Test widget hỏng** — `MessageBubble` với `fileProgress: {url: 0.4}` ⇒ có `CircularProgressIndicator` value 0.4 trong ô tệp; không có ⇒ hiện icon loại tệp như cũ.
- [x] **Step 2: Cài đặt** — `_openFile`: đang tải ⇒ huỷ (bấm lần 2); không thì `open()` với `onProgress` cập nhật map (throttle ≥ 1 % mới `setState`); kết quả `failed` ⇒ `AppToast.error('Không mở được tệp')`; `noApp` ⇒ `AppToast.error('Máy chưa có ứng dụng đọc loại tệp này')` + mở share sheet `share_plus` với tệp đã tải. Ảnh giữ `_openViewer`. Giữ kiểm `isOpenableFileUri`.
- [x] **Step 3: Chạy** `flutter test test/ui/chat` + `flutter analyze` ⇒ PASS, sạch.
- [x] **Step 4: Kiểm trên máy ảo** (phiên chính, không giao subagent): iPhone (tpeLocal) mở PDF + docx + xlsx ⇒ QuickLook trong app, mở lại lần 2 không thấy vòng tải; Android mở PDF ⇒ chọn ứng dụng; tệp lạ ⇒ toast + share. Chụp màn hình vào scratchpad.
- [x] **Step 5: Commit** `feat(chat): app bấm tệp là xem ngay, có vòng tiến độ (GĐ42)`

### Task 7: Đo tải trên dev trước khi lên TPE (cần user cho phép deploy riêng)

- [ ] **Step 1:** Sau khi user cho deploy dev: gửi 1 PDF ~25 MB vào nhóm thử, mở xem trên web dev; đo thời gian tới byte đầu + tổng thời gian; theo dõi RAM PHP-FPM (`ps`) trong lúc tải — không tăng theo dung lượng tệp.
- [ ] **Step 2:** Ghi số đo vào `design.md` mục 5.4 điểm 3; số xấu (byte đầu > 3s hoặc RAM tăng ~25 MB) ⇒ báo user trước khi deploy TPE.

---

### Checkpoint — 25/11/2026 — ĐÃ DEPLOY TPE
ĐÃ DEPLOY prod TPE 25/11 (api `b6778a999` · client `ec8b98ba5`), không migration, site 200; route mới: preview-url không token 401, raw không chữ ký 403. Task 7 (đo tệp 25 MB trên dev) user bỏ qua, đi thẳng TPE ⇒ theo dõi tải trên prod. App develop `bd71541` CHƯA build store.

### Checkpoint — 25/11/2026 (wrap up)
Vừa hoàn thành: GĐ42 Task 1–6 + 3b + soát tổng + đợt sửa; ĐÃ PUSH origin/gop_db (api b6778a999 · client ec8b98ba5, fast-forward) + TPE_APP origin/develop bd71541 (kéo theo GĐ41).
Đang làm dở: —
Bước tiếp theo: Task 7 — hỏi user deploy dev (skill deploy-hrm), thử tệp 25 MB đo thời gian/RAM PHP; rồi deploy TPE; build store app sau.
Blocked: chờ user cho deploy dev.

### Checkpoint — 25/11/2026 (rạng sáng)
Vừa hoàn thành: Task 1–6 + 3b + soát tổng cả nhánh + 1 đợt sửa (8 điểm) đã soát lại đạt. Task 7 CHƯA làm (cần user cho deploy dev).
Commit cuối: hrm-api `b6778a999` · hrm-client `ec8b98ba5` · TPE_APP `bd71541` (chưa push, chưa merge). e2e `HRM/e2e/tests/assign/chat-xem-tep.spec.ts` 11/11.
e2e chat cũ: chat-panel-phai 6/6; chat-core chập chờn ca "Đóng nhóm" (pane còn "Đang tải tin nhắn…" lúc hết 5s — server local chậm; server gốc 8/8); chat-drawer N7 hỏng y hệt trên server gốc ⇒ không do GĐ42.
Còn mở (minor, cần máy thật): màn hẹp web nháy tab trên điện thoại thật; share sheet iPad (chưa thử iPad); việc sau: gộp MeetingFileActions dùng ChatFileOpener.
Bước tiếp theo: user thử lại → cho merge gop_db / push develop app → Task 7 (deploy dev, đo tệp 25 MB) → deploy TPE.
Server thử đang bật: API :8050 + Nuxt :3050 (worktree wt-xem-nhanh-tep) + flutter run máy ảo iPhone 18 Pro — tắt theo PID khi xong.

### Checkpoint — 24/11/2026 (tối)
Vừa hoàn thành: Task 1–3 + 3b (nút Xem / Tải về, tải tên gốc) + 5–6, mỗi task có review + fix round; user thử web + app máy ảo ⇒ "Chốt".
Commit: hrm-api `gop_db-chat-xem-nhanh-tep` da198de1b..a42ab17a0 · hrm-client `gop_db-chat-xem-nhanh-tep` 0c0046f65..61284333a · TPE_APP `feature/chat-xem-nhanh-tep` b09d8d8..40f961b (worktree wt-xem-nhanh-tep / wt-tpe-app-xem-tep). Chưa push.
Đang làm dở: Task 4 e2e (`HRM/e2e/tests/assign/chat-xem-tep.spec.ts`, chạy trên :3050/:8050).
Bước tiếp theo: soát tổng cả nhánh → Task 7 (hỏi user deploy dev).
Sổ theo dõi SDD: wt-xem-nhanh-tep/hrm-api/.superpowers/sdd/plan-gd42-xem-nhanh-tep/progress.md
Blocked: —
