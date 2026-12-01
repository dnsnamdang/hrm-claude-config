# GĐ39 Chat — Thông báo tin nhắn thấy rõ trên máy tính (sửa web + cài HRM thành app)

> 22/11/2026 · @namdangit · Nghiên cứu gốc: `../app-desktop/nghien-cuu.md` (mục 8, 9).
> Trạng thái: THIẾT KẾ — chờ user duyệt. CHƯA đụng source.

## 1. Vì sao
Vướng lớn nhất của chat web: **tin nhắn mới không thấy rõ dưới taskbar** ⇒ NV bỏ lỡ tin. Đã đọc code origin/gop_db (`utils/chat/chatNotifier.js`, `components/chat/ConversationList.vue`, `components/BasicSubsystem.vue`):
- Thông báo Windows chỉ bắn khi `document.visibilityState === 'hidden'`. Tab HRM là tab chính nhưng NV làm ở app khác ⇒ chỉ có toast TRONG trang 6 giây + tiếng.
- Quyền thông báo chỉ được xin khi NV tự bấm "Bật thông báo trình duyệt" trong menu danh sách hội thoại.
- Taskbar không có dấu hiệu gì; "(N)" chỉ ở tiêu đề tab (N = số hội thoại chưa đọc, `chatUnread`).

## 2. Mục tiêu / không làm / thất bại nếu
- **Mục tiêu**: NV đang làm ở app khác vẫn thấy có tin (thông báo Windows); tin quan trọng không tự biến mất; HRM có biểu tượng riêng trên taskbar kèm số hội thoại chưa đọc.
- **Không làm**: Electron / app cài đặt riêng (để sau nếu cần nháy taskbar, chạy nền khi đóng cửa sổ); push khi đã đóng hết cửa sổ HRM; Firefox/Safari; BE (không đổi API, không migration).
- **Thất bại nếu**: NV bị ngập thông báo (mọi tin nhóm đều nằm lì trên màn hình); thông báo/âm thanh trùng 2–3 lần khi mở nhiều tab; app cài xong nạp bản web cũ (cache) sau khi deploy.

## 3. Phương án đã cân nhắc
| | Được | Mất | |
|---|---|---|---|
| Mức 1 — sửa web | Rẻ, NV không cài gì | Taskbar vẫn không có số | **Chọn** |
| Mức 2 — PWA (cài từ Chrome/Edge) | Biểu tượng riêng + số trên taskbar | Cửa sổ app phải mở; Chrome/Edge | **Chọn** |
| Electron | Nháy taskbar, khay, chạy nền | ~2 tuần, bộ cài, ký số | User chọn rồi CHUYỂN sang 1 + 2 (22/11) |

## 4. Quyết định đã chốt (user)
- Làm mức 1 + 2, không Electron (22/11).
- **Số trên biểu tượng taskbar = số hội thoại chat chưa đọc** (cùng nguồn `chatUnread` với "(N)" ở tab và badge chat topbar), KHÔNG cộng chuông (22/11). 23/11 user thử thật thấy nhiều tin chỉ hiện 1 ⇒ chốt lại GIỮ đếm theo hội thoại (không đổi sang số tin).
- **Thêm 2 nút trên thông báo "Trả lời" / "Đã đọc" ngay trong GĐ39** + ảnh thông báo = avatar người gửi / ảnh nhóm (22/11, user chọn PA2 ở mục 8).

## 5. Thiết kế (FE hrm-client; các điểm *đề xuất* do Claude quyết, user chưa phản đối)
**Mức 1 — thông báo**
1. Bắn thông báo Windows khi tab ẩn **hoặc cửa sổ không focus** (`!document.hasFocus()`); đang nhìn trang (visible + focus) thì giữ toast trong trang như cũ. Không đổi luật lọc `shouldNotifyChat` (tin mình, tin hệ thống, hội thoại tắt thông báo trừ @, đang mở đúng hội thoại).
2. *Đề xuất*: tin **1–1** và tin **@mình** ⇒ `requireInteraction: true` (nằm lại tới khi bấm/đóng); tin nhóm thường tự tắt. `@all` coi như tin nhóm thường.
3. Dải nhắc trong màn chat (cột danh sách hội thoại): `permission = default` ⇒ "Bật thông báo để không bỏ lỡ tin nhắn" + nút Bật (gọi đúng `requestPermission` có sẵn), có nút ẩn (nhớ theo trình duyệt, nhắc lại sau 7 ngày — *đề xuất*). `denied` ⇒ hướng dẫn mở quyền ở biểu tượng ổ khoá thanh địa chỉ + kiểm Windows Settings › Notifications (Chrome/Edge bật, Focus Assist tắt).
4. Chống trùng nhiều tab: thông báo Windows đã gộp theo `tag chat_{id}`; âm thanh phải chỉ phát ở 1 tab (khoá ngắn qua `localStorage`/`BroadcastChannel` theo id tin) — *đề xuất*.

**Mức 2 — cài HRM thành app (PWA)**
5. `manifest.webmanifest`: tên theo `process.env.TITLE` của cổng, `start_url` = `/assign/messages`, `display: standalone`, icon PNG 192/512 (TPE dùng logo app mobile `TPE_APP/app/assets/images/tanphat_soft_logo.jpg` — *đề xuất*, cổng khác cần logo riêng).
6. Service worker tối thiểu, **KHÔNG cache** tài nguyên (tránh nạp bản web cũ sau deploy). Lưu ý đã có `static/firebase-messaging-sw.js` (plugin `fcm-push.js` đang tắt) cùng scope gốc ⇒ builder kiểm có đăng ký cũ trên máy NV không và không để 2 SW tranh scope.
7. Số trên biểu tượng: `navigator.setAppBadge(chatUnread)` / `clearAppBadge()` theo đúng watcher đang cập nhật tiêu đề tab.
8. Nút "Cài HRM thành ứng dụng" (bắt `beforeinstallprompt`) đặt trong menu cài đặt thông báo của danh sách hội thoại + trong dải nhắc ở mục 3; đã cài / trình duyệt không hỗ trợ ⇒ ẩn nút.
9. Hành vi app khi cài: cùng trang web, có đủ menu HRM; link ngoài HRM mở trình duyệt (mặc định của PWA).

**Tải (1.000–2.000 người)**: không thêm API, không thêm socket, không thêm push ⇒ không đổi tải BE. App PWA là 1 cửa sổ trình duyệt ⇒ nếu NV mở cả tab web lẫn app thì có 2 kết nối socket (như mở 2 tab hiện nay).

## 6. Phạm vi code dự kiến (chưa được phép làm)
- Repo `hrm-client`, nhánh mới tách `origin/gop_db` (vd `gop_db-chat-thong-bao-taskbar`), worktree `wt-nhom-trao-doi`.
- File: `utils/chat/chatNotifier.js`, `components/chat/ConversationList.vue`, `components/BasicSubsystem.vue`, `nuxt.config.js` (link manifest), `static/` (manifest, icon, sw), có thể 1 util mới `utils/pwaInstall.js`.
- Không BE, không migration.
- Kiểm: unit test `chatNotifier` (luật hasFocus + requireInteraction); Playwright đo: manifest nạp được, `setAppBadge` được gọi đúng số, dải nhắc theo 3 trạng thái quyền; cài PWA + thông báo Windows thật phải thử tay trên máy Windows (headless không cài được).

## 7. Để builder tự quyết
Chữ hiển thị trong dải nhắc, vị trí chính xác nút cài, cách khoá âm thanh 1 tab, kích thước icon phụ.

## 8. Tuỳ chỉnh giao diện thông báo (user hỏi 22/11: thông báo hiện góc trên + tiêu đề "Google Chrome")
Thông báo web là thông báo CỦA HỆ ĐIỀU HÀNH ⇒ chỉ chỉnh được NỘI DUNG, không chỉnh được KHUNG.
- **Chỉnh được**: tiêu đề, nội dung, ảnh nhỏ (`icon` — avatar người gửi / logo nhóm thay cho `/favicon.ico`), gộp theo hội thoại (`tag` + `renotify`), tắt tiếng hệ thống (`silent`), giữ lại (`requireInteraction`), nút bấm (`actions`, tối đa 2 — vd "Trả lời" / "Đánh dấu đã đọc"; chỉ dùng được qua service worker `showNotification`), ảnh lớn (`image`, Windows có, macOS không).
- **KHÔNG chỉnh được**: vị trí (macOS góc phải TRÊN, Windows góc phải DƯỚI — do hệ điều hành), màu, font, bố cục, dòng tên app + tên miền ở đầu.
- **Dòng "Google Chrome"**: cài HRM thành app (mức 2) thì macOS hiện tên + biểu tượng app thay cho Chrome (Chrome 152+ — developer.chrome.com/blog/notification-attribution-macos). Windows: CHƯA kiểm chắc — phải thử trên máy Windows sau khi cài app.
- **macOS lưu ý**: banner tự tắt hay nằm lại do NV chọn kiểu "Biểu ngữ / Cảnh báo" trong System Settings › Notifications; từ Chrome 152 app PWA trên macOS `requireInteraction` KHÔNG còn chắc giữ lại ⇒ hướng dẫn NV Mac chọn kiểu "Cảnh báo".
- **Muốn khung thông báo tự thiết kế hoàn toàn (như Zalo PC)** ⇒ chỉ Electron làm được (cửa sổ nhỏ luôn nằm trên, tự vẽ). Web chỉ vẽ được toast BÊN TRONG trang (đang có).
- *Đề xuất thêm vào GĐ39*: `icon` = avatar người gửi (1–1) / ảnh nhóm; tiêu đề giữ khuôn hiện có; nút "Trả lời"/"Đã đọc" để giai đoạn sau (cần service worker xử lý bấm nút).

## 9. Nút trên thông báo "Trả lời" / "Đã đọc" (chốt 22/11, thiết kế)
- Thông báo dựng bằng `registration.showNotification(...)` của service worker (mục 6) thay cho `new Notification(...)` — bắt buộc để có `actions`. Không có SW (trình duyệt cũ / đăng ký lỗi) ⇒ lùi về `new Notification` không nút như hiện nay.
- `actions`: `reply` "Trả lời" · `read` "Đã đọc". `data`: `{ conversationId, messageId }`.
- SW bắt `notificationclick`:
  - bấm thân thông báo hoặc **Trả lời** ⇒ `clients.matchAll` tìm cửa sổ HRM đang mở ⇒ `focus()` + `postMessage({type:'chat-open', conversationId, focusComposer: action==='reply'})`; không có cửa sổ nào ⇒ `clients.openWindow('/assign/messages?c=<id>')` (*builder kiểm tham số mở hội thoại đang dùng*).
  - **Đã đọc** ⇒ KHÔNG mở cửa sổ; SW `postMessage({type:'chat-read', conversationId})` tới 1 cửa sổ HRM đang mở ⇒ trang gọi action có sẵn `chat/markRead` (`POST chat/conversations/{id}/read`) ⇒ số chưa đọc + badge taskbar tự giảm; đóng các thông báo cùng `tag`. Lý do đi qua trang: JWT nằm ở `localStorage`, SW không đọc được ⇒ không gọi API từ SW. Thông báo chỉ sinh ra khi có trang HRM đang mở nên luôn có cửa sổ nhận.
- "Trả lời" = mở đúng hội thoại + đặt con trỏ vào ô soạn. KHÔNG làm ô gõ trả lời ngay trong thông báo (Chrome desktop chưa hỗ trợ chắc chắn — chưa kiểm).
- Hiển thị: Windows hiện 2 nút dưới thông báo; macOS gom vào nút "Tuỳ chọn/Options" — cần thử tay cả 2.
- Ảnh thông báo (`icon`): avatar người gửi (1–1) / ảnh nhóm, không có ⇒ logo app. URL ảnh phải tải được không cần đăng nhập (*builder kiểm avatar có phải link S3 công khai không*).
- Kiểm: unit test bộ dựng tuỳ chọn thông báo (actions, icon, requireInteraction); Playwright giả lập `postMessage` từ SW ⇒ trang mở đúng hội thoại / gọi đúng API đọc; bấm nút thật thử tay Windows + macOS.
