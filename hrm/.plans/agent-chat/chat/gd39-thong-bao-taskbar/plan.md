# GĐ39 — Thông báo tin nhắn thấy rõ trên máy tính · Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development (khuyên) hoặc superpowers:executing-plans. Bước dùng checkbox `- [ ]`.
> ⚠️ **CHƯA ĐƯỢC PHÉP CODE.** User duyệt design 22/11 ≠ lệnh code. Trước Task 1 phải hỏi riêng: repo `hrm-client` · nhánh · danh sách file dưới đây — chờ câu "làm".

**Goal:** NV đang làm ở app khác vẫn thấy tin chat (thông báo Windows/macOS có avatar + nút Trả lời/Đã đọc), tin 1–1/@mình nằm lại, và HRM cài được thành app có số hội thoại chưa đọc trên taskbar.

**Architecture:** Chỉ FE hrm-client. `chatNotifier.js` quyết định khi nào báo + dựng tuỳ chọn thông báo (thuần); thông báo hệ điều hành đi qua 1 service worker gốc `/sw.js` (có `actions`), SW không gọi API mà `postMessage` về trang để trang dùng action Vuex sẵn có. PWA = `manifest.webmanifest` + `sw.js` (không cache) + `navigator.setAppBadge(chatUnread)`.

**Tech Stack:** Nuxt 2.14 SPA (Vue 2, Vuex), Web Notification API, Service Worker API, Badging API, Playwright (e2e ở `HRM/e2e`, Node 20).

**Spec:** `HRM/.plans/agent-chat/chat/gd39-thong-bao-taskbar/design.md` (mục 4, 5, 8, 9) · nghiên cứu `../app-desktop/nghien-cuu.md`.

## Global Constraints
- Không BE, không migration, không thêm API/socket/push.
- Số trên biểu tượng taskbar = `this.$store.state.chat.unread` (số hội thoại chưa đọc), KHÔNG cộng chuông.
- Luật lọc `shouldNotifyChat` giữ nguyên (tin mình, tin hệ thống, thu hồi, đang mở đúng hội thoại, tắt thông báo trừ khi bị @); `notificationMuted` của store vẫn chặn hết.
- `requireInteraction: true` CHỈ cho tin 1–1 (`conversation.type === 'direct'`) và tin có `me` trong `mention_ids`; `mention_all` KHÔNG.
- Nút thông báo: `actions = [{action:'reply', title:'Trả lời'}, {action:'read', title:'Đã đọc'}]`.
- SW KHÔNG cache tài nguyên (không `fetch` handler cache), không đọc JWT.
- Manifest: `name`/`short_name` từ `process.env.TITLE`, `start_url: '/assign/messages'`, `display: 'standalone'`, icon PNG 192 + 512.
- UI mới theo CLAUDE.md HRM: `V2BaseButton`, chữ mô tả xám `#6b7280` (không `.text-muted`, không đỏ), nút cùng cụm `mr-2 mb-2`.
- Mở hội thoại dùng `openChatConversation(id)` có sẵn ở `components/BasicSubsystem.vue:490` (trang chat ⇒ `/assign/messages?c=<id>`, trang khác ⇒ ngăn trượt).
- Đánh dấu đọc dùng action có sẵn `chat/markRead` (`store/chat.js:254`, `POST chat/conversations/{id}/read`).

## Review Focus
1. Mở 2 tab HRM (hoặc tab + app PWA) ⇒ 1 tin chỉ 1 thông báo hệ điều hành và 1 tiếng → Task 2 ca "2 tab".
2. Bấm "Đã đọc" khi trang HRM đang mở ở ngăn trượt/trang khác ⇒ số chưa đọc + badge giảm, không mở cửa sổ → Task 4 ca "read".
3. Trình duyệt không có SW / đăng ký SW lỗi ⇒ vẫn ra thông báo `new Notification` không nút như cũ → Task 3 ca "fallback".
4. Deploy bản web mới ⇒ app PWA nạp bản mới (SW không giữ cache cũ) → Task 3 ca "không cache".
5. NV đang nhìn trang HRM (visible + focus) ⇒ chỉ toast trong trang, không bắn thêm thông báo hệ điều hành → Task 1 ca "đang nhìn".

## File Structure
| File | Việc |
|---|---|
| `utils/chat/chatNotifier.js` (sửa) | luật khi nào dùng thông báo hệ điều hành (`hasFocus`); `chatNotifyOptions()` thuần; gửi qua SW hoặc lùi `new Notification`; khoá 1-tab cho âm thanh + thông báo |
| `static/sw.js` (mới) | `notificationclick` ⇒ focus/open + `postMessage`; không cache |
| `plugins/chat-sw.js` (mới, client) | đăng ký `/sw.js`; nghe `message` từ SW ⇒ `$nuxt` mở hội thoại / `chat/markRead` |
| `utils/pwaInstall.js` (mới) | bắt `beforeinstallprompt`, `canInstall()`, `promptInstall()`, `isStandalone()` |
| `utils/appBadge.js` (mới) | `setUnreadBadge(n)` an toàn khi không hỗ trợ |
| `components/BasicSubsystem.vue` (sửa) | watcher `chatUnread` ⇒ `setUnreadBadge`; nhận sự kiện mở hội thoại + focus ô soạn |
| `components/chat/ConversationList.vue` (sửa) | dải nhắc bật thông báo (default/denied) + nút "Cài HRM thành ứng dụng" trong menu thông báo |
| `static/manifest.webmanifest` sinh lúc build, `static/icons/app-192.png`, `app-512.png` (mới) | PWA |
| `nuxt.config.js` (sửa) | `link rel=manifest`, `meta theme-color`, đăng ký plugin `chat-sw.js` |
| `HRM/e2e/tests/assign/chat-thong-bao-taskbar.spec.ts` (mới) | e2e GĐ39 |

---

### Task 1: Luật báo + tuỳ chọn thông báo (thuần)

**Files:** Modify `utils/chat/chatNotifier.js` · Test `HRM/e2e/tests/assign/chat-thong-bao-taskbar.spec.ts`

**Interfaces — Produces:**
- `export function useSystemNotification({ visible: boolean, focused: boolean }): boolean` — `true` khi `!visible || !focused`.
- `export function chatNotifyOptions(packet, me, count = 1): { title, body, tag, icon, requireInteraction, renotify, data: { conversationId, messageId }, actions }` — `title/body` từ `chatNotifyText`; `tag = 'chat_' + conversationId`; `renotify: true`; `icon` = avatar người gửi nếu có URL tuyệt đối, ngược lại `'/icons/app-192.png'`; `actions` như Global Constraints.

- [ ] **Step 0: Xác định trường avatar** — đọc payload `message.created` (hrm-api `Modules/Assign/Listeners/Chat/PublishChatActivity.php` + nơi dựng `message.sender`); ghi tên trường vào checkpoint. Không có trường avatar trong gói ⇒ dùng logo (KHÔNG sửa BE trong GĐ39, ghi "ngoài luồng").
- [ ] **Step 1: Viết ca e2e đỏ** `T1. tab đang nhìn ⇒ toast; cửa sổ mất focus ⇒ thông báo hệ điều hành có requireInteraction đúng loại tin` — addInitScript thay `Notification` + `navigator.serviceWorker` bằng bản đếm (khuôn `chat-thong-bao-emoji.spec.ts:54-69`), giả `document.hasFocus = () => false` cho lượt 2. Khẳng định: lượt visible+focus ⇒ 0 thông báo, có `[data-testid=chat-toast]`; lượt mất focus + tin 1–1 ⇒ 1 thông báo `requireInteraction === true`, `actions.length === 2`, `tag === 'chat_<id>'`; tin nhóm thường ⇒ `requireInteraction === false`; tin nhóm @mình ⇒ `true`; tin `@all` ⇒ `false`.
- [ ] **Step 2:** Chạy `cd HRM/e2e && PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH" npx playwright test chat-thong-bao-taskbar -g T1` ⇒ FAIL.
- [ ] **Step 3:** Thêm 2 hàm trên; `notifyChatPacket` dùng `useSystemNotification({visible, focused: document.hasFocus()})` thay cho `if (visible)`. Toast chỉ khi KHÔNG dùng thông báo hệ điều hành.
- [ ] **Step 4:** Chạy lại T1 ⇒ PASS; chạy lại `chat-thong-bao-emoji` (E4, E5) ⇒ PASS (E5 "tab ẩn ⇒ thông báo trình duyệt" vẫn đúng).
- [ ] **Step 5:** Commit `feat(chat): thông báo hệ điều hành khi cửa sổ không focus + tin 1–1/@ nằm lại (GĐ39)`.

### Task 2: Chống trùng nhiều tab

**Files:** Modify `utils/chat/chatNotifier.js` · Test cùng spec

**Interfaces — Produces:** `export function claimOnce(key: string, ttlMs = 5000): boolean` — ghi `localStorage['chat_notify_claim_' + key] = Date.now()` nếu chưa có bản còn hạn; trả `true` cho tab giành được. Lỗi `localStorage` ⇒ `true`.

- [ ] **Step 1:** Ca đỏ `T2. 2 tab cùng tài khoản nhận 1 tin ⇒ tổng 1 tiếng + 1 thông báo hệ điều hành` (2 page cùng context, đếm Audio.play + Notification qua `window.__counts`).
- [ ] **Step 2:** Chạy ⇒ FAIL (2 + 2).
- [ ] **Step 3:** `notifyChatPacket`: tab đang nhìn (visible+focus) luôn được toast của mình; tiếng + thông báo hệ điều hành chỉ khi `claimOnce('msg_' + message.id)`. Tab đang nhìn giành trước (gọi `claimOnce` ngay, các tab nền trễ 300ms rồi mới giành).
- [ ] **Step 4:** Chạy T1, T2 ⇒ PASS.
- [ ] **Step 5:** Commit.

### Task 3: Service worker + gửi thông báo qua SW (có fallback)

**Files:** Create `static/sw.js`, `plugins/chat-sw.js` · Modify `nuxt.config.js` (plugins: `{ src: '~/plugins/chat-sw.js', mode: 'client' }`), `utils/chat/chatNotifier.js` · Test cùng spec

**Interfaces:**
- Produces `plugins/chat-sw.js`: `window.__chatSwReady: Promise<ServiceWorkerRegistration|null>` (null khi không hỗ trợ/lỗi). Đăng ký `navigator.serviceWorker.register('/sw.js', { scope: '/' })`. Trước khi đăng ký: gỡ đăng ký cũ có `scriptURL` chứa `firebase-messaging-sw.js` (plugin FCM đang tắt) — ghi rõ lý do trong comment.
- `static/sw.js`: `install` ⇒ `skipWaiting()`; `activate` ⇒ `clients.claim()`; KHÔNG có `fetch` handler.
- `chatNotifier.showDesktop`: `reg = await window.__chatSwReady`; có ⇒ `reg.showNotification(title, opts)`; không ⇒ `new Notification(title, opts không actions)` + `onclick` cũ.

- [ ] **Step 1:** Ca đỏ `T3a. có SW ⇒ showNotification được gọi kèm actions` (giả `__chatSwReady` resolve registration giả đếm lời gọi) và `T3b. fallback: __chatSwReady = null ⇒ new Notification, không actions, bấm ⇒ mở hội thoại`. Ca `T3c. sw.js không cache`: `request.get('/sw.js')` ⇒ nội dung không chứa `addEventListener('fetch'` và `caches.`.
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Làm như Interfaces.
- [ ] **Step 4:** Chạy T1–T3 ⇒ PASS. Thử tay trên Chrome thật :3080: DevTools › Application › Service workers có `/sw.js` activated, không còn `firebase-messaging-sw.js`.
- [ ] **Step 5:** Commit.

### Task 4: Bấm thông báo / nút Trả lời / Đã đọc

**Files:** Modify `static/sw.js`, `plugins/chat-sw.js`, `components/BasicSubsystem.vue`, (nếu cần) `components/chat/ChatComposer.vue` · Test cùng spec

**Interfaces:**
- SW `notificationclick`: `event.notification.close()`; `const { conversationId } = event.notification.data`; `action === 'read'` ⇒ `postMessage({ type: 'chat-read', conversationId })` tới 1 client cùng origin (ưu tiên client `focused`/`visible`), không focus; còn lại ⇒ client có sẵn: `focus()` + `postMessage({ type: 'chat-open', conversationId, focusComposer: action === 'reply' })`; không có client ⇒ `clients.openWindow('/assign/messages?c=' + conversationId)`.
- `plugins/chat-sw.js` nghe `navigator.serviceWorker` `message` ⇒ `window.$nuxt.$root.$emit('chat-sw-message', data)`.
- `BasicSubsystem.vue` nghe `chat-sw-message`: `chat-open` ⇒ `openChatConversation(id)` rồi (nếu `focusComposer`) `$root.$emit('chat-focus-composer', id)`; `chat-read` ⇒ `$store.dispatch('chat/markRead', id)` + đóng thông báo cùng tag (`reg.getNotifications({tag:'chat_'+id})` ⇒ `close()`).
- `ChatComposer` nghe `chat-focus-composer` (id khớp hội thoại đang mở) ⇒ `this.focus()` (hàm có sẵn dòng ~355).

- [ ] **Step 1:** Ca đỏ (giả lập bằng `page.evaluate(() => $nuxt.$root.$emit('chat-sw-message', …))` vì headless không bấm được thông báo thật): `T4a. chat-open + focusComposer ⇒ đang ở trang khác: ngăn trượt mở đúng hội thoại, con trỏ ở ô soạn`; `T4b. chat-read ⇒ POST chat/conversations/<id>/read 1 lần, số chưa đọc topbar giảm 1, không đổi trang`.
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Làm như Interfaces.
- [ ] **Step 4:** Chạy T1–T4 ⇒ PASS.
- [ ] **Step 5:** Commit.

### Task 5: PWA — manifest, icon, số trên taskbar, nút cài

**Files:** Create `utils/pwaInstall.js`, `utils/appBadge.js`, `static/icons/app-192.png`, `static/icons/app-512.png`, script sinh manifest (trong `nuxt.config.js` hook `build:before` ghi `static/manifest.webmanifest` từ `process.env.TITLE`) · Modify `nuxt.config.js` (head `link rel=manifest`, `meta theme-color #1abc9c`), `components/BasicSubsystem.vue`, `components/chat/ConversationList.vue` · Test cùng spec

**Interfaces — Produces:**
- `utils/appBadge.js`: `export function setUnreadBadge(n: number): void` — `n>0 ? navigator.setAppBadge(n) : navigator.clearAppBadge()`; không hỗ trợ ⇒ im; nuốt lỗi promise.
- `utils/pwaInstall.js`: `initPwaInstall(): void` (gọi 1 lần ở plugin `chat-sw.js`), `canInstall(): boolean`, `promptInstall(): Promise<'accepted'|'dismissed'|'unavailable'>`, `isStandalone(): boolean` (`matchMedia('(display-mode: standalone)')`), sự kiện `window` `'pwa-install-change'` khi trạng thái đổi.
- Icon: từ `TPE_APP/app/assets/images/tanphat_soft_logo.jpg` xuất PNG 192/512 nền trắng (cổng khác thay file sau — ghi checkpoint).

- [ ] **Step 1:** Ca đỏ `T5a. /manifest.webmanifest trả 200, name = TITLE, start_url = /assign/messages, display = standalone, 2 icon tải được 200`; `T5b. setAppBadge được gọi đúng chatUnread và clearAppBadge khi về 0` (giả `navigator.setAppBadge` đếm); `T5c. canInstall=false ⇒ không có nút cài; bắn beforeinstallprompt giả ⇒ menu thông báo có "Cài HRM thành ứng dụng", bấm ⇒ prompt() được gọi`.
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Làm như Interfaces; watcher `chatUnread` (immediate) ở `BasicSubsystem.vue` gọi `setUnreadBadge`, cùng chỗ với `head()` tiêu đề tab.
- [ ] **Step 4:** Chạy T1–T5 ⇒ PASS.
- [ ] **Step 5:** Commit.

### Task 6: Dải nhắc bật thông báo

**Files:** Modify `components/chat/ConversationList.vue` · Test cùng spec

**Interfaces:** dùng `chatNotifySettings.permission()/requestPermission()` có sẵn; `canInstall/promptInstall` của Task 5. Ẩn dải: `localStorage['chat_notify_banner_hidden_at']`, nhắc lại sau 7 ngày.

- [ ] **Step 1:** Ca đỏ `T6. permission=default ⇒ dải "Bật thông báo để không bỏ lỡ tin nhắn" + V2BaseButton "Bật thông báo" (bấm ⇒ requestPermission, granted ⇒ dải biến mất); denied ⇒ dải hướng dẫn mở quyền (ổ khoá thanh địa chỉ + Windows Settings › Notifications / macOS chọn kiểu "Cảnh báo"); granted ⇒ không có dải; bấm ẩn ⇒ tải lại không hiện, đặt mốc ẩn lùi 8 ngày ⇒ hiện lại`. Đo: chữ mô tả `getComputedStyle().color` = `rgb(107, 114, 128)`, 2 nút cách nhau 12px.
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Làm dải trên đầu cột danh sách hội thoại (dưới ô tìm); có nút "Cài HRM thành ứng dụng" cạnh nút Bật khi `canInstall()`.
- [ ] **Step 4:** Chạy T1–T6 ⇒ PASS; chạy lại TOÀN BỘ bộ chat (`chat-*.spec.ts`) + `agent-chat`, `agent-chat-pin` ⇒ đọc dòng tổng kết (serial: "did not run" ≠ passed).
- [ ] **Step 5:** Commit.

### Task 7: Kiểm tay trên máy thật + tài liệu

- [x] Playwright MCP đo DOM dải nhắc + nút cài ở 1366px và ngăn trượt (không tràn, không đè). — 22/11 đo trên :3080 (NV 13):
  - `default`, trang /assign/messages: dải 295×159 trong cột 320 (phải 365 < 378), không tràn ngang (dải/cột/trang), không đè phần dưới (dưới bắt đầu 322 > đáy 314), chữ mô tả rgb(107,114,128), nút "Bật thông báo" 119×32 + nút × 28×28.
  - `default`, ngăn trượt (từ /human/banks): cùng số đo, dải ở y 199, không đè mục ĐÃ GHIM.
  - `denied` (giả Notification.permission): cao 223, chỉ còn nút ×, hướng dẫn ổ khoá + Windows Settings + macOS "Cảnh báo", không tràn/không đè.
  - Bấm × ⇒ tải lại trang dải không hiện (`chat_notify_banner_hidden_at` ghi đúng).
  - `/manifest.webmanifest` 200 `application/manifest+json` no-cache (name "HRM" vì local không có TITLE) · `/sw.js` 200 · `/icons/app-512.png` 200.
  - Nút "Cài HRM thành ứng dụng" KHÔNG đo được headless (Chrome không bắn `beforeinstallprompt`) ⇒ thử tay.
- [x] Hướng dẫn user thử tay (mục "Thử tay" dưới) (headless không làm được): Chrome + Edge Windows — cài app, ghim taskbar, số trên biểu tượng, thông báo khi làm ở Excel, tin 1–1 nằm lại, 2 nút Trả lời/Đã đọc, dòng đầu thông báo là tên app hay "Google Chrome" (design mục 8 — CHƯA kiểm); macOS — nút gom vào "Tuỳ chọn".
- [x] Ghi kết quả + checkpoint cuối file này; cập nhật README §bản đồ.


#### Thử tay (headless không làm được) — Chrome VÀ Edge trên Windows, Chrome trên macOS
1. Mở HRM ⇒ Tin nhắn ⇒ dải "Bật thông báo…" ⇒ bấm **Bật thông báo** ⇒ Cho phép.
2. Menu ⋮ danh sách hội thoại ⇒ **Cài HRM thành ứng dụng** (hoặc biểu tượng cài trên thanh địa chỉ) ⇒ app mở cửa sổ riêng ⇒ chuột phải biểu tượng taskbar ⇒ Ghim.
3. Nhờ người khác nhắn 1–1 khi đang làm ở Excel (cửa sổ HRM KHÔNG bị thu nhỏ, chỉ nằm sau):
   - có thông báo Windows góc phải dưới, ảnh = avatar người gửi, **nằm lại** tới khi bấm/đóng;
   - biểu tượng HRM trên taskbar có **số** = số HỘI THOẠI có tin chưa đọc (KHÔNG phải số tin: 1 người nhắn 10 tin vẫn là 1; user xác nhận giữ cách này 23/11);
   - dòng đầu thông báo ghi **tên app** hay **"Google Chrome"/"Microsoft Edge"**? (chưa biết — ghi lại).
4. Tin nhóm thường ⇒ thông báo tự tắt sau vài giây; tin nhóm @mình ⇒ nằm lại.
5. Bấm **Đã đọc** ⇒ cửa sổ HRM KHÔNG bật lên, số trên taskbar giảm 1. Bấm **Trả lời** ⇒ HRM bật lên đúng hội thoại, con trỏ ở ô soạn.
6. Mở thêm 1 tab HRM ⇒ 1 tin chỉ 1 thông báo + 1 tiếng.
7. macOS: user thử 23/11 thấy 3 nút hiện thẳng trên thông báo (KHÔNG gom vào ô chọn "Options" như dự đoán) — do macOS quyết theo kiểu thông báo/phiên bản, web không chỉnh được; muốn thông báo nằm lại chọn kiểu "Cảnh báo/Alerts" trong System Settings › Notifications.
8. Deploy: kiểm prod có `TITLE` (tên app) và nginx chuyển `/manifest.webmanifest` + `/sw.js` vào Nuxt.

---

### Checkpoint — 22/11/2026
Vừa hoàn thành: design GĐ39 user duyệt; viết plan 7 task.
Đang làm dở: —
Bước tiếp theo: hỏi user cho phép code (repo hrm-client · nhánh mới từ origin/gop_db · file ở bảng File Structure · không BE/migration) + chọn cách chạy (subagent / tự làm).
Blocked: chờ user cho phép.

### Checkpoint — 22/11/2026 (tối)
Vừa hoàn thành: Task 1–7 code + review từng task (nhánh hrm-client `gop_db-chat-thong-bao-taskbar`, 30497ca79..85484e0bf, chưa push). Task 7 đo DOM xong.
Đang làm dở: review toàn nhánh.
Bước tiếp theo: xử lý kết quả review toàn nhánh (đề nghị sửa: xoá số taskbar khi đăng xuất) ⇒ user thử tay theo mục "Thử tay" ⇒ user báo merge.
Blocked: thử tay trên Windows (cần máy user).
Ngoài luồng (chưa sửa): e2e chat-thong-bao-emoji E4 kỳ vọng sai (base+1); chat-drawer N7 chập chờn có sẵn (đỏ cả trên bản không có dải nhắc).

### Checkpoint — 22/11/2026 (khuya)
Vừa hoàn thành: review toàn nhánh (opus) ⇒ sửa 1 Important + 2 minor ở commit 35cc13332 (xoá số taskbar + đóng thông báo chat khi đăng xuất / hết phiên; "Đã đọc" khi hết cửa sổ thì mở trang; ảnh thông báo chỉ nhận https/cùng origin). e2e chat-thong-bao-taskbar 17/17. Nhánh 30497ca79..35cc13332 (9 commit), CHƯA push.
Đang làm dở: —
Bước tiếp theo: user chọn có sửa minor còn lại không (đóng thông báo cả khi chỉ đổi layout) ⇒ user thử tay theo mục "Thử tay" ⇒ user báo merge/deploy.
Blocked: thử tay Windows/macOS cần máy user.
Ngoài luồng (chưa sửa): emoji E4 kỳ vọng sai; emoji E2 timeout khi chạy cả file; drawer N7 chập chờn có sẵn; socket BasicSubsystem không disconnect khi huỷ (nghi, chưa kiểm).
Deploy: kiểm nginx prod chuyển /sw.js + /manifest.webmanifest vào Nuxt (curl -I phải 200) + .env từng cổng có TITLE.

### Checkpoint — 22/11/2026 (chốt)
Vừa hoàn thành: user chọn sửa nốt minor — chỉ xoá số taskbar + thông báo chat khi đã đăng xuất, không xoá khi đổi layout (be25a38ff; e2e T7d đỏ trước / xanh sau; chat-thong-bao-taskbar 18/18). Nhánh 30497ca79..be25a38ff (10 commit), CHƯA push. Đã tắt :3080/:8080/:8895.
Bước tiếp theo: user thử tay theo mục "Thử tay" ⇒ user báo push/merge/deploy (nhớ checklist deploy ở checkpoint trên).

### Checkpoint — 22/11/2026 (merge)
ĐÃ MERGE + PUSH hrm-client origin/gop_db 2fcd5c5a5 (merge --no-ff trên origin/gop_db d3dc98ba6, không xung đột, 0 file trùng). CHƯA deploy.
Bước tiếp theo: deploy (kiểm nginx /sw.js + /manifest.webmanifest, TITLE) ⇒ user thử tay.

### Checkpoint — 22/11/2026 (prod)
ĐÃ DEPLOY TPE: phiên "Giao việc theo đơn vị" chạy build_tpe.sh kéo luôn 2fcd5c5a5. Kiểm từ ngoài: https://hrm.eteksofts.com /sw.js 200 application/javascript · /manifest.webmanifest 200 application/manifest+json · /icons/app-192.png 200 · trang có <link rel=manifest>. Tên app trong manifest = "HRM" ⇒ process.env.TITLE rỗng lúc chạy (chưa kiểm .env prod — cần ssh).
Bước tiếp theo: user thử tay trên prod theo mục "Thử tay"; quyết tên app (thêm TITLE vào .env prod hoặc để "HRM").

### Checkpoint — 22/11/2026 (tên app prod)
User chọn tên app ETEKSOFTS: prod /var/www/tpe/hrm-client/.env thêm `TITLE=ETEKSOFTS` (bản sao .env.bak_truoc_title_20261122) + `sudo /etc/init.d/hrm-client-tpe restart` ⇒ site 200, manifest name/short_name = ETEKSOFTS, /sw.js 200. Tiêu đề tab mặc định (head.title) đổi theo ở lần build TPE kế tiếp.
Bước tiếp theo: user thử tay trên prod theo mục "Thử tay".

### Checkpoint — 23/11/2026
User thử macOS trên prod: số hiện trên biểu tượng app ✅ nhưng user báo "số chưa đúng" (CHƯA rõ hiện mấy / mong mấy — chờ user); thông báo hiện 3 nút thẳng (macOS quyết, ghi lại); logo app sai ⇒ user chọn PA1: thay static/icons/app-192/512 bằng logo ETEK SOFTS (master-settings category=logo, S3 etek-softs-logopng-1795401087-my90.png 1254×1254) — nhánh hrm-client gop_db-chat-logo-app 43b2bdee3 (từ origin/gop_db 2fcd5c5a5), CHƯA push. Lưu ý: cổng khác dùng chung code cũng ra logo ETEK SOFTS.
Bước tiếp theo: user cho merge + push + build_tpe; hỏi user số badge hiện/mong.

### Checkpoint — 23/11/2026 (logo)
ĐÃ PUSH hrm-client origin/gop_db 43b2bdee3 (fast-forward từ 2fcd5c5a5) — logo app ETEK SOFTS. CHƯA deploy (user dặn chưa deploy). Prod client vẫn 2fcd5c5a5.
Bước tiếp theo: user báo deploy TPE; hỏi user số badge hiện/mong.

### Checkpoint — 23/11/2026 (badge)
User báo "nhiều tin chỉ hiện 1" ⇒ đúng thiết kế (đếm hội thoại); user chốt GIỮ đếm theo hội thoại. Không sửa.

### Checkpoint — 23/11/2026 (logo prod)
User tự deploy: prod https://hrm.eteksofts.com/icons/app-192.png trùng shasum file 43b2bdee3 ⇒ logo ETEK SOFTS ĐÃ LÊN PROD TPE. Đang làm: HDSD cài app bằng hình ảnh (PDF) — Claude chụp phần trong HRM qua Claude in Chrome, user chụp phần trình duyệt/hệ điều hành theo danh sách 10 ảnh.

- 23/11 HDSD cài app: đã chụp 2 ảnh trong HRM + 6 ảnh nút (hdsd_app_shots/, KHÔNG commit, tạm ép notifyPermission=default + giả beforeinstallprompt chỉ để chụp). Chờ user chụp 11 ảnh trình duyệt/hệ điều hành vào ~/Desktop/hdsd-app/ (danh sách DANH-SACH-ANH-CAN-CHUP.txt).

- 23/11 HDSD cài app (PDF) XONG bản 1.0: "HDSD_Cai dat ung dung ETEKSOFTS.pdf" (9 trang, 18 hình: 2 ảnh thật trong HRM + 16 hình minh hoạ HTML, user chọn minh hoạ). Dựng lại: python3 gen_hdsd_app.py (ảnh thật đặt ~/Desktop/hdsd-app/<số>-<mac|win>.png sẽ tự thay hình minh hoạ). Mock ở hdsd_mocks.py.

### Checkpoint — 23/11/2026 (wrap up)
Vừa hoàn thành: GĐ39 đã lên prod TPE (client 2fcd5c5a5 + logo ETEK SOFTS 43b2bdee3 theo đợt 4c7d57769; TITLE=ETEKSOFTS trong .env prod). Thử macOS: thông báo + số trên biểu tượng chạy; số = số hội thoại (user chốt giữ); nút thông báo macOS hiện dạng ô chọn "Options" (macOS quyết, web không style được). HDSD cài app PDF 1.0 xong: `HDSD_Cai dat ung dung ETEKSOFTS.pdf` (gen_hdsd_app.py + hdsd_mocks.py; 2 ảnh thật + 16 hình minh hoạ).
Đang làm dở: —
Bước tiếp theo: (1) user thử snippet 1 nút trên macOS ⇒ nếu 1 nút hiện thẳng thì cân nhắc bỏ "Đã đọc" trên macOS (cần hỏi cho phép code); (2) sửa hình minh hoạ thông báo macOS trong PDF thành nút "Tuỳ chọn ▾"; (3) thử tay Windows (Chrome + Edge): dòng đầu thông báo tên app hay "Google Chrome", 2 nút, số trên taskbar; (4) ngoài luồng chưa sửa: e2e emoji E4/E2, drawer N7, socket BasicSubsystem không disconnect khi huỷ.
Blocked: thử Windows cần máy user.

## 25/11 — icon taskbar Windows
Viền trắng: app-192/512 có lề trắng đục ⇒ thêm app-any-192/512 nền trong suốt (cắt sát ô bo góc), manifest trỏ sang; apple-touch-icon giữ ảnh cũ. ĐÃ DEPLOY TPE client 0226823e3. Ô số Windows: Chrome vẽ cứng nền #26252D chữ trắng, không đổi được từ web — giữ nguyên.
