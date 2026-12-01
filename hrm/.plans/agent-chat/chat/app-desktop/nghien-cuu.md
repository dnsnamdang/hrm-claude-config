# App CHAT bản cài đặt trên máy tính — NGHIÊN CỨU PHƯƠNG ÁN

> 22/11/2026. User: "Nghiên cứu phương án xây dựng app CHAT bản cài đặt lên máy tính". CHƯA chọn phương án, CHƯA thiết kế, CHƯA đụng source.
> Nguyên tắc nền: quy mô 1.000–2.000 người · logic ở BE/API dùng chung · đa nền tảng (README §0).

## 1. Hiện trạng liên quan (đã kiểm code origin/gop_db 22/11)

| Thành phần | Hiện trạng | Ý nghĩa với bản desktop |
|---|---|---|
| Chat web | Nuxt 2 `mode: 'spa'`, màn đầy đủ `pages/assign/messages/index.vue` (ChatShell) + ngăn trượt `ChatDrawer` trên mọi trang; GĐ1–GĐ38 đã có | Gần như toàn bộ tính năng đã nằm ở web ⇒ bọc web là dùng lại 100% |
| Realtime | socket.io 2.x (`server_node`, pm2 `hrm-tpe-socket`), kênh `user_notification_{employees.id}` kind `chat` | Desktop giữ 1 kết nối socket như 1 tab web |
| Thông báo | Web: toast + âm thanh chỉ khi đang mở tab · Mobile: FCM trễ 20 giây nếu chưa đọc (`PushChatMessage`) · `plugins/fcm-push.js` (FCM web) đang TẮT trong nuxt.config | Đóng tab trình duyệt là mất thông báo ⇒ đây là lý do chính cần bản cài đặt |
| Chụp màn hình | GĐ5 dùng `getDisplayMedia` (phải chọn màn hình qua hộp thoại trình duyệt, chưa có phím tắt toàn cục); plan GĐ5 đã ghi "app desktop thay bằng chụp của hệ điều hành" | Desktop chụp thẳng + phím tắt kiểu Zalo |
| Đăng nhập | JWT trong `localStorage` (`access_token`) | Bọc web giữ đăng nhập như trình duyệt, không phải làm lại luồng đăng nhập |
| App mobile | `TPE_APP/app` Flutter, có Chat + Agent (GĐ36–38), CHƯA có thư mục `windows/` `macos/`; dùng `firebase_messaging`, `socket_io_client` 1.0.2 | Muốn bật desktop phải kiểm từng gói (xem PA3) |
| Gọi thoại/video | `chat/goi-thoai-video/de-xuat.md` — đề xuất LiveKit, lưu triển khai sau; GĐ3 có chia sẻ màn hình trên desktop | Bản desktop chọn bây giờ phải chạy được WebRTC + chia sẻ màn hình sau này |

## 2. Bản desktop cần hơn web ở đâu (mục tiêu)

1. **Chạy nền + biểu tượng khay hệ thống** (đóng cửa sổ = ẩn xuống khay, không thoát) ⇒ luôn nhận tin.
2. **Thông báo của hệ điều hành** (Windows Action Center / macOS Notification Center), bấm vào mở đúng hội thoại.
3. **Số chưa đọc trên biểu tượng** (taskbar Windows / Dock macOS), nháy taskbar khi có tin.
4. **Tự chạy khi bật máy**.
5. **Chụp màn hình bằng phím tắt toàn cục** (như Zalo Ctrl+Alt+A) ⇒ đưa vào bộ chỉnh ảnh GĐ5.
6. **Tự cập nhật**, không bắt NV cài lại.
7. Kéo thả tệp, dán ảnh, mở tệp đã tải — web đã có phần lớn.
8. (Sau) gọi thoại/video + chia sẻ màn hình.

## 3. Các phương án

### PA1 — Electron bọc web HRM (KHUYÊN CHỌN)
Vỏ Electron mở thẳng trang chat của cổng (vd `https://<cổng>/assign/messages`), không đóng gói mã web vào app.

- **Ưu**:
  - Dùng lại toàn bộ chat web GĐ1–GĐ38 + Agent; deploy web xong là app desktop có tính năng mới NGAY, không phát hành lại app. Vỏ chỉ cập nhật khi đổi phần desktop (vài lần/năm).
  - Đủ cả 8 mục tiêu ở §2 bằng API có sẵn của Electron: `Tray`, `Notification`, `app.setBadgeCount` / `setOverlayIcon`, `flashFrame`, `setLoginItemSettings`, `globalShortcut` + `desktopCapturer`, `electron-updater`.
  - Chromium đi kèm ⇒ chạy giống hệt Chrome mà e2e Playwright đang kiểm; WebRTC + chia sẻ màn hình đầy đủ trên cả Windows lẫn macOS (quan trọng cho gọi video sau này).
  - Ngôn ngữ JS — đội đang làm Vue/Node, không phải học thêm ngôn ngữ.
- **Nhược**: bộ cài ~90–120 MB, RAM ~200–300 MB/app (như Slack, Teams cũ, Zalo PC cũng là Electron). Mỗi bản Electron phải cập nhật định kỳ để vá bảo mật Chromium.
- **Công sức ước** (chưa tính thiết kế/test): vỏ app 4–6 ngày · sửa web để nói chuyện với vỏ 2–3 ngày · đóng gói + ký + tự cập nhật 2–3 ngày.

### PA2 — Tauri 2 bọc web
Như PA1 nhưng dùng webview sẵn của hệ điều hành (WebView2 trên Windows, WKWebView trên macOS), vỏ viết bằng Rust.

- **Ưu**: bộ cài ~5–15 MB, RAM thấp hơn rõ; có plugin khay, thông báo, tự chạy, phím tắt, tự cập nhật.
- **Nhược**:
  - Webview khác nhau giữa 2 hệ điều hành ⇒ phải kiểm 2 lần; Safari/WKWebView hạn chế `getDisplayMedia`, WebRTC chia sẻ màn hình kém hơn ⇒ rủi ro cho GĐ gọi video.
  - Chụp màn hình toàn cục phải viết Rust / plugin bên thứ ba.
  - Đội chưa dùng Rust ⇒ bảo trì phụ thuộc người biết Rust.
- **Hợp khi**: máy NV yếu / RAM thấp là vấn đề lớn và chỉ dùng Windows.

### PA3 — Flutter desktop từ TPE_APP
Bật target Windows/macOS cho app mobile đang có.

- **Ưu**: một mã nguồn cho mobile + desktop; giao diện "app thật".
- **Nhược**:
  - `firebase_messaging` không hỗ trợ Windows; nhiều gói mobile (camera, file picker, notification…) phải kiểm/thay từng cái.
  - Giao diện mobile 1 cột ⇒ phải dựng lại bố cục 3 cột như web (danh sách · hội thoại · panel phải), tức là làm lại phần lớn UI.
  - Thêm 1 nơi phải làm lại mọi tính năng: hiện mỗi GĐ chat đã phải làm web + app; desktop Flutter lệch tính năng so với web liên tục.
  - Agent, các màn HRM mở từ chat (nhiệm vụ, vấn đề, meeting) trên app mobile chưa đủ như web.
- **Công sức**: lớn nhất (vài tuần) và tăng chi phí mỗi GĐ về sau.

### PA4 — PWA (cài từ trình duyệt Chrome/Edge)
Thêm manifest + service worker cho hrm-client, NV bấm "Cài đặt ứng dụng" trên Chrome/Edge.

- **Ưu**: rẻ nhất (1–3 ngày), không phát hành bộ cài, không cần ký số; có cửa sổ riêng + số trên biểu tượng (Badging API) + Web Push (bật lại `fcm-push.js`).
- **Nhược**: không có khay hệ thống, không chạy nền thật (thông báo đẩy phụ thuộc trình duyệt còn chạy), không có phím tắt chụp toàn cục, Safari/macOS hạn chế; trải nghiệm "chưa giống Zalo PC". Push web lại thêm 1 kênh FCM phải tính tải.
- **Hợp khi**: cần nhanh làm bước đệm trước PA1.

### So sánh nhanh

| Tiêu chí | PA1 Electron | PA2 Tauri | PA3 Flutter | PA4 PWA |
|---|---|---|---|---|
| Dùng lại chat web | 100% | ~100% (kiểm 2 webview) | 0% (dùng lại app mobile) | 100% |
| Tính năng mới tự có sau deploy web | Có | Có | Không | Có |
| Khay + chạy nền + tự khởi động | Có | Có | Có | Không |
| Thông báo hệ điều hành khi đóng cửa sổ | Có | Có | Phải tự làm (không FCM Windows) | Phụ thuộc trình duyệt |
| Phím tắt chụp màn hình | Có sẵn | Viết Rust | Gói bên thứ ba | Không |
| Gọi video + chia sẻ màn hình sau này | Tốt nhất | Rủi ro trên macOS | Được (flutter_webrtc) | Như web |
| Dung lượng / RAM | Lớn | Nhỏ | Vừa | Không thêm |
| Công sức ban đầu | ~2 tuần | ~2–3 tuần | Vài tuần + chi phí mỗi GĐ | 1–3 ngày |

## 4. Thiết kế sơ bộ PA1 (để ước lượng, chưa chốt)

- **Repo riêng** `hrm-desktop` (Electron + electron-builder). Không nằm trong hrm-client.
- **Mở trang nào**: cửa sổ chính = màn chat đầy đủ ở layout gọn (không menu HRM) — cần thêm tham số/layout "chế độ desktop" cho `pages/assign/messages`. Bấm link sang màn HRM khác (nhiệm vụ, meeting…): mở trong cửa sổ phụ của app hoặc mở trình duyệt mặc định (hỏi user).
- **Nhiều cổng** (TPE, toyota, etekgreen…): 1 bộ cài, lần đầu chọn cổng / nhập địa chỉ; hoặc mỗi cổng 1 bộ cài như flavor của TPE_APP. Làm TPE trước (memory chỉ-làm-cổng-TPE-trước).
- **Cầu nối web ↔ vỏ**: preload đưa ra `window.hrmDesktop` chỉ gồm vài hàm (`setBadge(n)`, `notify({title, body, conversationId})`, `captureScreen()`, `openExternal(url)`, `version`). Web kiểm `window.hrmDesktop` có thì dùng, không có thì chạy như hiện nay ⇒ web/trình duyệt không bị ảnh hưởng.
- **Thông báo**: tận dụng logic GĐ4 đang có ở web (đã có `notify.muted_ids` / `mention_ids` từ BE). Khi cửa sổ ẩn/không focus ⇒ gọi `notify` của hệ điều hành thay vì toast; bấm thông báo ⇒ hiện cửa sổ + mở hội thoại. Không thêm logic quyết định ở vỏ (đúng nguyên tắc logic ở BE).
- **Số chưa đọc**: lấy từ badge topbar hiện có ⇒ `setBadge`.
- **Push điện thoại trễ 20 giây**: giữ nguyên — đọc trên desktop thì `last_read_message_id` đã tăng ⇒ không push điện thoại (đúng như đọc trên web).
- **Chụp màn hình**: phím tắt toàn cục (vd Ctrl+Alt+A, cho đổi) ⇒ vỏ chụp + cửa sổ khoanh vùng ⇒ trả ảnh về bộ chỉnh ảnh GĐ5 ⇒ gửi.
- **Bảo mật**: `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`; chỉ cho điều hướng trong tên miền cổng, link ngoài mở trình duyệt; không đưa Node API ra web.
- **Tự cập nhật**: `electron-updater` kiểu "generic" — file cập nhật để trên máy chủ công ty (vd `/var/www/tpe/shared/desktop/`), không qua kho ứng dụng.
- **Ký số** (để Windows/macOS không chặn):
  - Windows: không ký ⇒ SmartScreen cảnh báo "Windows protected your PC" (bấm More info ⇒ Run anyway). Ký bằng chứng thư Code Signing (OV ~ vài triệu đồng/năm — cần hỏi giá) hoặc Azure Trusted Signing. Phát hành nội bộ có thể chấp nhận chưa ký giai đoạn đầu.
  - macOS: bắt buộc Apple Developer Program (99 USD/năm) để notarize, không thì Gatekeeper chặn. Đã có tài khoản Apple cho TPE_APP iOS ⇒ có thể dùng lại (cần kiểm).

## 5. Ảnh hưởng tải (1.000–2.000 người)

- Máy chủ API/BE: không đổi — desktop gọi đúng các API web đang gọi.
- Socket: mỗi NV có thể giữ đồng thời tab web + app desktop + app mobile ⇒ số kết nối socket có thể tăng ~1,5–2 lần (ước 2.000–4.000 kết nối lúc cao điểm). socket.io 2.x một tiến trình Node thường chịu được mức này nhưng CHƯA đo trên prod ⇒ trước khi phát hành rộng cần đo số kết nối + RAM `hrm-tpe-socket`.
- Tải bản cập nhật: ~100 MB × 2.000 máy nếu cập nhật vỏ cùng lúc ⇒ dùng cập nhật vi sai (blockmap của electron-builder) + cho phép rải dần; vỏ ít khi đổi nên không thường xuyên.
- Không thêm kênh push mới (khác PA4).

## 6. Đề xuất giai đoạn (nếu chọn PA1)

- **GĐ-D1**: vỏ Windows cho cổng TPE — cửa sổ chat, khay, chạy nền, tự khởi động, thông báo hệ điều hành, số chưa đọc, tự cập nhật, bộ cài chưa ký (phát thử nhóm nhỏ).
- **GĐ-D2**: chụp màn hình phím tắt + khoanh vùng; ký số Windows; bản macOS.
- **GĐ-D3**: các cổng khác; gắn với gọi thoại/video (LiveKit) khi làm đề xuất gọi.

## 7. Câu hỏi cần user chốt (trước khi thiết kế)

1. Chọn phương án: PA1 Electron (khuyên) / PA2 Tauri / PA3 Flutter / PA4 PWA làm bước đệm.
2. App desktop chỉ có **Chat + Agent**, hay mở được **toàn bộ HRM** (menu đầy đủ)?
3. Máy NV dùng gì: chỉ Windows, hay có cả macOS (bao nhiêu máy)? Máy cấu hình thấp (RAM 4 GB) nhiều không?
4. Ký số: phát hành nội bộ chưa ký trước, hay mua chứng thư ngay từ đầu?
5. Cổng: chỉ TPE trước (theo thông lệ), các cổng khác sau?

## 8. Vướng chính: thông báo web không thấy rõ dưới taskbar (user hỏi 22/11)

### Hiện trạng web (đã đọc code origin/gop_db `utils/chat/chatNotifier.js` + `components/chat/ConversationList.vue`)
- Thông báo hệ điều hành (Notification API) CHỈ bắn khi `document.visibilityState === 'hidden'` (tab HRM không phải tab đang mở, hoặc cửa sổ thu nhỏ). Tab HRM đang là tab chính nhưng người dùng làm việc ở app khác (cửa sổ Chrome vẫn "visible") ⇒ chỉ có toast TRONG trang 6 giây + âm thanh ⇒ dễ bỏ lỡ. (Chrome trên Windows coi cửa sổ bị che kín là hidden, che một phần là visible — CHƯA đo trên máy NV.)
- Quyền thông báo chỉ được xin khi người dùng tự bấm "Bật thông báo trình duyệt" trong menu danh sách hội thoại ⇒ nhiều NV có thể chưa bao giờ cấp quyền ⇒ không có thông báo hệ điều hành nào (CHƯA có số liệu bao nhiêu người đã cấp).
- Thông báo Windows của Chrome hiện ~5 giây góc phải rồi chui vào Action Center; Focus Assist / "Không làm phiền" bật thì không hiện; taskbar không có dấu hiệu gì (web không có cách nháy taskbar). Số "(N)" chỉ nằm ở tiêu đề tab.

### Giải pháp theo bậc
1. **Sửa web (nhỏ, 1–2 ngày, không cài gì)**:
   - Bắn thông báo hệ điều hành cả khi tab đang hiện nhưng cửa sổ KHÔNG focus (`!document.hasFocus()`).
   - Tin 1–1 và tin @mình: `requireInteraction: true` ⇒ thông báo nằm lại trên màn hình tới khi bấm/đóng (không tự tắt sau 5 giây).
   - Chủ động xin quyền: dải nhắc trong màn chat khi `permission = default`; khi `denied` hiện hướng dẫn mở lại + kiểm Windows Settings › Notifications (Chrome/Edge bật, tắt Focus Assist).
   - Favicon có chấm đỏ + số chưa đọc (thấy trên tab, cả khi ghim tab).
   - Giới hạn: vẫn phải mở tab HRM; taskbar vẫn không nháy/không có số.
2. **PWA — cài HRM thành app từ Chrome/Edge (1–3 ngày)**: HRM có biểu tượng RIÊNG trên taskbar (ghim được), `navigator.setAppBadge(n)` hiện SỐ CHƯA ĐỌC ngay trên biểu tượng taskbar Windows; thông báo mang tên app. Cộng thêm toàn bộ mục 1. Giới hạn: cửa sổ app phải mở (thu nhỏ được), không nháy taskbar, không khay.
3. **Electron (PA1)**: ngoài số trên biểu tượng còn **nháy cam nút taskbar** (`flashFrame`) tới khi mở xem, khay hệ thống, chạy nền khi đóng cửa sổ — giải quyết triệt để.
Khuyên: làm 1 + 2 ngay (rẻ, dùng lại cho cả bản Electron sau này vì Electron cũng chạy đúng code web này), vẫn giữ hướng Electron nếu cần nháy taskbar / chạy nền.

## 9. Quyết định đã chốt
- 22/11: user chọn **đi thẳng Electron (PA1)**, không làm bước sửa web/PWA trước. Lý do gốc: thông báo web không thấy rõ dưới taskbar ⇒ cần nháy taskbar + số trên biểu tượng + chạy nền.
- 22/11 (sau đó): user **chuyển sang làm mức 1 + 2** (sửa thông báo web + PWA cài từ Chrome/Edge) thay cho Electron. Electron để sau nếu cần nháy taskbar / chạy nền.
