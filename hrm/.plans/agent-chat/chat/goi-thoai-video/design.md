# Gọi thoại / video 1–1 trong Chat (web + app) — THIẾT KẾ
> Spec chi tiết (API, máy trạng thái, web, app, kiểm thử): `docs/superpowers/specs/agent-chat/2026-11-25-goi-thoai-video-design.md`.

> 25/11/2026. Nối tiếp `de-xuat.md` (14/11). Trạng thái: ĐÃ DUYỆT 25/11 (kể cả 4 điểm §9). Chưa đụng source.
> Đụng source (code, migration, cài gói, dựng LiveKit lên VPS) phải hỏi riêng theo CLAUDE.md.

## 1. Mục đích
Nhân viên gọi thoại / video cho nhau ngay trong Chat như Zalo — thay việc gọi qua Zalo cá nhân cho trao đổi nội bộ.
Dùng toàn công ty (1–2 nghìn người), trên web (hrm-client) và app mobile (TPE_APP); sau này app desktop dùng lại.

## 2. Đã chốt với user (25/11)
| Câu | Chốt |
|---|---|
| App tắt / máy khoá có đổ chuông? | **Có — đổ chuông thật** (iOS CallKit + VoIP push, Android màn hình cuộc gọi toàn màn hình) |
| Gọi nhóm đợt đầu? | **Không** — chỉ 1–1 thoại + video; nhưng dựng nền đủ để gọi nhóm sau không phải làm lại |
| Máy chủ media | **Tự dựng LiveKit** (mã nguồn mở) trên hạ tầng công ty |

## 3. Phương án đã cân nhắc
1. **Tự dựng LiveKit — CHỌN.** Không phí theo phút, dữ liệu trong công ty, SDK web + Flutter + desktop, gọi nhóm / chia sẻ màn hình
   có sẵn cho đợt sau. Đổi lại: tự vận hành, VPS phải mở cổng UDP + TLS.
2. LiveKit Cloud — code y hệt, không vận hành; media qua máy chủ nước ngoài, phí theo phút. Không chọn (user muốn tự dựng);
   vẫn là đường lui nếu VPS không mở được cổng (đổi URL + khoá, không sửa code).
3. Stringee — nhanh, có sẵn chuông; phí + khoá chặt vào SDK nhà cung cấp. Không chọn.
4. (Loại sớm) P2P + TURN — không mở rộng được sang gọi nhóm, trái chốt "dựng nền cho gọi nhóm".

## 4. Mục tiêu / không làm / tránh
**Mục tiêu đợt này**
- Gọi thoại + video 1–1 từ hội thoại 1–1 (và từ panel hồ sơ người) trên web và app.
- Đổ chuông mọi thiết bị đang đăng nhập của người nhận: các tab web đang mở + app (kể cả app tắt / máy khoá). Bắt máy ở đâu ⇒
  chỗ khác thôi đổ chuông.
- Trong cuộc gọi: tắt/mở mic, tắt/mở camera, đổi camera trước/sau (app), loa ngoài/tai nghe (app), bật video giữa chừng
  (thoại ⇒ video), cúp máy; hiện thời lượng; báo mạng yếu / đang kết nối lại.
- Báo bận (người nhận đang trong cuộc gọi khác), từ chối, không nghe máy (hết giờ đổ chuông), người gọi huỷ.
- Lịch sử: tin trong hội thoại "Cuộc gọi thoại · 3:25" / "Cuộc gọi video nhỡ" (cuộc nhỡ tính chưa đọc + push); app tab
  **Cuộc gọi** (đã có sẵn khung từ GĐ41) liệt kê lịch sử, bấm để gọi lại.

**Không làm đợt này**: gọi nhóm, chia sẻ màn hình, ghi âm / ghi hình, Agent tóm tắt cuộc gọi, gọi ra số điện thoại thật,
app desktop, chuyển cuộc gọi sang thiết bị khác giữa chừng, các cổng khác ngoài TPE (memory chi-lam-cong-tpe-truoc).

**Tránh (hỏng dù chạy được)**
- Chuông kêu mãi hoặc cuộc gọi "ma" treo ở trạng thái đang gọi khi 1 bên mất mạng / tắt app.
- Bắt máy ở app nhưng tab web vẫn đổ chuông (hoặc ngược lại).
- Lộ cuộc gọi / lấy được token phòng của người khác (chỉ 2 thành viên cuộc gọi được vào phòng).
- Làm chậm / hỏng luồng nhắn tin hiện có (socket chat, push chat-push) khi lỗi phần gọi.

## 5. Ràng buộc đã kiểm
- Socket: `server_node/server.js` nghe Redis `user_notification_{employees.id}`, gói `kind: 'chat'` ⇒ sự kiện socket `chat`
  (`Modules/Assign/Services/Chat/ChatSocket.php`). Báo gọi đi chung đường này (thêm `type: call.*`).
- Push hiện tại: FCM gửi theo **topic** `FCM_TOPIC_PREFIX + employee_info_id` (`SendChatPushBatch`) — KHÔNG lưu token
  thiết bị ở BE. ⇒ Android dùng được topic (data-only, priority high). **iOS VoIP push (PushKit) không đi qua FCM được** ⇒
  phải lưu token VoIP theo thiết bị ở BE và gửi thẳng APNs (HTTP/2, khoá .p8 của tài khoản Apple Developer).
- iOS app hiện có `aps-environment` + `UIBackgroundModes: remote-notification`; chưa có `voip` / PushKit.
- PHP: composer `^7.3|^8.0`, TPE chạy 8.1, toyota/etekgreen 7.4 ⇒ không thêm gói đòi PHP ≥ 8.1. Token LiveKit = JWT HS256
  ký bằng API secret, tự ký (vài dòng) hoặc dùng thư viện JWT có sẵn trong vendor — không thêm SDK LiveKit PHP.
- hrm-client là Nuxt 2 / webpack 4, build bằng node 14 trên VPS ⇒ `livekit-client` (ES2019+) có thể phải transpile
  (`build.transpile`). **Rủi ro, phải spike trước.**
- Quy mô: tải gọi 1–1 không lớn (ước vài chục cuộc đồng thời lúc đông — CHƯA đo); báo gọi chỉ bắn cho 2 người ⇒ không
  ảnh hưởng tải socket/FCM chung.
- VPS HRM `124.158.4.24` nằm sau NAT (SSH qua cổng 2225). LiveKit cần: TCP 443 (hoặc 7880 qua nginx, wss), UDP 7882 (hoặc
  dải 50000–60000), TURN/TLS 5349 hoặc 443 cho mạng chặn UDP. **CHƯA kiểm** mở được không — việc hạ tầng phải hỏi user / bên
  quản lý mạng. Nếu không mở được ⇒ đường lui phương án 2.

## 6. Thiết kế

### 6.1 Thành phần
```
 web (livekit-client) ─┐                     ┌─ LiveKit server (+TURN nhúng) — media
 app (livekit_client) ─┼── wss/UDP media ────┘
                       └── REST hrm-api (tạo / bắt / cúp, lấy token) ── DB chat_calls
 hrm-api ── Redis ── server_node (socket `chat`, type call.*) ── web + app đang mở
 hrm-api ── APNs VoIP (iOS) / FCM data high-priority topic (Android) ── app tắt / nền
 LiveKit webhook ── hrm-api (room_finished / participant_left ⇒ chốt cuộc gọi khi client không báo)
```
BE là nguồn sự thật cho trạng thái cuộc gọi; client chỉ hiển thị (memory agent-chat-quy-mo-va-da-nen-tang).

### 6.2 Dữ liệu (đặt ở Modules/Assign, cạnh bảng chat)
- `chat_calls`: id, conversation_id, media (`audio`|`video`), status (`ringing`|`ongoing`|`ended`|`missed`|`declined`|
  `busy`|`cancelled`|`failed`), room_name (duy nhất), started_by, answered_at, ended_at, end_reason, duration_sec,
  message_id (tin lịch sử trong hội thoại), timestamps. Index (conversation_id, id), (status).
- `chat_call_participants`: call_id, employee_id, role (`caller`|`callee`), status (`invited`|`ringing`|`joined`|`left`|
  `declined`|`missed`), answered_device (`web`|`ios`|`android`), joined_at, left_at. Bảng riêng để gọi nhóm sau dùng lại.
- `chat_call_devices`: employee_id, platform (`ios`), voip_token, apns_env (`sandbox`|`production`), bundle_id, app_version,
  last_seen_at; unique voip_token. App đăng ký / gỡ khi đăng nhập / đăng xuất.
- Mỗi người tối đa 1 cuộc gọi đang `ringing|ongoing` ⇒ người thứ 2 gọi tới nhận `busy`. Khoá bằng Redis/transaction để 2
  người gọi nhau cùng lúc không tạo 2 cuộc.

### 6.3 Luồng (1–1)
1. A bấm gọi ⇒ `POST /chat/calls` {conversation_id (direct), media} ⇒ BE kiểm A là thành viên, B không bận ⇒ tạo call
   `ringing`, trả token LiveKit cho A ⇒ A vào phòng, nghe chuông chờ.
2. BE báo B: socket `call.incoming` (mọi tab/app đang mở) + APNs VoIP (iOS) + FCM data high-priority (Android).
3. B bắt máy trên 1 thiết bị ⇒ `POST /chat/calls/{id}/accept` {device} ⇒ BE trả token cho B, call `ongoing`, socket
   `call.accepted` tới mọi thiết bị của A và B ⇒ thiết bị khác của B tắt chuông (iOS: kết thúc CallKit bằng push / socket).
4. Từ chối ⇒ `decline` ⇒ `declined`. A huỷ trước khi bắt ⇒ `cancel` ⇒ `cancelled` (với B là "cuộc gọi nhỡ").
5. Hết giờ đổ chuông **45 giây** (đề xuất) ⇒ job trễ ở BE chốt `missed` (không tin client).
6. Cúp máy ⇒ `hangup` ⇒ `ended`, tính duration từ answered_at. Một bên mất mạng: LiveKit tự kết nối lại; quá ~30s
   không về ⇒ webhook `participant_left` / `room_finished` ⇒ BE chốt `ended`. Webhook ký bằng API key — BE kiểm chữ ký.
7. Kết thúc mọi trạng thái ⇒ BE tạo/cập nhật **1 tin hệ thống** trong hội thoại (type mới `call`, meta: media, status,
   duration) ⇒ đi luồng tin thường (socket, chưa đọc, push "Cuộc gọi nhỡ" cho B).
8. Bật video giữa chừng: chỉ là bật track camera trong cùng phòng LiveKit; BE chỉ ghi `media` = video nếu có bật (cho lịch
   sử). Không cần hỏi đồng ý bên kia (như Zalo: bên kia thấy hình, tự chọn bật camera của mình).

### 6.4 API (prefix theo Routes/Chat/api.php)
`POST calls` · `POST calls/{id}/accept|decline|cancel|hangup` · `GET calls/active` (vào lại app / tải lại trang thì khôi phục
cuộc đang diễn ra hoặc đang đổ chuông) · `GET calls` (lịch sử, phân trang con trỏ) · `POST call-devices` / `DELETE
call-devices/{token}` · `POST calls/livekit-webhook` (không JWT, kiểm chữ ký).
Quyền: không thêm quyền mới — ai nhắn 1–1 được với nhau thì gọi được (ConversationAccess). Chặn bằng **Cài đặt phân hệ**
(key mới, tắt mặc định trên prod) để bật dần (memory cai-dat-phan-he-chan-tinh-nang-dang-dev).

### 6.5 Web (hrm-client)
- Nút 📞 / 🎥 ở đầu hội thoại 1–1 và panel hồ sơ người. Không hiện ở nhóm.
- Hộp **cuộc gọi đến** nổi góc màn hình ở mọi trang (không chỉ trang Chat) + nhạc chuông; nhiều tab ⇒ tất cả đổ, 1 tab bắt
  ⇒ tab khác tắt (theo socket `call.accepted`). Thông báo trình duyệt (GĐ39 đã có) khi tab ẩn.
- **Cửa sổ cuộc gọi**: lớp phủ trong trang, thu nhỏ được thành ô nổi để vừa gọi vừa nhắn tin; rời trang Chat không cắt
  cuộc gọi (gắn ở layout). Tải lại trang ⇒ cuộc gọi rớt; `GET calls/active` cho nút "Vào lại".
- Xin quyền mic/camera khi bấm gọi / bắt máy; bị từ chối ⇒ báo rõ cách mở lại.
- Tab web chưa mở ⇒ không đổ chuông web (giới hạn trình duyệt) — đã nói với user ở đề xuất.

### 6.6 App (TPE_APP)
- Gói đề xuất: `livekit_client` (media), `flutter_callkit_incoming` (CallKit iOS + màn hình toàn màn hình Android + nhận
  VoIP token). Kiểm tương thích phiên bản Flutter / socket_io_client 1.x khi spike.
- iOS: bật capability **Push Notifications + Background Modes voip, audio**; PushKit nhận VoIP push ⇒ **bắt buộc** gọi
  CallKit `reportNewIncomingCall` ngay (Apple chặn app nếu không). Bắt / từ chối trên màn CallKit ⇒ app gọi API.
- Android: FCM data-only priority high ⇒ hiện thông báo toàn màn hình (quyền `USE_FULL_SCREEN_INTENT`, Android 14 phải xin);
  foreground service loại `phoneCall` / `microphone` / `camera` khi đang gọi.
- Màn cuộc gọi trong app theo khuôn app sẵn có (memory app-chat-dong-nhat-web-va-man-co-san); nút theo memory
  mobile-nut-hanh-dong-trong-tam-ngon-cai.
- Tab **Cuộc gọi** (thay màn "Đang phát triển"): lịch sử từ `GET calls`, cuộc nhỡ màu đỏ, bấm ⇒ gọi lại.
- **Tài khoản + máy thử (25/11)**: user có quyền Admin Apple Developer (tự tạo khoá APNs .p8, bật Push/VoIP), có iPhone +
  Android thật để thử đổ chuông khi tắt app.
- Build store mới (VoIP + quyền mới) — cần khoá APNs .p8 / chứng chỉ VoIP từ tài khoản Apple của công ty.
- **Phân phối qua TestFlight (hiện trạng, user hỏi 25/11)**: VoIP + CallKit chạy bình thường. Bản TestFlight/App Store dùng APNs
  **production**, bản debug Xcode dùng **sandbox** ⇒ app gửi kèm môi trường khi đăng ký token, BE gửi đúng host APNs. Máy còn
  bản cũ (chưa có VoIP) chỉ nhận cuộc gọi khi đang mở app + thấy tin cuộc nhỡ. Bản TestFlight hết hạn 90 ngày ⇒ hết hạn là mất
  chuông. Tester external: bản đầu có VoIP phải qua Beta App Review (~1–2 ngày).

### 6.7 Hạ tầng LiveKit
- Local dev: `livekit-server --dev` trên máy (không mở cổng mới ngoài LiveKit; tắt khi xong — memory han-che-mo-them-cong-local).
- Prod: 1 tiến trình LiveKit (binary hoặc docker) + TURN nhúng; tên miền con có TLS (vd `call.eteksofts.com`); `.env`
  hrm-api: `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`; APNs: key id, team id, đường dẫn .p8, bundle id.
- **Hạ tầng (user cho biết 25/11)**: máy chủ thuộc công ty, đặt chỗ (colocation) tại CMC, có **2 IP công khai cố định**. Mạng
  nội bộ dạng KVM (MySQL ở 192.168.122.103) ⇒ đề xuất: **1 máy ảo riêng cho LiveKit, gán IP công khai thứ 2 (NAT 1:1)** —
  không đụng cổng HRM đang dùng, cuộc gọi nặng không ảnh hưởng HRM. User xác nhận IP thứ 2 còn trống; yêu cầu kỹ thuật gửi
  người phụ trách hạ tầng: `yeu-cau-ha-tang.md` (máy ảo 4 vCPU/8 GB, `call.` + `turn.eteksofts.com`, cổng 80/443/7881 TCP,
  3478 UDP, 5349 TCP, UDP 50000–60000).
- Đo tải thật khi rehearsal.

**Nhiều app (chốt 25/11)**: TPE_APP build 14 app (flavor). Chỉ bật gọi cho **app TPE (ETEK SOFTS)** — cấu hình native VoIP /
CallKit / quyền Android + nút gọi bật theo flavor; 13 app khác build như cũ, mở sau theo đợt cập nhật cổng của khách.

**Tắt thông báo (chốt 25/11)**: cuộc gọi **luôn đổ chuông** — đường gửi VoIP / FCM cuộc gọi KHÔNG đi qua
`NotificationMuteService` lẫn cờ `muted` của hội thoại (khác push tin nhắn). Tin "Cuộc gọi nhỡ" sau đó vẫn theo luật mute như tin thường.

**Ra prod (chốt 25/11)**: lên **một lần** khi cả web + app (gồm đổ chuông khi tắt app) xong; trong lúc làm chỉ bật trên prod cho
**danh sách người thử** ⇒ cần cơ chế danh sách người được dùng (BE kiểm cả người gọi lẫn người nhận).

## 7. Giai đoạn đề xuất (mỗi GĐ hỏi riêng trước khi code)
0. **Spike + kiểm hạ tầng**: livekit-client build được trong Nuxt 2/node 14; livekit_client + callkit chạy trên Flutter hiện
   tại; hỏi mở cổng VPS. Spike là đồ bỏ.
1. BE: bảng, API, socket call.*, job hết giờ, webhook, tin lịch sử.
2. Web: nút gọi, hộp cuộc gọi đến, cửa sổ cuộc gọi.
3. App: màn cuộc gọi khi app đang mở (socket) + tab Cuộc gọi.
4. App: đổ chuông khi tắt app (VoIP push iOS + full-screen Android) — phần khó nhất; cần thiết bị thật + tài khoản Apple.
5. Hạ tầng prod + rehearsal + deploy TPE (bật bằng Cài đặt phân hệ).

## 8. Để người làm tự quyết
Tên route/class cụ thể, cấu trúc component, nhạc chuông, bố cục màn cuộc gọi (theo khuôn app/web sẵn có, có mockup trước khi
code FE), cách lưu cài đặt LiveKit, chi tiết thử lại khi kết nối lại.

## 9. Các quyết định do Claude tự đặt (user kiểm lại)
- Chỉ gọi trong hội thoại 1–1 + panel hồ sơ; không thêm quyền mới, chặn bằng Cài đặt phân hệ.
- Đổ chuông 45 giây; mất kết nối ~30 giây thì chốt kết thúc.
- Bật video giữa chừng không cần bên kia đồng ý.
- Tải lại trang web làm rớt cuộc gọi (có nút vào lại), không giữ cuộc gọi qua lần tải lại.

## 10. GĐ2 web — quyết định giao diện (25/11)
- Mockup: `mockup-web-v2.html`. User chọn **phương án B · Navy kính** cho bề mặt cuộc gọi (thẻ cuộc gọi đến, cửa sổ đang gọi,
  ô thu nhỏ): nền gradient sidebar app `#123c74 → #0e2f5f → #0a1c3d`, quầng sáng nhoè sau ảnh, thanh nút viên kính mờ, nút đang
  bật nền trắng, nút Kết thúc đỏ `#e5484d` dạng viên. Điểm nhấn: vòng sóng teal quanh ảnh đại diện (toả khi đổ chuông, nở theo
  giọng khi đang nói); tôn trọng `prefers-reduced-motion`.
- Phần trong chat giữ style chat hiện tại: nút 📞/🎥 nền teal nhạt cạnh nút Tìm (chỉ hội thoại 1–1); thẻ lịch sử cuộc gọi
  (icon trong ô bo góc, nhỡ = icon đỏ chữ xám, nút gọi lại tròn); dải "Vào lại"; thông báo có icon màu theo loại.
- Thẻ cuộc gọi đến: 3 nút tròn Từ chối · Nghe thoại (chỉ khi gọi video) · Nghe; nổi góc dưới phải ở mọi trang.

## 11. GĐ3 app khi đang mở — quyết định giao diện (26/11, user DUYỆT)
Mockup: `mockup-app.html` (10 màn, phương án B · Navy kính như web).
- Header phòng chat 1–1: nút "Gọi điện" (tel: số công việc) **thay** bằng 2 nút Gọi thoại + Gọi video; gọi số chuyển vào bảng hồ sơ
  (`info/profile_sheet.dart`) thành nút "Gọi số" (ẩn khi không có số). Hội thoại nhóm không có nút gọi.
- Cuộc gọi đến khi app đang mở: **màn toàn màn hình** (không phải thẻ góc như web): Từ chối · (Nghe thoại nếu video) · Nghe + "Nhắn tin"
  (= từ chối rồi mở phòng chat). Tự đóng khi hết chuông / máy khác bắt.
- Đang gọi: thanh nút viên kính — thoại: Loa ngoài · Tắt mic · Bật video · Kết thúc; video: Đổi camera · Tắt mic · Camera · Kết thúc;
  ⌄ để thu nhỏ; chip đồng hồ / Mạng yếu / Đang kết nối lại.
- Thu nhỏ: thoại = viên nổi (avatar, tên, đồng hồ, mic, kết thúc); video = khung 112×168; kéo được, hít mép; lớp cuộc gọi gắn ở gốc app
  (đi sang phân hệ khác vẫn còn).
- Tab "Cuộc gọi" thay màn WIP: lọc Tất cả / Nhỡ, nhóm theo ngày, nhỡ tên đỏ, mũi tên vào/ra, nút gọi lại cùng loại, chạm dòng mở hội thoại.
  **Không số đỏ trên tab** (nhỡ đã tính chưa đọc hội thoại). Chip Nhỡ có số cuộc nhỡ hôm nay.
- BE nhỏ: `GET calls` thêm `missed=1` (lọc ở server cho đúng phân trang).
- Âm thanh: thoại mặc định loa trong + cảm biến tiệm cận; video mặc định loa ngoài + giữ màn sáng; tai nghe tự chuyển.
- Quyền micrô/camera bị chặn hẳn: hộp thoại [Mở Cài đặt | Đóng] + huỷ/từ chối cuộc qua API.
- Mở lại app có cuộc ongoing: dải "Đang gọi với … · Vào lại" trên danh sách chat (`GET calls/active`).
- Tên người gọi/nghe trên màn cuộc gọi màu trắng `#fff` (user chốt 26/11 sau khi xem mockup).
- (26/11, user chốt sau duyệt tổng GĐ3) **1a** cảm biến áp tai làm ngay GĐ3: gọi thoại + loa ngoài tắt ⇒ áp tai tắt màn (iOS `UIDevice.isProximityMonitoringEnabled`, Android `PROXIMITY_SCREEN_OFF_WAKE_LOCK`). **2a** tính năng gọi đang tắt ⇒ header phòng 1–1 hiện lại nút gọi số (tel:) cũ; bật ⇒ 2 nút Gọi thoại/Gọi video. **3a** câu xin quyền micrô iOS (Info.plist dùng chung 14 app) đổi thành câu chung: "Cho phép dùng micrô để gọi thoại và ghi âm trong ứng dụng".

## 12. GĐ4 app khi tắt / chạy nền / máy khoá — quyết định (26/11, user chốt 1a 2a 3a 4a)
Mockup: `mockup-app-gd4.html` (11 màn). Lý do làm: thử iPhone thật 26/11 — app không mở ⇒ không đổ chuông; rời app giữa cuộc ⇒ mất tiếng, không có đường quay lại (`thu-may-that.md` mục E).

**Đã chốt với user**
- **1a** iPhone: MỌI cuộc gọi đến đi qua CallKit (cả khi app đang mở ⇒ băng cuộc gọi hệ thống) — bỏ màn toàn màn hình GĐ3 trên iOS; Nghe ⇒ vào màn cuộc gọi của app.
- **2a** Android: khoá máy / app tắt ⇒ bật đúng màn cuộc gọi đến của app (GĐ3) đè trên màn khoá (full-screen intent + `showWhenLocked`/`turnScreenOn`); máy đang mở khoá ⇒ thông báo nổi có Từ chối / Nghe.
- **3a** Video rời app: iOS camera mình tự tạm dừng (bên kia thấy "Camera tạm dừng"), tiếng tiếp tục, quay lại thì tự bật lại; Android PiP hình người kia.
- **4a** Thoại rời app: iOS thanh xanh / Dynamic Island (CallKit lo); Android thông báo cố định "Đang gọi" (Tắt mic · Kết thúc) + PiP ảnh đại diện + đồng hồ. KHÔNG dùng quyền "Hiển thị trên ứng dụng khác".

**Hiện trạng (đã kiểm code 26/11)**
- BE GĐ1 đã có: `RingCallPush` (FCM data-only priority high TTL 45s theo topic + APNs VoIP qua `ApnsVoipSender`, mode ring/cancel, `skipVoipToken`), `POST/DELETE calls/devices`, cấu hình `chat_call.apns.*` (team_id, key_id, key_path, bundle_ids). ⇒ GĐ4 BE chỉ còn cấu hình khoá .p8 + kiểm gửi thật.
- App đã có `firebase_messaging` 15.2.4 (+ `onBackgroundMessage`), `flutter_local_notifications` 19.4.2, `livekit_client` 2.13.2, `audioplayers`.

**Thiết kế kỹ thuật (để plan chi tiết)**
- Gói: `flutter_callkit_incoming` (iOS CallKit + PushKit token) — Android KHÔNG dùng UI của gói (2a) mà tự làm bằng `flutter_local_notifications` (full-screen intent, category call) + Activity `showWhenLocked`. Kiểm phiên bản tương thích bằng spike nhỏ trước.
- iOS: Background Modes `voip`, `audio`; PushKit nhận VoIP ⇒ báo CallKit NGAY (cả push cancel: báo rồi kết thúc liền — luật iOS 13+). Phiên âm thanh: CallKit kích hoạt (`didActivate`) ⇒ mới bật micrô LiveKit; bỏ `ringIncoming` của CallRinger trên iOS (CallKit đổ chuông). `includesCallsInRecents = false`. Nhạc chuông CallKit = `call_ring.caf` ≤ 30s. Nút Tắt tiếng / Loa / Kết thúc của CallKit đồng bộ 2 chiều với CallController.
- Android: foreground service `phoneCall|microphone|camera` suốt cuộc gọi (thông báo ⑨); PiP bằng `enterPictureInPictureMode` khi rời app (onUserLeaveHint) lúc ongoing, Flutter vẽ bản thu gọn khi ở chế độ PiP; quyền `USE_FULL_SCREEN_INTENT`, `FOREGROUND_SERVICE_PHONE_CALL/MICROPHONE/CAMERA`, `POST_NOTIFICATIONS` — chỉ ở manifest flavor TPE.
- App tắt hẳn: handler nền FCM (Android) / PushKit (iOS) khởi app ⇒ cần đăng nhập còn hạn để gọi `accept`; khởi động lạnh ⇒ CallController khôi phục từ payload push + `GET calls/active`.
- Dừng chuông nơi khác: socket khi app sống; push cancel (đã có ở BE) khi app nền/tắt.
- Đăng ký token VoIP khi đăng nhập / đổi token, gỡ khi đăng xuất (API có sẵn), gửi kèm `apns_env` sandbox|production theo bản build.
- Chỉ flavor TPE: entitlements / Info.plist / manifest khác theo flavor; 13 app khác không bật VoIP.

**Điểm Claude tự chốt (user kiểm lại)**
- Không ghi vào Gần đây của app Điện thoại iPhone; iOS không đặt được ảnh người gọi.
- Hộp xin quyền Android ⑪ hiện 1 lần sau đăng nhập, lặp lại tối đa 1 lần/tuần nếu quyền vẫn tắt; gợi ý "Tự khởi động"/pin cho OPPO/Xiaomi/Vivo.
- Khởi động lạnh mà phiên đăng nhập hết hạn ⇒ Nghe báo "Phiên đăng nhập đã hết, mở app để đăng nhập lại" ; không gọi được API nên để BE tự chốt nhỡ sau 45s.

**Cần từ user**: khoá APNs .p8 + Key ID (Team ID `54UWG4H5CH`); bật capability Push + VoIP cho bundle app TPE trên Apple Developer (nếu chưa).
**Thử**: chỉ trên máy thật (máy ảo không có PushKit / full-screen intent thật). Thử local cần `.env` có khoá .p8 (APNs sandbox cho bản debug/`flutter run`).

**Web trong GĐ4 (user chốt 26/11 — gộp vào GĐ4)**. Bối cảnh: thử 26/11 web ở tab/app khác chỉ nghe chuông, không thấy popup. Đã kiểm: code GĐ2 tạo `Notification` khi tab ẩn/mất focus (`callSession.showSystemNotification`), Chrome báo `show` và macOS hiện được; lần user thử không hiện vì cửa sổ Playwright luôn giả lập trang đang nhìn + focus (lỗi môi trường thử). Trình duyệt không cho trang nổi popup đè app khác ⇒ chỉ có thông báo hệ điều hành.
- **W1** thông báo cuộc gọi đến qua service worker `/sw.js` (như chat GĐ39) có action **Nghe** / **Từ chối** (Chrome desktop tối đa 2 ⇒ video cũng 2 nút). Nghe ⇒ `clients` focus tab đang có thẻ cuộc gọi + postMessage ⇒ `acceptIncoming()`; Từ chối ⇒ postMessage ⇒ decline (không focus); bấm thân ⇒ focus tab. Tag `call_<id>`, `requireInteraction`; dừng chuông / kết thúc ⇒ `getNotifications({tag})` đóng. Không có SW ⇒ giữ đường `new Notification` hiện tại.
- **W2** tiêu đề tab luân phiên "📞 Cuộc gọi đến…" mỗi 1s khi đổ chuông mà tab ẩn; trả lại tiêu đề (gồm số chưa đọc `titleWithUnread`) khi dừng.
- **W3** dải nhắc sẵn có (`ConversationList` GĐ39) đổi lời "…không bỏ lỡ tin nhắn và cuộc gọi" + mô tả.
- **W4** (Claude tự chốt) thông báo cuộc gọi **bỏ qua** nút tắt "Thông báo màn hình" của chat (`chat_notify_desktop`) — cuộc gọi luôn báo như push; vẫn cần quyền trình duyệt.
- Mockup: `mockup-app-gd4.html` phần Ⓦ1, Ⓦ2.
- **Logo + slogan (user yêu cầu 26/11)**: chữ trắng "TÂN PHÁT ETEK · Hội tụ tinh hoa - Tiên phong giải pháp" (từ `assets/images/tanphat_logo_2026_vector.svg`, đổi fill `#225AA6` ⇒ trắng; bản mockup `logo-tanphat-trang.svg`), rộng 220, mờ 85%, ở khoảng trống giữa khối tên người và cụm nút trên mọi màn cuộc gọi nền navy của app (cuộc gọi đến, đang gọi đi, đang gọi thoại, video đã tắt hình). Màn có hình video, khung nổi, PiP, thông báo, CallKit: không có. Áp cả màn GĐ3 đã code. Chỉ flavor TPE (13 app khác không hiện logo Tân Phát). Mockup ⑤ ⑥ ⑫.
- **W5 Logo trên web (user chốt 26/11 "có dùng")**: CallWindow + CallIncomingCard (nền navy, không có hình video) hiện logo của CỔNG — `GET master-settings?category=logo` (Topbar đang dùng, mỗi cổng 1 logo) ⇒ không cấu hình thêm. Ảnh nền trắng ⇒ CSS `filter: invert(1) grayscale(1) brightness(1.6); mix-blend-mode: screen; opacity:.85` ⇒ chữ trắng, nền biến mất (đã thử với logo TPE thật, mockup Ⓦ3). Không có logo / tải lỗi ⇒ ẩn. Lấy 1 lần, dùng chung với Topbar nếu tiện.
**User DUYỆT mockup + thiết kế GĐ4 (app + web) ngày 26/11.**
