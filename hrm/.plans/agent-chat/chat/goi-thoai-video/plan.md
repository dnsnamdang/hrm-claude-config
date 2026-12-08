# Gọi thoại / video 1–1 — Kế hoạch triển khai

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nhân viên TPE gọi thoại / video 1–1 trong Chat trên web và app TPE, đổ chuông thật cả khi tắt app.

**Architecture:** LiveKit tự dựng trên máy ảo riêng làm media. hrm-api là nguồn sự thật cho trạng thái cuộc gọi: bảng `chat_calls`, báo chuông qua socket `chat` (type `call.*`), push FCM high-priority cho Android, APNs VoIP cho iOS, webhook LiveKit để chốt cuộc gọi. Web và app chỉ hiển thị, gọi REST rồi vào phòng LiveKit bằng token BE cấp.

**Tech Stack:** Laravel 8 (code phải chạy PHP 7.4: không `match`, enum, `readonly`), Redis, server_node socket.io 2.x, Nuxt 2 + `livekit-client`, Flutter + `livekit_client` + `flutter_callkit_incoming`, LiveKit server.

**Spec:** `HRM/.plans/agent-chat/chat/goi-thoai-video/design.md` (ĐÃ DUYỆT 25/11) · hạ tầng `yeu-cau-ha-tang.md`

**Phạm vi plan này:** GĐ0 (spike + hạ tầng) và GĐ1 (BE) viết chi tiết. GĐ2–GĐ5 mới chỉ là khung; sẽ viết chi tiết sau khi GĐ0 xác nhận thư viện chạy được trên Nuxt 2 / node 14 và trên Flutter hiện tại, vì kết quả spike có thể đổi cách làm FE và app.

**Nhánh:** api + client tách nhánh `gop_db-chat-goi-dien` từ `origin/gop_db`, worktree riêng (memory feature-moi-nhanh-rieng-merge-khi-user-bao). App: nhánh `feature/chat-goi-dien` từ `develop`. **Mỗi GĐ phải hỏi user riêng trước khi code**, nêu rõ repo · nhánh · file · migration nào chạy vào DB nào.

## Global Constraints
- Chỉ gọi trong hội thoại `direct`. Người gọi ≠ người nhận, cả 2 còn hoạt động (`EmployeeProfiles::activeIds` trả đủ 2).
- Mỗi người tối đa **1** cuộc ở `ringing|ongoing`. Người nhận đang bận thì trả `busy`, không tạo cuộc thứ 2.
- Đổ chuông **45s** rồi chốt `missed`. Mất kết nối quá **30s** thì chốt `ended` (LiveKit `departure_timeout: 30`).
- Push báo cuộc gọi **KHÔNG** đi qua `NotificationMuteService` hay cờ `muted` của hội thoại. Tin "Cuộc gọi nhỡ" thì đi luồng tin thường.
- Bật theo cấu hình `config/chat_call.php`: `CHAT_CALL_MODE=off|pilot|all` (mặc định `off`), `CHAT_CALL_PILOT_IDS=` (employees.id, phân tách bằng dấu phẩy). Chế độ `pilot` thì **cả 2 đầu** phải nằm trong danh sách.
- Không thêm mã quyền mới. Không dùng `mysql2`. Model mới `extends BaseModel`.
- Token LiveKit: JWT HS256 tự ký, TTL **2 giờ**, identity = `employees.id` dạng chuỗi, room = `chat_calls.room_name`.
- Thông báo (push nhỡ) theo `.claude/skills/notification-convention/SKILL.md`.
- Chỉ app TPE (flavor ETEK SOFTS `com.tanphat.soft.app` + dev `com.tanphat.erp.hrm.app`) bật VoIP / CallKit. Các flavor khác giữ nguyên.

## Review Focus
1. **Hai người gọi nhau cùng lúc:** chỉ 1 cuộc được tạo, lệnh còn lại nhận 423 (người gọi thứ 2 đã là callee của cuộc đang đổ chuông, FE hiện luôn cuộc gọi đến). Test: `test_hai_nguoi_goi_nhau_cung_luc_chi_mot_cuoc` (Task 3).
2. **Bắt máy cùng lúc trên 2 thiết bị của người nhận:** 1 thiết bị thắng, thiết bị kia nhận 409. Test: `test_bat_may_hai_thiet_bi_chi_mot_thang` (Task 4).
3. **Cúp máy tới sau khi job hết giờ đã chốt `missed`, hoặc webhook đến 2 lần:** trạng thái không đổi lại, chỉ có **1** tin lịch sử. Test: `test_chot_cuoc_goi_idempotent_chi_mot_tin` (Task 5).
4. **Người gọi tải lại trang hoặc tắt app khi đang đổ chuông:** BE không giữ chuông mãi; job 45s và webhook `room_finished` vẫn chốt được. Test: `test_nguoi_goi_roi_phong_khi_dang_do_chuong_thanh_huy` (Task 5).
5. **Push VoIP gửi nhầm môi trường** (máy TestFlight dùng production, máy debug dùng sandbox): gửi đúng host theo `apns_env`; token báo `BadDeviceToken` / `Unregistered` thì xoá. Test: `test_apns_chon_host_theo_moi_truong_va_xoa_token_hong` (Task 6).

---

## GĐ0 — Spike + hạ tầng (đồ bỏ, không merge)

### Task 0.1: Spike tương thích (scratchpad / nhánh nháp, không commit vào nhánh thật)
- [ ] Chạy `livekit-server --dev` trên máy local. Ghi lại cổng 7880/7881/UDP; xong việc thì tắt ngay.
- [ ] **Web:** trong một bản sao hrm-client, `npm i livekit-client@2`, dựng trang `/spike-call` nối phòng. Build bằng **node 14** (`npm run build`). Expected: build qua; nếu lỗi cú pháp thì thử `build.transpile: ['livekit-client']`. Ghi lại phiên bản chạy được.
- [ ] **App:** trong nhánh nháp TPE_APP, thêm `livekit_client` + `flutter_callkit_incoming`, kiểm `flutter pub get` và build debug iOS + Android, không xung đột với `socket_io_client 1.0.2` / `firebase_messaging 15.2.4`. Ghi lại phiên bản.
- [ ] **APNs:** kiểm PHP local và trên VPS có curl hỗ trợ HTTP/2 (`php -r 'var_dump(curl_version()["features"] & CURL_VERSION_HTTP2);'`). Không có thì phải tính tới gửi qua tiến trình node ở server_node.
- [ ] Gọi thử 1–1 giữa web spike và app spike trên mạng LAN. Ghi kết quả vào `spike.md`.

### Task 0.2: Hạ tầng prod (user làm với người phụ trách máy chủ)
- [ ] User gửi `yeu-cau-ha-tang.md`, nhận lại IP / SSH / tên miền.
- [ ] (Hỏi user trước) cài LiveKit + Caddy lên máy ảo, `livekit.yaml`: `rtc.port_range_start: 50000`, `port_range_end: 60000`, `tcp_port: 7881`, `turn.enabled: true`, `turn.domain: turn.eteksofts.com`, `turn.tls_port: 5349`, `udp_port: 3478`, `room.departure_timeout: 30`, `webhook.urls: [https://hrm.eteksofts.com/api/v1/assign/chat/calls/livekit-webhook]`.
- [ ] Kiểm từ 4G: `livekit-cli` nối được và có media. Ghi kết quả.
- [ ] User tạo APNs Auth Key (.p8) trên Apple Developer, bật Push Notifications cho `com.tanphat.soft.app` + `com.tanphat.erp.hrm.app`. Ghi Key ID và Team ID; file .p8 KHÔNG đưa vào git.

---

## GĐ1 — BE (hrm-api, `Modules/Assign`)

Chạy test: `cd hrm-api && php vendor/bin/phpunit Modules/Assign/Tests/Feature/Workspace/<File>.php`. Theo khuôn `ChatRealtimeTest`: `DatabaseTransactions`, fake `Redis::publish`, `Queue::fake()`.

### Task 1: Bảng, entity, cấu hình
**Files:**
- Create: `Modules/Assign/Database/Migrations/2026_11_30_000001_create_chat_call_tables.php` (3 bảng, có `hasTable` guard như các migration chat khác)
- Create: `Modules/Assign/Entities/Chat/ChatCall.php`, `ChatCallParticipant.php`, `ChatCallDevice.php`
- Create: `config/chat_call.php`
- Test: `Modules/Assign/Tests/Feature/Workspace/ChatCallConfigTest.php`

**Interfaces — Produces:**
- `ChatCall` const `MEDIA_AUDIO='audio'`, `MEDIA_VIDEO='video'`; `STATUS_RINGING|ONGOING|ENDED|MISSED|DECLINED|BUSY|CANCELLED|FAILED`; `ACTIVE_STATUSES = ['ringing','ongoing']`; `isActive(): bool`; quan hệ `participants()`, `conversation()`.
- `ChatCallParticipant` const role `caller|callee`, status `invited|ringing|joined|left|declined|missed`.
- `ChatCallDevice`: `employee_id`, `platform` (`ios`), `voip_token` (unique), `apns_env` (`sandbox|production`), `bundle_id`, `app_version`, `last_seen_at`.
- `config('chat_call')`: `mode`, `pilot_ids` (int[]), `ring_seconds` = 45, `livekit.url|key|secret`, `apns.key_id|team_id|key_path|bundle_ids` (map bundle → `topic` = bundle + `.voip`), `token_ttl` = 7200.
- `ChatCallAccess::enabledFor(int $employeeId): bool`, đặt trong `Modules/Assign/Services/Chat/Call/ChatCallAccess.php`.

- [ ] Test `test_che_do_off_khong_ai_duoc_goi`, `test_che_do_pilot_chi_nguoi_trong_danh_sach`, `test_che_do_all_moi_nguoi`. Dùng `config([...])` trong test.
- [ ] Chạy test: FAIL.
- [ ] Viết migration với cột như design §6.2. Index: `chat_calls(conversation_id,id)`, `chat_calls(status)`, `chat_call_participants(employee_id,status)`, unique `chat_calls.room_name`, unique `chat_call_devices.voip_token`. Viết entity, config, `ChatCallAccess`.
- [ ] Chạy migration vào DB local **(hỏi user, nêu tên file + DB)**, rồi chạy test: PASS.
- [ ] Commit `feat(chat-call): bảng + cấu hình cuộc gọi`.

### Task 2: Token LiveKit + xác thực webhook
**Files:** Create `Modules/Assign/Services/Chat/Call/LiveKitToken.php`; Test `Modules/Assign/Tests/Unit/Chat/LiveKitTokenTest.php`

**Produces:**
- `LiveKitToken::forJoin(string $room, int $employeeId, string $displayName): string` trả JWT HS256 với claims `iss`=api key, `sub`=(string)$employeeId, `name`, `nbf`, `exp`=now+`token_ttl`, `video`={`room`, `roomJoin`:true, `canPublish`:true, `canSubscribe`:true}.
- `LiveKitToken::verifyWebhook(string $authHeader, string $rawBody): bool`: kiểm chữ ký HS256 bằng secret, và claim `sha256` = base64(sha256(body)).

- [ ] Test: giải mã token (tách 3 phần, base64url) có đúng `video.room`, `sub`, `exp - nbf <= 7200`, chữ ký khớp `hash_hmac('sha256', ...)`. Webhook: đúng thì true; sửa 1 byte body thì false; sai secret thì false.
- [ ] FAIL → viết code (tự cài base64url + `hash_hmac`, không thêm gói) → PASS → commit.

### Task 3: Bắt đầu cuộc gọi
**Files:**
- Create `Modules/Assign/Services/Chat/Call/CallService.php`, `Modules/Assign/Http/Controllers/Api/V1/Chat/ChatCallController.php`, `Modules/Assign/Http/Requests/Chat/StartCallRequest.php`
- Modify `Modules/Assign/Routes/Chat/api.php`: nhóm mới `prefix v1/assign/chat/calls`, `auth:api`
- Create `Modules/Assign/Services/Chat/Call/CallSocket.php`
- Test `Modules/Assign/Tests/Feature/Workspace/ChatCallStartTest.php`

**Consumes:** `ConversationService::getOrCreateDirect(int $me, int $other)`, `ChatSocket::publish(array $employeeIds, array $payload)`, `LiveKitToken::forJoin`, `ChatCallAccess::enabledFor`.

**Produces:**
- `POST v1/assign/chat/calls` body `{employee_id:int, media:'audio'|'video'}`. Nhận `employee_id` thay cho `conversation_id`, để gọi được cả từ panel hồ sơ khi chưa có hội thoại.
  - 201 `{call: CallPayload, token:string, livekit_url:string}`
  - 409 `{status:'busy'}` khi người nhận bận (vẫn tạo bản ghi `busy` để có tin lịch sử cho người gọi)
  - 422: gọi chính mình / NV nghỉ / chưa bật
  - 423 khi người gọi đang có cuộc khác
- `CallService::start(int $me, int $other, string $media): array`. Khoá `Cache::store('redis')->lock('chat_call:start', 5)->block(3)` quanh đoạn kiểm bận + tạo.
- `CallPayload` = `{id, conversation_id, media, status, room_name, caller:{id,name,avatar}, callee:{…}, started_at, answered_at, ended_at, duration_sec}`, dựng bằng `CallService::payload(ChatCall $c): array`.
- `CallSocket::emit(array $employeeIds, string $type, array $call)` gửi `ChatSocket::publish($ids, ['type'=>$type, 'call'=>$call])`. Các type: `call.incoming`, `call.accepted`, `call.declined`, `call.cancelled`, `call.ended`, `call.missed`, `call.busy`.
- Sau commit: `CallSocket::emit([$other], 'call.incoming', …)`, `RingCallPush::dispatch($callId)->onQueue(env('CHAT_PUSH_QUEUE'))` (Task 6), `ExpireRingingCall::dispatch($callId)->delay(45)` (Task 5).

- [ ] Test: `test_goi_tao_cuoc_ringing_va_tra_token`, `test_goi_chinh_minh_422`, `test_chua_bat_che_do_422`, `test_nguoi_nhan_ban_tra_409_busy`, `test_hai_nguoi_goi_nhau_cung_luc_chi_mot_cuoc` (A đang ringing với B, B gọi A thì 423 vì B đã là callee của cuộc đang active), `test_bao_socket_call_incoming_cho_nguoi_nhan`.
- [ ] FAIL → code → PASS → commit.

### Task 4: Bắt máy / từ chối / huỷ / cúp
**Files:** Modify `CallService.php`, `ChatCallController.php`, routes; Test `ChatCallFlowTest.php`

**Produces:** `POST calls/{id}/accept` body `{device:'web'|'ios'|'android'}` · `POST calls/{id}/decline` · `POST calls/{id}/cancel` · `POST calls/{id}/hangup`. Chỉ thành viên cuộc gọi được gọi các API này (người khác 404). Đổi trạng thái bằng `UPDATE … WHERE status = <trạng thái mong đợi>` (atomic, xét số dòng bị ảnh hưởng). Sai trạng thái thì 409 kèm `call` hiện tại.
- accept: callee, `ringing`→`ongoing`, ghi `answered_at`, `answered_device`. Trả `{call, token, livekit_url}`. Socket `call.accepted` tới **mọi thiết bị của cả 2 người** (các thiết bị khác của callee tự tắt chuông). Đồng thời push hủy chuông iOS (Task 6 `RingCallPush::cancel`).
- decline: callee, `ringing`→`declined`. cancel: caller, `ringing`→`cancelled`. hangup: một trong 2, `ongoing`→`ended`, tính `duration_sec`.
- Mọi đường kết thúc đều gọi `CallService::finalize(ChatCall $c, string $status, string $reason): void`, idempotent, là nơi DUY NHẤT tạo tin lịch sử (Task 5).

- [ ] Test: `test_bat_may_chuyen_ongoing_tra_token`, `test_bat_may_hai_thiet_bi_chi_mot_thang` (accept 2 lần: lần 2 trả 409), `test_tu_choi`, `test_nguoi_goi_huy`, `test_cup_may_tinh_thoi_luong`, `test_nguoi_ngoai_cuoc_goi_404`, `test_huy_sau_khi_da_bat_may_409`.
- [ ] FAIL → code → PASS → commit.

### Task 5: Chốt cuộc gọi — job hết giờ, webhook, tin lịch sử
**Files:**
- Create `Modules/Assign/Jobs/Chat/ExpireRingingCall.php`
- Modify `CallService.php` (`finalize`)
- Modify `ChatMessage.php` (`const TYPE_CALL = 'call'`) và `ChatPresenter::messages` (trả `call` = meta cho type `call`)
- Controller `livekitWebhook`, route **không** `auth:api`
- Test `ChatCallFinalizeTest.php`

**Produces:**
- Tin `type='call'`, `sender_id = caller`, `body` = `Cuộc gọi thoại` / `Cuộc gọi video`, `meta={call_id, media, status, duration_sec}`. Tạo bằng `MessageService` cùng đường `touchConversation` + `dispatch('message.created')`, để đi luồng socket / chưa đọc / push tin thường. Có thêm method `MessageService::callRecord(ChatConversation $c, ChatCall $call): ChatMessage`. Ghi `chat_calls.message_id`.
- Push tin thường chỉ cần cho `missed|cancelled` (gửi tới callee, chữ "Cuộc gọi nhỡ"). Các trạng thái khác không push. Ghi rõ điều kiện này trong `PushChatMessage` (bỏ qua type `call` trừ khi meta.status ∈ missed/cancelled).
- `ExpireRingingCall($callId)`: nếu vẫn `ringing` thì `finalize(missed, 'timeout')`.
- Webhook: `room_finished` → cuộc `ringing` thành `cancelled`, cuộc `ongoing` thành `ended`. `participant_left` khi `ongoing` thì `ended`. Sai chữ ký thì 401. Luôn trả 200 khi đã xử lý xong hoặc không có gì để làm.
- `finalize` khoá dòng (`lockForUpdate`). Đã ở trạng thái kết thúc thì return luôn, không tạo tin thứ 2. Sau commit: `CallSocket::emit([caller, callee], 'call.<status>', …)` + `RingCallPush::cancel`.

- [ ] Test: `test_het_45_giay_thanh_missed_co_tin_nho`, `test_chot_cuoc_goi_idempotent_chi_mot_tin` (hangup rồi webhook rồi job: 1 tin), `test_nguoi_goi_roi_phong_khi_dang_do_chuong_thanh_huy`, `test_webhook_sai_chu_ky_401`, `test_tin_call_tinh_chua_doc_cho_nguoi_nhan`, `test_presenter_tra_call_meta`.
- [ ] FAIL → code → PASS → commit.

### Task 6: Đổ chuông app — FCM Android + APNs VoIP iOS + đăng ký thiết bị
**Files:**
- Create `Modules/Assign/Jobs/Chat/RingCallPush.php`, `Modules/Assign/Services/Chat/Call/ApnsVoipSender.php`
- Controller: `registerDevice` / `unregisterDevice`
- Test `ChatCallPushTest.php`

**Produces:**
- `POST calls/devices` `{voip_token, apns_env, bundle_id, app_version}` (upsert theo token, gán `employee_id` = người đang đăng nhập; token đã thuộc người khác thì chuyển chủ). `DELETE calls/devices/{token}`.
- `RingCallPush::handle()`:
  - Android: gọi `FCMService::sendMany` với 1 item: topic `FCM_TOPIC_PREFIX + employee_info_id` (lấy info id như `PushChatMessage::pushes()`), **chỉ `data`** (không `notification`), `android.priority=high`, `ttl=45s`, data `{kind:'call', type:'call.incoming', call_id, media, caller_name, caller_avatar}`. **Không** gọi `NotificationMuteService`. Nếu `sendMany` không cho đặt priority/ttl thì thêm tham số tuỳ chọn và hỏi user trước, vì đây là hàm dùng chung.
  - iOS: mọi `ChatCallDevice` của callee gửi `ApnsVoipSender::send($device, $payload)`.
- `RingCallPush::cancel(int $callId)`: gửi data `{type:'call.ended', call_id}` (Android) và VoIP push `{type:'call.ended'}` (iOS, app phải báo CallKit kết thúc ngay).
- `ApnsVoipSender::send(ChatCallDevice $d, array $payload): string` trả `ok|invalid|error`. Gửi HTTP/2 POST `https://api.push.apple.com/3/device/{token}` (sandbox: `api.sandbox.push.apple.com`), header `apns-push-type: voip`, `apns-topic: {bundle}.voip`, `apns-priority: 10`, `apns-expiration: 0`, `authorization: bearer <JWT ES256 ký bằng .p8, cache 50 phút>`. Dùng `Http::withOptions(['version' => 2.0])`. 410 hoặc `BadDeviceToken` / `Unregistered` thì xoá device.

- [ ] Test (dùng `Http::fake`): `test_apns_chon_host_theo_moi_truong_va_xoa_token_hong`, `test_push_cuoc_goi_bo_qua_tat_thong_bao`, `test_android_chi_data_priority_high`, `test_dang_ky_token_chuyen_chu`, `test_cancel_gui_call_ended`.
- [ ] FAIL → code → PASS → commit.

### Task 7: API phụ — config, cuộc đang diễn ra, lịch sử
**Files:** Modify controller + routes; Test `ChatCallQueryTest.php`

**Produces:**
- `GET calls/config` trả `{enabled: bool, livekit_url}`. FE và app dựa vào đây để hiện nút gọi.
- `GET calls/active` trả `{call: CallPayload|null, token?:string}`: cuộc `ringing` hoặc `ongoing` của tôi. Nếu là `ongoing` và tôi là thành viên thì cấp token mới, để vào lại sau khi tải lại trang.
- `GET calls?before_id=&limit=30` trả lịch sử của tôi (mới nhất trước), mỗi dòng `CallPayload + direction ('in'|'out') + missed: bool`. Phân trang theo con trỏ `id`, có index `chat_call_participants(employee_id, call_id)`.
- [ ] Test: `test_config_theo_che_do`, `test_active_tra_cuoc_dang_dien_ra_va_token`, `test_lich_su_phan_trang_con_tro`, `test_lich_su_khong_lo_cuoc_nguoi_khac`.
- [ ] FAIL → code → PASS → commit. Cuối GĐ1 chạy toàn bộ `Modules/Assign/Tests/Feature/Workspace/Chat*` để chắc không vỡ chat cũ.

---

## GĐ2–GĐ5 — khung (viết chi tiết sau GĐ0)
- **GĐ2 Web (hrm-client)** — chi tiết ở mục "GĐ2 — Web" bên dưới.
- **GĐ3a App — nâng thư viện (theo `spike.md`)**: `device_info_plus` → ^12.3.0, `connectivity_plus` → ^7.0.0, `dependency_overrides: pointycastle: ^4.0.0`; thêm `livekit_client 2.13.2` + `flutter_callkit_incoming 3.1.6`; thử đăng nhập giữ phiên cũ (token mã hoá) trên máy thật trước khi làm tiếp; đổi `NSMicrophoneUsageDescription` / `NSCameraUsageDescription` sang tiếng Việt đúng mục đích gọi điện. Đụng toàn app ⇒ hỏi riêng.
- **GĐ3 App khi đang mở (TPE_APP):**
  - Nghe socket `call.*`; màn cuộc gọi đến và màn đang gọi theo khuôn app; loa ngoài, đổi camera.
  - Tab **Cuộc gọi** dùng `GET calls`; thẻ tin `call` trong phòng chat. Chỉ flavor TPE.
- **GĐ4 App khi tắt / khoá máy:**
  - iOS: PushKit + CallKit (`flutter_callkit_incoming`), Background Modes `voip`, `audio`; đăng ký `calls/devices` kèm `apns_env` đúng bản build; bắt / từ chối từ màn CallKit; nhận `call.ended` thì kết thúc CallKit.
  - Android: FCM data handler nền → màn toàn màn hình (`USE_FULL_SCREEN_INTENT`, xin quyền trên Android 14); foreground service `phoneCall`.
  - Thử trên iPhone và Android thật.
- **GĐ5:** rehearsal trên dev (2 máy thật + web); deploy TPE ở `CHAT_CALL_MODE=pilot`; build TestFlight; đo tải LiveKit; user báo thì chuyển `all`.

---

## GĐ2 — Web (hrm-client) — giao diện phương án B (design §10, `mockup-web-v2.html`)

**Nhánh:** client `gop_db-chat-goi-dien` tách `origin/gop_db`, worktree `wt-goi-dien/hrm-client` (node_modules sao chép `cp -c`, KHÔNG symlink — cài `livekit-client` sẽ đụng repo chính). API dùng worktree `wt-goi-dien/hrm-api` (GĐ1). Hỏi riêng trước khi code + trước khi mở cổng chạy thử.
**Thư viện:** `livekit-client@2.23.0` (spike: build Nuxt 2 / webpack 4 không cần transpile).
**Kiểm:** Playwright 2 context (người gọi / người nhận) — máy này `getUserMedia` treo ⇒ `addInitScript` thay `getUserMedia` bằng luồng canvas + oscillator; LiveKit `--dev` local; queue `database` + worker (sync bỏ qua delay). Đo DOM (toạ độ thẻ nổi, z-index trên modal, số phần tử), không chỉ nhìn ảnh.

### Task 8: BE — 2 mục park + xem trước danh sách hội thoại
- accept() hẹn `CheckCallPresence` với `recheck=true`; `chat:calls-sweep` → `withoutOverlapping(5)`.
- `ChatPresenter` dòng xem trước hội thoại cho tin `call`: `📞 Cuộc gọi thoại` / `🎥 Cuộc gọi video nhỡ` (nhỡ theo góc nhìn người xem: người nhận + status missed|cancelled|busy).
- Test: sửa ca accept presence; ca preview cho người gọi / người nhận.

### Task 9: FE — API + store trạng thái cuộc gọi
- `utils/chat/callApi.js`: `config()`, `start(employeeId, media)`, `accept(id, device)`, `decline(id)`, `cancel(id)`, `hangup(id)`, `active()`, `history(beforeId)` — đọc `data.*` như chatApi.
- `store/call.js`: `phase` = idle | outgoing | incoming | connecting | ongoing; `call`, `minimized`, `micOn`, `camOn`, `quality`, `elapsed`. Nhận gói socket `chat` có `type` bắt đầu `call.` (nối ở `BasicSubsystem` cạnh `chat/applyEvent`): `call.incoming` ⇒ incoming (mọi tab); `call.accepted` mà `answered_device`/tab không phải mình ⇒ đóng thẻ; `call.ended|declined|cancelled|missed|busy` ⇒ dọn + thông báo đúng loại.
- Test: unit (jest nếu repo có, không thì kiểm qua e2e) cho bảng chuyển trạng thái.

### Task 10: FE — lớp LiveKit
- `utils/chat/callRoom.js` bọc `Room`: `join(url, token, {audio, video})`, `setMic`, `setCamera`, `leave()`; phát sự kiện: người kia vào/ra, `ConnectionQualityChanged` (⇒ "Mạng yếu"), `Reconnecting/Reconnected` (⇒ "Đang kết nối lại…"), mức âm thanh người nói (cho vòng sóng giọng nói).
- Lỗi quyền micrô/camera ⇒ thông báo "Trình duyệt đang chặn micrô" + huỷ/cúp cuộc qua API.

### Task 11: FE — giao diện cuộc gọi (phương án B)
- `components/chat/call/CallLayer.vue` gắn 1 lần ở `BasicSubsystem` (mọi trang): `CallIncomingCard.vue` (góc dưới phải, 3 nút tròn, nhạc chuông bằng WebAudio, tự đóng khi hết 45s / máy khác bắt), `CallWindow.vue` (thoại / video, thanh nút viên kính: Mic · Camera/Bật video · Thu nhỏ · Kết thúc; đồng hồ; chip Mạng yếu), `CallMini.vue` (viên ngang thoại / khung video kéo được), vòng sóng giọng nói.
- Thông báo trình duyệt khi tab ẩn: dùng lại `useSystemNotification` (GĐ39).
- z-index trên mọi modal/ngăn chat; `prefers-reduced-motion`.

### Task 12: FE — điểm vào + lịch sử
- `ChatPane` head: 2 `V2BaseIconButton` (ri-phone-line, ri-vidicon-line) qua slot/điều kiện hội thoại direct + `config.enabled`.
- `ChatProfileModal`: thêm hành động "Gọi thoại" / "Gọi video" cạnh "Nhắn tin".
- `ChatMessageItem`: thẻ `type === 'call'` (icon ô bo góc, nhỡ icon đỏ chữ xám, thời lượng "3 phút 25 giây", nút gọi lại).
- Dải "Vào lại" đầu khung chat khi `GET calls/active` có cuộc ongoing và trang chưa ở trong phòng.

### Task 13: e2e + đo DOM
- `e2e/tests/assign/chat-goi-dien.spec.ts` (serial, 2 context): bấm gọi ⇒ bên kia hiện thẻ ⇒ Nghe ⇒ cả 2 có track remote ⇒ Thu nhỏ / phóng to ⇒ Kết thúc ⇒ thẻ lịch sử đúng chữ; từ chối; hết 45s (rút ngắn `ring_seconds` qua .env thử) ⇒ "Cuộc gọi video nhỡ" + chưa đọc; người nhận bận ⇒ thông báo bận; chế độ off ⇒ không có nút. Ca không quyền: hội thoại nhóm không có nút.
- Chạy lại toàn bộ spec chat liên quan (chat-drawer, chat-panel-lien-he…) — đọc dòng tổng kết (serial ⇒ "did not run").

## Ngoài luồng / còn mở (ghi lại, chưa sửa — xử lý trước khi lên prod)
- Socket nằm trong topbar (BasicSubsystem) ⇒ trang không topbar (`/`, Việc của tôi, layout payroll…) không nhận cuộc gọi MỚI và sự kiện
  `call.*` trên web (cuộc đang gọi vẫn chạy; người gọi huỷ thì máy nhận đổ chuông tới hạn 50s rồi mới đối chiếu). Muốn sửa: tách socket ra
  plugin toàn app (đụng file dùng chung — hỏi user).
- BasicSubsystem không disconnect socket cũ khi đổi layout (có từ trước) ⇒ nhiều socket; gói call.* xử lý idempotent nên đúng, chỉ tốn.
- e2e chat-drawer N7 đỏ: race có từ trước — web gọi `/read` không gửi `message_id` (+ php -S 1 worker) ⇒ /read chậm đánh dấu luôn tin mới.
- Nhiều tab: tab 2 bấm "Vào lại" đá tab 1 khỏi phòng (trùng identity LiveKit) không báo — cân nhắc BroadcastChannel.
- `inset: 0` trong CSS cuộc gọi cần Chrome 87+/Safari 14.1+.
- Minor hoãn: preview BE dùng chuỗi status thay ChatCall::STATUS_*; thiếu test cancelled/declined phía người nhận; tin call vẫn có
  Trả lời/Cảm xúc/Ghim; dải Vào lại hiện ở mọi pane; lỗi mạng đúng lúc đăng xuất giữa cuộc gọi có thể hiện 1 toast chung.
- Deploy: migration BE trước FE; prod CACHE_DRIVER file 1 máy (khoá chat_call:start); worker chat-push numprocs=1; .env prod LIVEKIT_* +
  APNS_* + CHAT_CALL_MODE=pilot + CHAT_CALL_PILOT_IDS; webhook LiveKit → /api/v1/assign/chat/calls/livekit-webhook; build prod client
  bằng NODE_OPTIONS=--max-old-space-size=6000 (server bundle từng hết RAM khi chạy song song dev server).
- Dọn khi xong: worktree wt-goi-dien có `.env.goi-dien-test` / `.env.bak_truoc_goi_dien` (không commit).

### Checkpoint — 26/11/2026 (2)
Vừa hoàn thành:
- Web: z-index bề mặt cuộc gọi 9990 → 100002 (trên LoadingBar 100001, user chọn) — e2e chạy lại.
- GĐ3a app XONG (chưa commit): worktree `wt-tpe-app-goi-dien` nhánh `feature/chat-goi-dien` từ origin/develop 3b9d77f. device_info_plus 12.4.0, connectivity_plus 7.3.1, override pointycastle 4.0.0, livekit_client 2.13.2 (flutter_webrtc 1.6.3); analyze 173 info / 0 lỗi (= chuẩn); RECORD_AUDIO + MODIFY_AUDIO_SETTINGS chỉ ở flavor tpeProd/tpeDev/tpeLocal (đã kiểm manifest gộp: etek không có RECORD_AUDIO); Info.plist câu xin quyền micrô/camera tiếng Việt (Info.plist dùng chung mọi flavor iOS). APK tpeDev build qua; iOS chạy máy ảo qua `flutter run` (lệnh `flutter build ios --simulator` lỗi kiến trúc x86_64 của máy, không do code). Giữ phiên: test `encrypted_shared_preferences 2.0.0` lưu bằng pointycastle 3.9.1 đọc lại đúng bằng 4.0.0 + máy ảo mở bản mới vẫn đăng nhập sẵn.
- Ruling: KHÔNG thêm flutter_callkit_incoming ở GĐ3a — manifest của gói tự gộp USE_FULL_SCREEN_INTENT / FOREGROUND_SERVICE_PHONE_CALL / MANAGE_OWN_CALLS vào CẢ 14 app Android (Play bắt khai báo, có thể từ chối app không gọi điện) ⇒ GĐ4 phải thiết kế manifest theo flavor (tools:node="remove" ở main, khai lại ở flavor TPE) rồi mới thêm gói.
Bước tiếp theo: GĐ3 app khi đang mở (màn gọi + tab Cuộc gọi) — mockup app phương án B + plan chi tiết trước (không đụng source); dựng môi trường thử theo `chay-thu-local.md`.
Blocked: hạ tầng LiveKit prod + khoá APNs .p8 (user).

### Checkpoint — 26/11/2026 (3)
Vừa hoàn thành: user chốt nút "Gọi điện" (tel:) ở header phòng 1–1 THAY bằng Gọi thoại + Gọi video; gọi số chuyển vào bảng hồ sơ (nút "Gọi số"). Mockup app GĐ3 `mockup-app.html` (10 màn: phòng chat, cuộc gọi đến toàn màn, gọi đi, đang gọi thoại/video, thu nhỏ thoại/video, tab Cuộc gọi, hồ sơ, lỗi quyền micrô) — CHỜ user duyệt.
Bước tiếp theo: user duyệt mockup + các điểm tự chốt (cuộc gọi đến toàn màn; tab không số đỏ; BE thêm `missed=1` cho GET calls) → viết plan chi tiết GĐ3 (không đụng source).
Blocked: hạ tầng LiveKit prod + khoá APNs .p8 (user).

---

## GĐ3 — App khi đang mở (TPE_APP) — plan chi tiết (26/11, theo design §11 + `mockup-app.html`)

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development hoặc superpowers:executing-plans. Subagent chỉ viết code +
> `fvm dart analyze` + `fvm flutter test` — KHÔNG `make gen` / build / simulator (Quy tắc cứng TPE_APP; phiên chính làm).

**Goal:** gọi / nghe / thu nhỏ / lịch sử cuộc gọi thoại–video 1–1 trong app TPE khi app đang mở, khớp hành vi web GĐ2.
**Architecture:** gói socket `chat` có `type` `call.*` → `ChatEvent` mới `CallSignal` → `CallController` (singleton, máy trạng thái thuần
port từ web `utils/chat/callState.js`) → lớp `CallLayer` gắn ở `MaterialApp.builder` (cạnh `ChatBannerHost.app`) vẽ màn đến / đang gọi /
thu nhỏ; phòng LiveKit bọc trong `CallMedia` (interface) để test được không cần WebRTC.
**Tech:** Flutter 3.41.7 (fvm), livekit_client 2.13.2 (đã có), permission_handler 11.3.1 (đã có), thêm trực tiếp `wakelock_plus` (đang transitive)
+ gói nhạc chuông (xem T19 — hỏi khi xin phép code).
**Repo / nhánh:** TPE_APP worktree `wt-tpe-app-goi-dien` nhánh `feature/chat-goi-dien`; BE T14 ở `wt-goi-dien/hrm-api` nhánh `gop_db-chat-goi-dien`.
**Spec:** design.md §6.6 + §11, mockup-app.html; hành vi tham chiếu web: `wt-goi-dien/hrm-client` `store/call.js`, `utils/chat/callState.js`,
`utils/chat/callCard.js`, `components/chat/call/*`.

### Global Constraints
- Chỉ bật khi `BuildConfig.flavor.chatEnabled` (tpeLocal/tpeDev/tpeProd) VÀ `GET calls/config` trả `enabled: true`; 13 app khác không thấy gì.
- `device` gửi BE: `'ios'` | `'android'` (BE `AcceptCallRequest` chỉ nhận `web,ios,android`).
- Gói socket cuộc gọi: event `chat`, payload `{kind:'chat', type:'call.<x>', call:{…}}` — KHÔNG có `conversation_id` ở ngoài ⇒ phải rẽ nhánh
  TRƯỚC chỗ `_parseChat` bắt buộc `conversation_id` (chat_event.dart:36).
- `call` payload (CallService::payloads): id, conversation_id, media audio|video, status, room_name, call_uuid, caller{id,name,avatar},
  callee{…}, started_at, answered_at, ended_at, answered_device, duration_sec. History thêm `direction` in|out, `missed` bool.
- Chữ trên thẻ tin / lịch sử ĐÚNG như web `callCard.js` (vd "Cuộc gọi video nhỡ", "Người gọi đã huỷ", "Gọi lúc bạn đang bận", "3 phút 25 giây").
- Màu: nền `#123c74 → #0e2f5f → #0a1c3d`, đỏ `#e5484d`, xanh nghe `#1abc9c`, chữ phụ `#a8b8d0`; **tên người gọi / người nghe trên màn cuộc gọi màu TRẮNG `#fff`** (user chốt 26/11). Icon Material của app (Remix trong mockup chỉ để vẽ).
- Nút hộp thoại giữa màn: hành động trái, Đóng/Hủy phải; mọi nút có icon (skill app-ui-convention 1c).
- KHÔNG `dart format` file đang sửa dở; chỉ format file mới. Sửa `custom_view/`, `common_view/` ⇒ hỏi (plan này không cần đụng).
- Không push FCM thật khi thử (local `.env` CHAT_PUSH_ENABLED=false).

### Review Focus
- Đang gọi mà có cuộc khác tới: BE trả busy cho người gọi; app nếu vẫn nhận `call.incoming` khi phase ≠ idle ⇒ bỏ qua (test T17).
- Socket rớt rồi nối lại (máy ngủ, đổi mạng) ⇒ lỡ `call.accepted/ended` ⇒ `Reconnected` + hạn 50s đổ chuông phải gọi `reconcile()` (test T18).
- Bấm Nghe 2 lần / bấm Nghe đúng lúc người gọi huỷ ⇒ chỉ 1 request; 409/423 ⇒ dọn + toast đúng (test T18).
- Từ chối quyền micrô vĩnh viễn ⇒ không treo màn: huỷ/từ chối qua API + hộp thoại Mở Cài đặt (test T18 + kiểm tay T23).
- Đăng xuất / hết phiên giữa cuộc ⇒ `hangup` silent + rời phòng + dọn lớp (ChatHub.endSession) (test T18).

### Task 14: BE — lọc Nhỡ + đếm nhỡ hôm nay
**Files:** `Modules/Assign/Http/Controllers/Api/V1/Chat/ChatCallController.php` (history), `Services/Chat/Call/CallService.php` (history),
Test `Modules/Assign/Tests/Feature/Workspace/ChatCallQueryTest.php`.
- [ ] Test: `test_history_missed_filter_only_returns_callee_missed` (cuộc nhỡ/huỷ/bận phía người nhận có; cuộc mình gọi đi bị missed KHÔNG có);
  `test_history_first_page_has_missed_today` (`missed_today` = số cuộc nhỡ của mình từ 00:00 hôm nay; trang sau `before_id` không có khoá này).
- [ ] FAIL → code: validate `missed` `nullable|boolean`; `history(int $me, ?int $beforeId, int $limit, bool $missedOnly = false)` lọc
  `participant role=callee AND status IN MISSED_FOR_CALLEE`; trả thêm `missed_today` khi `$beforeId === null`. Có index `chat_call_participants(employee_id, call_id)` — kiểm migration, thiếu thì báo (không tự thêm migration).
- [ ] PASS + chạy `Modules/Assign/Tests/Feature/Workspace/ChatCall*`. Web không đổi (không dùng tham số mới).

### Task 15: App — model + API cuộc gọi
**Files:** Create `app/lib/ui/chat/call/call_models.dart`, `app/lib/data/.../app_server/chat_call_api_service.dart`;
Modify `chat_models.dart` (ChatMessage thêm `ChatCall? call` từ `j['call']`, getter `isCall => type == 'call' && call != null`);
Test `test/ui/chat/call/call_models_test.dart`, `test/ui/chat/call/chat_call_api_service_test.dart`.
**Produces:**
- `class ChatCallPerson {int id; String name; String? avatar}`; `class ChatCall {int id, conversationId; bool isVideo; String status, roomName, callUuid; ChatCallPerson caller, callee; DateTime? startedAt, answeredAt, endedAt; String? answeredDevice; int? durationSec; String? direction; bool missed; factory ChatCall.fromJson(Map)}` — parse phòng thủ như chat_models (`_int/_str`).
- `class CallJoin {ChatCall call; String token; String livekitUrl}`; `class CallHistoryPage {List<ChatCall> items; int? nextBeforeId; int? missedToday}`.
- `@LazySingleton() class ChatCallApiService` base `v1/assign/chat/calls`: `Future<({bool enabled, String livekitUrl})> config()`,
  `Future<CallJoin> start(int employeeId, {required bool video})`, `Future<CallJoin> accept(int id, String device)`, `Future<void> decline(int id)`,
  `cancel(int id)`, `hangup(int id)`, `Future<CallJoin?> active()`, `Future<CallHistoryPage> history({int? beforeId, bool missedOnly = false, int limit = 30})`.
  Lỗi HTTP để nguyên exception của `authAppServerClient` (caller đọc mã 409/422/423/503 + message như `ChatApiService`).
- [ ] Test (dùng `_FakeClient extends RestApiClient` như `chat_api_service_test.dart`): đúng path/method/body (`{employee_id, media:'video'}`,
  `{device:'ios'}`), `history(missedOnly:true)` gửi `missed=1`, parse đủ trường; JSON thiếu trường không ném.
- [ ] Implement → PASS → analyze sạch. (Phiên chính chạy `make gen` nếu có `@LazySingleton` mới.)

### Task 16: App — sự kiện socket `call.*`
**Files:** Modify `hub/chat_event.dart` (lớp `CallSignal extends ChatEvent {String type; ChatCall call}`; trong `parse('chat', p)`: `type` bắt đầu
`call.` và có `call.id` ⇒ `CallSignal`, đặt TRƯỚC kiểm `conversation_id`), `hub/chat_hub.dart` (`_dispatch`: `CallSignal` không hẹn refreshUnread, không `_syncCache`).
Test `test/ui/chat/chat_event_test.dart`, `chat_hub_test.dart`.
- [ ] Test: `parse('chat', {kind:'chat', type:'call.incoming', call:{id:5,…}})` ⇒ `CallSignal(type:'call.incoming')`; thiếu `call.id` ⇒ null;
  gói chat cũ không đổi. Hub: `FakeChatSocket.fire('chat', callPacket)` ⇒ `events` phát `CallSignal`, `fetchUnread` không bị gọi thêm.
- [ ] Implement → PASS.

### Task 17: App — máy trạng thái + chữ thẻ (hàm thuần)
**Files:** Create `app/lib/ui/chat/call/call_state.dart`, `call_text.dart`; Test `test/ui/chat/call/call_state_test.dart`, `call_text_test.dart`.
**Produces:**
- `enum CallPhase {idle, outgoing, incoming, connecting, ongoing}`; `class CallState {CallPhase phase; ChatCall? call; String? token; bool minimized, micOn, camOn, speakerOn, answeredHere, rejoinable; String quality /*good|poor|lost|reconnecting*/; DateTime? startedAt; copyWith}`; `const CallState.idle()`.
- `CallTransition? nextCallState(CallState s, CallSignal sig)` → `({CallState state, CallNotice? notice})`, port 1-1 `nextState` + `endNotice`
  của web (`answeredHere` = `tabAnswered`). `enum CallNoticeType {missed, noAnswer, declined, busy, ended}`.
- `({String title, String sub, bool miss}) callCardText(ChatCall c, {required bool isCaller})` port `callCardView`; `String formatCallDuration(int? s)`
  ("3 phút 25 giây", "45 giây", "1 giờ 2 phút"); `String callHistorySub(ChatCall c)` ("Thoại · 3 phút 25 giây", "Video · Nhỡ", "Thoại · Không trả lời", "Thoại · Đã huỷ").
- [ ] Test bảng (copy ca từ web): incoming khi idle ⇒ incoming; khi ongoing ⇒ null; accepted khi outgoing ⇒ connecting; accepted khi incoming &&
  !answeredHere ⇒ idle (máy khác nghe); ended khi ongoing ⇒ idle + notice ended; cancelled khi incoming ⇒ notice missed; gói cuộc khác ⇒ null.
  `callCardText` đủ 6 status × 2 phía như web.
- [ ] Implement → PASS.

### Task 18: App — CallController (điều phối)
**Files:** Create `app/lib/ui/chat/call/call_controller.dart`, `call_media.dart` (interface); Test `test/ui/chat/call/call_controller_test.dart`.
**Interfaces:**
- `abstract class CallMedia { Future<void> join(String url, String token, {required bool audio, required bool video}); Future<void> leave(); Future<void> setMic(bool on); Future<void> setCamera(bool on); Future<void> switchCamera(); Future<void> setSpeaker(bool on); Stream<CallMediaEvent> get events; /* peerJoined, peerLeft, quality(String), reconnecting, reconnected, peerSpeaking(bool), remoteVideo(bool) */ }`.
- `abstract class CallPermissions { Future<CallPermResult> request({required bool video}); Future<void> openSettings(); }` (`CallPermResult` = granted | audioOnly | denied | permanentlyDenied) — bản thật dùng permission_handler.
- `@LazySingleton() class CallController` : `ValueListenable<CallState> state`; `Stream<CallNotice> notices`; `bool get enabled`;
  `Future<void> init()` (config 1 lần/phiên, nghe `ChatHub.events`: `CallSignal` ⇒ `nextCallState`; `Reconnected` ⇒ `reconcile()`);
  `Future<bool> start(ChatPerson p, {required bool video})`, `accept({bool audioOnly = false})`, `decline()`, `cancel()`, `hangup()`,
  `toggleMic()`, `toggleCam()`, `toggleSpeaker()`, `switchCamera()`, `minimize()`, `restore()`, `Future<void> rejoin()`, `Future<void> reconcile()`,
  `Future<void> dispose()` (gọi từ `ChatHub.endSession`: đang gọi ⇒ hangup/cancel silent + leave).
- Hành vi chốt: xin quyền TRƯỚC khi gọi API (video mà camera bị chặn ⇒ gọi thoại + toast "Không dùng được camera, chuyển sang gọi thoại");
  bị chặn hẳn ⇒ không gọi `start` / nếu đang incoming thì `decline` + `CallNotice.permissionDenied` (UI mở hộp thoại ⑩). `accept` đặt
  `answeredHere=true` TRƯỚC request (gói socket có thể về trước). Hạn chót đổ chuông 50s (incoming/outgoing) ⇒ `reconcile()`. Peer rời phòng
  quá 30s ⇒ `hangup`. Kết thúc ⇒ notice + giữ màn "Cuộc gọi đã kết thúc · m:ss" 1,5s rồi idle. Speaker mặc định: thoại tắt, video bật.
  `start` khi phase ≠ idle hoặc đang `starting` ⇒ false (chống bấm 2 lần). Lỗi API 422 ⇒ toast câu lỗi đầu tiên (như `errMessage` web).
- [ ] Test (FakeApi + `_Hub` StreamController + FakeMedia + FakePerms, `fakeAsync`): luồng gọi đi → accepted → connecting → peerJoined ⇒ ongoing;
  nghe 2 lần chỉ 1 request; quyền denied khi incoming ⇒ decline đã gọi; `Reconnected` khi outgoing + active() trả ongoing ⇒ connecting;
  hết 50s + active() null ⇒ idle; dispose giữa cuộc ⇒ hangup + leave; `start` khi `enabled=false` ⇒ false không gọi API.
- [ ] Implement → PASS. `init()` gọi trong `ChatHub.startSession()`, `dispose()` trong `endSession()` (chỉ khi `chatEnabled`).

### Task 19: App — LiveKitCallMedia + nhạc chuông + giữ màn sáng
**Files:** Create `app/lib/ui/chat/call/livekit_call_media.dart`, `call_ringer.dart`; Modify `pubspec.yaml` (thêm trực tiếp `wakelock_plus`,
gói phát nhạc chuông lặp — đề xuất `audioplayers`, HỎI khi xin phép code), asset `assets/sounds/call_ring.mp3` + `call_ringback.mp3`.
- `LiveKitCallMedia implements CallMedia` bọc `Room` livekit 2.13.2: `RoomOptions(adaptiveStream: true, dynacast: true)`; map
  `ParticipantConnectedEvent/DisconnectedEvent`, `ConnectionQualityChangedEvent` (poor ⇒ 'poor', lost ⇒ 'lost'), `RoomReconnectingEvent`/`RoomReconnectedEvent`,
  `ActiveSpeakersChangedEvent`, `TrackSubscribedEvent` video ⇒ remoteVideo; loa: `Hardware.instance.setSpeakerphoneOn`; đổi camera:
  `LocalVideoTrack.switchCamera` / `restartTrack(CameraCaptureOptions(cameraPosition: …))`. Expose `VideoTrack? remoteTrack, localTrack` cho UI.
- `CallRinger`: `ringIncoming()` (chuông lặp + rung `HapticFeedback.vibrate` mỗi 1s), `ringback()` (tút chờ cho người gọi), `stop()`.
- Ngoài phạm vi GĐ3 (ghi lại, báo user): **cảm biến áp tai** — iOS do CallKit lo ở GĐ4; Android cần MethodChannel nhỏ ⇒ làm GĐ4.
- [ ] Không unit test (bọc thư viện native); kiểm ở T23. `fvm dart analyze` sạch.

### Task 20: App — lớp giao diện cuộc gọi (② ③ ④ ⑤ ⑥ ⑦ ⑩)
**Files:** Create `app/lib/ui/chat/call/ui/call_layer.dart` (gắn `my_app.dart:96–112` bọc ngoài `ChatBannerHost.app`), `call_incoming_view.dart`,
`call_window_view.dart` (thoại + video), `call_mini.dart` (viên thoại + khung video 112×168, kéo được, hít mép/góc), `call_voice_ring.dart`,
`call_glass_bar.dart`, `call_theme.dart` (màu §Global). Test `test/ui/chat/call/call_layer_test.dart`.
- Bố cục / chữ đúng mockup ①–⑩. Lớp vẽ trên mọi route bằng `Stack` + `Overlay` riêng; `PopScope` khi màn toàn phần: Back = thu nhỏ (KHÔNG
  `navigator.pop` — bẫy treo app, memory tpe-app-navigator-pop-trong-popscope-treo). Video: `VideoTrackRenderer` livekit; tự ẩn thanh nút 4s.
  Đang gọi: `WakelockPlus.enable()`; idle: disable. `prefers reduced motion` ⇒ `MediaQuery.disableAnimations` tắt sóng.
- Notice ⇒ `AppToast` ("Người nhận đang bận", "Không trả lời", "Đã từ chối cuộc gọi", "Cuộc gọi nhỡ từ …"); permissionDenied ⇒ `showAppConfirm`
  (title "Chưa cho phép dùng micrô", acceptText "Mở Cài đặt", cancelText "Đóng").
- [ ] Widget test (FakeController ValueNotifier): incoming audio có 2 nút, video có 3 (key `call_decline`, `call_accept_audio`, `call_accept`);
  bấm gọi đúng method; ongoing hiện đồng hồ `call_timer`; minimized ⇒ có `call_mini`, không có `call_window`; idle ⇒ SizedBox.shrink.
- [ ] Implement → PASS.

### Task 21: App — điểm vào (① ⑨) + thẻ tin + xem trước + dải Vào lại
**Files:** Modify `room/chat_room_page.dart:2360-2365` (thay `chat_call` bằng `chat_call_audio` + `chat_call_video`, chỉ khi `!space && other != null && ready && callController.enabled`; xoá `_call()` tel — chuyển sang profile sheet),
`info/profile_sheet.dart:205-250` (thêm Gọi thoại `chat_profile_call_audio` / Gọi video `chat_profile_call_video` khi controller.enabled và không phải chính mình; nút cũ đổi chữ "Gọi số" key giữ `chat_profile_call`, ẩn khi không có số),
`widget/message_bubble.dart` (nhánh `m.isCall` ⇒ `CallMessageCard` mới ở `call/ui/call_message_card.dart`: icon ô 38 bo 11, nhỡ đỏ, nút "Gọi lại" cùng loại),
`room/chat_room_page.dart` menu tin: tin call bỏ Sao chép / Sửa / Thu hồi / Tạo việc / Tạo vấn đề (như web),
`widget/conversation_row.dart:60` (`lastMessageType == 'call'` ⇒ giữ nguyên chữ BE, không tiền tố "Bạn:"),
`list/chat_list_page.dart` (dải "Đang gọi với … · Vào lại" khi `state.rejoinable`, key `call_rejoin`).
Test: `chat_room_page_actions_test.dart` (2 nút ở 1–1, 0 nút ở nhóm, 0 khi disabled), `message_bubble_call_test.dart`, `conversation_row_test.dart`.
- [ ] Test FAIL → implement → PASS; chạy lại toàn bộ `test/ui/chat/` (đổi header làm vỡ ca cũ tìm `chat_call`).

### Task 22: App — tab "Cuộc gọi" (⑧)
**Files:** Create `app/lib/ui/chat/call/ui/chat_calls_page.dart`; Modify `list/chat_list_page.dart:277-293` (tab calls ⇒ `ChatCallsPage` thay `ChatWipPage`, header dùng `_wipHeader` tiêu đề "Cuộc gọi").
Test `test/ui/chat/call/chat_calls_page_test.dart`.
- Chip Tất cả / Nhỡ (số = `missedToday`, ẩn khi 0); nhóm "HÔM NAY" / "HÔM QUA" / `dd/MM/yyyy`; dòng: avatar, tên (đỏ nếu `missed`), mũi tên
  `call_made`/`call_received` (đỏ khi nhỡ) + `callHistorySub`, giờ, nút gọi lại cùng loại; chạm dòng ⇒ mở `ChatRoomRoute(conversationId)`;
  cuộn cuối ⇒ `history(beforeId: nextBeforeId)`; kéo tải lại; rỗng "Chưa có cuộc gọi nào"; tải lại khi tab được chọn + khi có `CallSignal` kết thúc.
- [ ] Widget test (FakeCallApi): 2 nhóm ngày đúng thứ tự; bấm chip Nhỡ gọi `missedOnly:true`; tên nhỡ màu `#e5484d`; cuộn gọi trang 2 với `beforeId`.
- [ ] Implement → PASS → analyze.

### Task 23: Kiểm trên máy ảo + web (PHIÊN CHÍNH)
- Dựng môi trường theo `chay-thu-local.md` (LiveKit 7880, API :8090 `.env.goi-dien-test`, socket :8897, worker, Nuxt :3090) — hỏi user trước khi mở cổng.
- App flavor **tpeLocal** trỏ :8090/:8897 (tpeDev KHÔNG có socket — `socketUrl` null ⇒ không nhận cuộc gọi đến khi mở app; ghi vào "còn mở" cho GĐ5).
- Kịch bản (skill app-simulator-test, step.sh): web gọi app (thoại/video) ⇒ màn ② ⇒ Nghe ⇒ đàm thoại 2 chiều ⇒ thu nhỏ ⇒ sang phân hệ khác ⇒ phóng to
  ⇒ Kết thúc ⇒ thẻ tin + tab Cuộc gọi đúng chữ; app gọi web; từ chối; hết 45s ⇒ nhỡ; đang gọi mà người thứ 3 gọi ⇒ bận; tắt quyền micrô ⇒ ⑩;
  tắt Wi-Fi 10s giữa cuộc ⇒ "Đang kết nối lại…"; kill app giữa cuộc ⇒ mở lại có dải Vào lại. Đo khung bằng `mobile_list_elements_on_screen` (toạ độ nút, mini không đè tab bar).
- Máy ảo iOS không có camera ⇒ video thử bằng Android emulator (camera ảo) hoặc iPhone thật của user.

### Đã chốt khi xin phép (26/11)
- Nhạc chuông: gói `audioplayers`; âm thanh tự chọn loại miễn phí bản quyền (ghi nguồn + giấy phép vào plan khi thêm).
- Tên người trên màn cuộc gọi màu trắng.
- Cảm biến áp tai dời sang GĐ4 (đã nêu trong mockup là GĐ3).

### Checkpoint — 26/11/2026 (4)
Vừa hoàn thành: user DUYỆT mockup-app + 3 điểm tự chốt; design §11; plan chi tiết GĐ3 (Task 14–23) ở trên.
Bước tiếp theo: user xem plan + cho phép code (repo TPE_APP feature/chat-goi-dien + hrm-api gop_db-chat-goi-dien T14) + chọn gói nhạc chuông.
Blocked: hạ tầng LiveKit prod + khoá APNs .p8 (user).

### Checkpoint — 26/11/2026 (5)
Vừa hoàn thành: GĐ3 Task 14–22 code xong qua SDD (mỗi task có review + vòng sửa; duyệt tổng opus + 1 lượt sửa, re-review sạch). STAGED, CHƯA commit:
- hrm-api `wt-goi-dien/hrm-api` (gop_db-chat-goi-dien): T14 `missed=1` + `missed_today` (ChatCallQueryTest 8/8).
- TPE_APP `wt-tpe-app-goi-dien` (feature/chat-goi-dien): lib/ui/chat/call/** (models, API, state, controller, media LiveKit, ringer+wakelock, UI layer, tab Cuộc gọi, thẻ tin), sửa chat_event/chat_hub/chat_models/chat_room_page/profile_sheet/message_bubble/message_actions_sheet/conversation_row/chat_list_page/my_app/main/user_repository_impl, assets/sounds (tự tạo bằng ffmpeg), pubspec (+audioplayers 6.7.1, wakelock_plus). make gen đã chạy (di.config.dart ×3 staged; app_router.gr.dart trả về HEAD vì build_runner lỗi CÓ TỪ TRƯỚC ở chatFilePickNotice).
- Test: test/ui/chat + app_test +774 −4 (4 ca đỏ cũ: chat_list_tabs "chạm Cá nhân", workspace_info CH-15 ×3); analyze toàn app 0 error 0 warning.
- Sổ SDD: wt-tpe-app-goi-dien/.superpowers/sdd/plan/progress.md (rulings + minor deferred).
Đang làm dở: —
Bước tiếp theo: (1) user quyết: cảm biến áp tai GĐ3 hay GĐ4; nút gọi số header khi tính năng tắt; câu xin quyền micrô Info.plist dùng chung 14 app; (2) T23 kiểm máy ảo + web (hỏi mở cổng :3090/:8090/:8897/LiveKit 7880) — kiểm micrô iOS lúc bấm Nghe, Back Android 16, bảng hồ sơ 5 ô, tút chờ iOS.
Blocked: hạ tầng LiveKit prod (đã SSH host KVM etekserver; chờ user: VPS dư nào + cho kiểm tường lửa CMC; phương án 1 IP: nginx host proxy call.eteksofts.com → VM:7880, DNAT UDP 7882/3478 + TCP 7881/5349) + khoá APNs .p8.

### Task 24 (bổ sung 26/11 — user chốt 1a/2a/3a, CHỜ cho phép code)
- 1a: `lib/ui/chat/call/call_proximity.dart` (MethodChannel `tpe/call_proximity`: enable/disable) + native iOS `ios/Runner/AppDelegate.swift` (`UIDevice.current.isProximityMonitoringEnabled`) + Android `MainActivity.kt` (WakeLock `PROXIMITY_SCREEN_OFF_WAKE_LOCK`; cần quyền `WAKE_LOCK` — manifest main CHƯA có ⇒ khai chỉ ở 3 manifest flavor TPE như RECORD_AUDIO). Controller bật khi phase ongoing/connecting + !isVideo + !speakerOn, tắt khi khác. Test controller với fake.
- 2a: chat_room_page header: `_canCall` false VÀ tính năng tắt ⇒ hiện lại nút tel (key `chat_call`, gọi số công việc như cũ); tính năng bật ⇒ 2 nút gọi. Cập nhật test.
- 3a: `ios/Runner/Info.plist` NSMicrophoneUsageDescription = "Cho phép dùng micrô để gọi thoại và ghi âm trong ứng dụng".

### Task 23 — kết quả kiểm máy ảo iOS + web (26/11, phiên chính)
Môi trường: LiveKit 7880 (`livekit-local.yaml` — PHẢI đặt `rtc.node_ip` = IP LAN hiện tại: UDP mux chỉ nghe ở IP LAN, auto-detect lấy IP cũ ⇒ web ICE failed, BE chốt cuộc ⇒ app rời phòng; đã ghim 192.168.120.29), API :8090 `.env.goi-dien-test`, socket :8897 (app tpeLocal dùng socket cố định :8895 — đang có tiến trình cũ của worktree wt-panel-lien-he chạy, cùng Redis nên vẫn nhận call.*), worker, Nuxt :3090; app tpeLocal trên iPhone 18 Pro máy ảo (`--dart-define=APP_API_BASE_URL=http://127.0.0.1:8090/api/`), tài khoản app = NV 13; web = NV 24 (Playwright headless + micrô giả, script ở scratchpad).
ĐẠT:
- Web gọi → app: màn ② đổ chuông (thoại 2 nút; video 3 nút Từ chối · Nghe thoại · Nghe), tên trắng, hiện đè cả bottom sheet đang mở; độ trễ ~2–3s.
- Hộp xin quyền micrô iOS đúng câu mới (3a). Nghe ⇒ ④ đồng hồ chạy, 2 chiều active (LiveKit: 24 + 13 participant active), web đồng hồ chạy.
- Loa ngoài bật (nút trắng). Thu nhỏ ⇒ viên nổi (y 729–771, tab đáy y 792 ⇒ không đè); vào phòng 1–1 lúc bận: header chỉ ⓘ, thẻ tin không có "Gọi lại"; chạm viên ⇒ phóng to, đồng hồ tiếp tục.
- App Kết thúc ⇒ "Cuộc gọi đã kết thúc · 1:02" rồi đóng; web đóng cửa sổ; thẻ tin "1 phút 8 giây"; header hiện lại 2 nút gọi; "Gọi lại" hiện.
- App gọi web (nút header) ⇒ web nghe ⇒ 2 chiều, vòng sóng xanh khi bên kia nói. App kết thúc ⇒ web đóng.
- Hết giờ đổ chuông ⇒ cuộc nhỡ: tab Cuộc gọi "Thoại · Nhỡ" tên đỏ, giờ 14:04 đúng giờ VN, chip Nhỡ = 1, tab Chat có số chưa đọc. Thẻ "Cuộc gọi thoại nhỡ · Người gọi đã huỷ".
- App Từ chối cuộc video ⇒ BE `declined`, app về màn trước.
- Thẻ tin của mình nền xanh lá bên phải; nhóm không có nút gọi; bảng hồ sơ 5 ô (Nhắn tin · Gọi thoại · Gọi video · Gọi số · Email) nhãn đủ chữ ~65px/ô.
- Bật video trên máy ảo (không có camera) ⇒ toast "Chưa cho phép dùng camera", cuộc thoại giữ nguyên.
- Build APK tpeDev debug OK (Kotlin MainActivity mới biên dịch được); Xcode build OK (AppDelegate.swift).
CHƯA KIỂM (cần máy thật / Android): gọi video có hình (máy ảo không camera), cảm biến áp tai (1a), Back Android 16, phiên âm thanh iOS máy thật (micrô sau khi Nghe, tút chờ), tai nghe Bluetooth.
Ghi nhận nhỏ (chưa sửa): bấm gọi ~1s chưa thấy màn ③ (chờ API mới đổi màn); nhãn trợ năng nút bị lặp ("Nghe\nNghe"); toast đè chip đồng hồ trên màn gọi.

### Task 25 (26/11 — user cho phép 'làm'): 3 điểm nhỏ sau T23
- [ ] Bấm gọi ⇒ hiện ngay màn ③ "Đang kết nối…" (phase outgoing tạm, call null/peer từ ChatPerson) trước khi API start trả về; API lỗi/chặn ⇒ đóng màn + thông báo như cũ (call_controller.dart + test).
- [ ] Nhãn trợ năng nút không lặp ("Nghe\nNghe") — call_incoming_view.dart, call_glass_bar.dart (+ test semantics).
- [ ] Toast không đè chip đồng hồ màn gọi toàn màn — call_layer.dart; KHÔNG sửa AppToast (widget chung) — cần thì dừng hỏi.
- [x] Task 25 xong (review opus + 1 vòng sửa). Kiểm máy ảo: bấm gọi ⇒ màn "Đang kết nối…" hiện ngay (icon thoại, chỉ nút Huỷ); nhãn trợ năng 1 lần; toast "Chưa cho phép dùng camera" y 119–139 dưới chip đồng hồ y 79–94.

### Sửa lỗi app tắt khi GỌI ĐI trên iOS (26/11, sau T25)
- Triệu chứng: ~9s sau khi app gọi đi, iOS huỷ app — log `[com.apple.coreaudio] Initialize: RPC timeout. Apparently deadlocked. Aborting now` (2/2). Gọi đến không bị.
- Chứng minh: tắt tút chờ (thử nghiệm tạm, đã gỡ) ⇒ sống >29s.
- Sửa (review opus Đạt): người gọi chỉ vào phòng LiveKit khi sang connecting (accepted / reconcile / Vào lại), chờ `ringer.stop(joining:true)` xong mới join. Kiểm máy ảo: app gọi web 37s, 2 bên active, không tắt.
- Đổi hành vi phụ (báo user): app người gọi bị tắt lúc đang đổ chuông ⇒ bên nhận ghi "nhỡ" sau 45s (trước: "Người gọi đã huỷ" sau ~30s); vào phòng lỗi giờ xảy ra sau khi bên kia đã nghe ⇒ hangup.
- Minor deferred: `await` dừng chuông chưa có timeout (audioplayers treo ⇒ kẹt connecting tới BE ~60–90s); thiếu ca test bấm mic lúc join đang chạy; ca thiếu livekit_url chưa kiểm không có ringback.

### Checkpoint — 26/11/2026 (6)
Vừa hoàn thành: Task 24, Task 25, sửa lỗi gọi đi iOS — tất cả STAGED chưa commit (TPE_APP wt-tpe-app-goi-dien). Hạ tầng: `ha-tang-lenh.md` (IP 124.158.4.23 ⇒ VM tanphat_hrm-base .104) chờ user duyệt "chạy" + DNS call./turn. → .23.
Đang làm dở: môi trường thử local vẫn chạy (:3090/:8090/:8897/LiveKit 7880, worker, app máy ảo) — tắt theo PID + trả .env hrm-api khi user báo.
Bước tiếp theo: user duyệt ha-tang-lenh.md ⇒ chạy mục 1–3; kiểm máy thật (video, áp tai, Back Android 16, âm thanh iOS); GĐ4.
Blocked: DNS + duyệt lệnh máy chủ; khoá APNs .p8.

---

## GĐ4 — App khi tắt / chạy nền / khoá máy + web khi ở tab khác — plan chi tiết (26/11, design §12 + `mockup-app-gd4.html`, user DUYỆT)

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development hoặc superpowers:executing-plans. Subagent TPE_APP chỉ
> viết code + `fvm dart analyze` + `fvm flutter test` — KHÔNG `make gen` / build / chạy máy (phiên chính làm). Native (Swift/Kotlin) không có
> unit test ⇒ phiên chính build + thử máy thật ở T35.

**Goal:** đổ chuông + nghe máy khi app tắt / chạy nền / khoá máy (iOS CallKit + VoIP push, Android full-screen + FCM data), giữ tiếng và có đường quay lại
khi rời app (iOS CallKit, Android dịch vụ nền + PiP), logo công ty trên màn cuộc gọi; web: thông báo cuộc gọi có nút Nghe / Từ chối, tiêu đề tab
nhấp nháy, logo cổng.
**Architecture:** BE GĐ1 đã gửi push đổ chuông / dừng chuông (`RingCallPush`: FCM data topic + APNs VoIP). App thêm lớp **CallPush** (nhận + phân tích
payload) và 2 cầu nối nền tảng sau interface để test được: `CallKitBridge` (iOS, `flutter_callkit_incoming` 3.1.6 — chỉ dùng phần CallKit/PushKit) và
`CallAndroidBridge` (MethodChannel `tpe/call_android`: thông báo toàn màn hình qua `flutter_local_notifications`, dịch vụ nền, PiP, hiện trên màn khoá).
`CallController` (GĐ3) vẫn là nguồn trạng thái duy nhất trong app: cầu nối chỉ đẩy sự kiện vào controller và vẽ theo `state`.
**Tech:** Flutter 3.41.7 (fvm), livekit_client 2.13.2, flutter_callkit_incoming 3.1.6 (spike GĐ0 đã pub get + build OK), firebase_messaging 15.2.4,
flutter_local_notifications 19.4.2 (đã có). Web Nuxt 2, service worker `/sw.js` (GĐ39).
**Repo / nhánh:** TPE_APP `wt-tpe-app-goi-dien` `feature/chat-goi-dien`; hrm-api + hrm-client `wt-goi-dien` `gop_db-chat-goi-dien`. Mọi thay đổi GĐ3 đang
STAGED chưa commit ⇒ GĐ4 làm chồng lên, review package dựng bằng git tree hash như GĐ3.
**Spec:** design.md §12 (+ §6.6, §11), mockup-app-gd4.html (①–⑫, Ⓦ1–Ⓦ3).

### Global Constraints
- Chỉ flavor TPE (`tpeLocal` com.tanphat.app · `tpeDev` com.tanphat.erp.hrm.app · `tpeProd` com.tanphat.soft.app) có VoIP / CallKit / quyền Android
  mới / logo Tân Phát. 13 flavor khác build như cũ: Info.plist chung KHÔNG được có `voip`/`audio` cố định; quyền Android chỉ khai ở 3 manifest flavor TPE.
- Payload push (BE `RingCallPush`, mọi giá trị là chuỗi): `kind:'call'`, `type:'call.incoming'|'call.ended'`, `call_id`, `call_uuid`, và với incoming:
  `media audio|video`, `caller_id`, `caller_name`, `caller_avatar`. iOS VoIP: các khoá nằm ở gốc JSON (cạnh `aps` rỗng). Android FCM: `RemoteMessage.data`.
- iOS: mỗi VoIP push PHẢI báo CallKit ngay trong handler native (kể cả `call.ended`: không có cuộc khớp `call_uuid` ⇒ báo rồi kết thúc liền).
  CallKit UUID = `call_uuid`. `includesCallsInRecents = false`. Nhạc chuông CallKit `call_ring.caf` ≤ 30 giây. Tên hiển thị = `caller_name`; dòng hệ thống
  "ETEK SOFTS Âm thanh/Video" do iOS tự ghép từ tên app + `hasVideo`.
- Android: chuông + rung theo `CallRinger` GĐ3; thông báo cuộc gọi đến `category=call`, `fullScreenIntent`, `ongoing`, `timeoutAfter 45000`, kênh riêng
  `tpe_call_incoming` (importance max, âm thanh chuông app); dịch vụ nền `foregroundServiceType="microphone|camera"` (KHÔNG `phoneCall` — cần MANAGE_OWN_CALLS).
- Đổ chuông 45s, BE chốt missed (không đổi). Đăng ký VoIP token: `POST calls/devices {voip_token, apns_env sandbox|production, bundle_id, app_version}`;
  `apns_env` = `sandbox` khi `kDebugMode` hoặc flavor tpeLocal, còn lại `production`. Đăng xuất ⇒ `DELETE calls/devices/{token}` trước API logout.
- Chữ đúng mockup: "Camera tạm dừng"; thông báo Android "Cuộc gọi thoại đến" / "Cuộc gọi video đến", "Cuộc gọi đang diễn ra", nút "Từ chối" / "Nghe" /
  "Tắt mic" / "Kết thúc"; hộp ⑪ "Nhận cuộc gọi khi khoá máy" [Mở Cài đặt | Để sau]; web "📞 {tên} đang gọi thoại/video cho bạn", tab "📞 Cuộc gọi đến…",
  dải nhắc "Bật thông báo để không bỏ lỡ tin nhắn và cuộc gọi".
- Logo app: `assets/images/tanphat_logo_2026_vector.svg` tô trắng (`ColorFilter` srcIn #fff), rộng 220, opacity .85, ở khoảng trống giữa khối tên và cụm nút,
  chỉ màn nền navy không có hình video. Logo web: `master-settings?category=logo` + CSS `filter: invert(1) grayscale(1) brightness(1.6); mix-blend-mode: screen; opacity:.85`.
- Không push FCM / APNs thật tới người thật khi thử: local `CHAT_PUSH_ENABLED` / pilot chỉ NV thử (memory rehearsal-gui-push-that).
- Quy tắc TPE_APP: không `dart format` file đang sửa dở; sửa `custom_view/`, `common_view/` ⇒ hỏi.

### Review Focus
1. **Push dừng chuông tới trước / cùng lúc push đổ chuông** (mạng chậm, FIFO lệch): máy không được đổ chuông mãi — iOS native nhớ `call_uuid` đã kết thúc
   (60s) và báo-rồi-kết-thúc nếu incoming tới sau; Android huỷ thông báo theo `call_id` và bỏ incoming tới sau ended. Test: `test_ended_truoc_incoming_khong_do_chuong` (T28).
2. **Vừa có socket `call.incoming` vừa có push** khi app đang mở: chỉ 1 chuông, 1 màn (iOS: CallKit; Android: màn app). Test: `test_socket_va_push_cung_cuoc_chi_mot_man` (T29, T31).
3. **Nghe từ CallKit / thông báo khi app khởi động lạnh, chưa có ChatHub/config**: controller phải nhận lệnh nghe đang chờ, chờ init xong mới `accept`; quá 10s
   không xong ⇒ kết thúc CallKit + toast. Test: `test_nghe_tu_callkit_truoc_khi_init_xong` (T29).
4. **Phiên đăng nhập hết khi bấm Nghe từ push**: không treo màn CallKit / thông báo — kết thúc ngay, BE tự chốt nhỡ. Test: `test_nghe_khi_het_phien_ket_thuc_callkit` (T29), `test_android_nghe_khong_co_token` (T31).
5. **Rời app khi đang gọi video trên iOS rồi quay lại**: camera tự bật lại đúng camera trước/sau cũ, KHÔNG bật nếu trước đó mình tự tắt camera. Test: `test_tam_dung_camera_khi_nen_chi_bat_lai_neu_tu_dong_tat` (T30).

### Task 26: BE — topic tpeLocal + quyền cập nhật thuộc tính trong token
**Files:** `config/chat_call.php` (`$bundles` thêm `'com.tanphat.app'`), `Modules/Assign/Services/Chat/Call/LiveKitToken.php` (`forJoin` grant thêm
`'canUpdateOwnMetadata' => true`), Test `Modules/Assign/Tests/Feature/Workspace/ChatCallConfigTest.php` (+ test token nếu có sẵn file test LiveKitToken).
- [ ] Test: `test_register_device_chap_nhan_bundle_tpe_local` (POST devices bundle `com.tanphat.app` ⇒ 200, topic `com.tanphat.app.voip`);
  `test_token_join_co_quyen_cap_nhat_thuoc_tinh` (giải JWT `forJoin` ⇒ `video.canUpdateOwnMetadata === true`, vẫn chỉ đúng 1 room).
- [ ] FAIL → sửa → PASS + chạy lại `Modules/Assign/Tests/Feature/Workspace/ChatCall*`.
- [ ] `.env.example` thêm mẫu `APNS_KEY_ID=`, `APNS_TEAM_ID=54UWG4H5CH`, `APNS_KEY_PATH=storage/app/apns/AuthKey.p8` (giá trị thật user cấp, KHÔNG commit .p8).

### Task 27: App — gói + cấu hình nền tảng theo flavor
**Files:** `pubspec.yaml` (+ `flutter_callkit_incoming: 3.1.6`), `ios/Runner.xcodeproj/project.pbxproj` (Run Script phase mới "TPE call background modes" SAU
"Process Info.plist"/trước Embed), `ios/Runner/call_ring.caf` (từ `assets/sounds/call_ring.mp3`, cắt 30s, `afconvert -f caff -d LEI16`), 3 manifest TPE
(`android/app/src/tpe{Local,Dev,Prod}/AndroidManifest.xml`).
- iOS script: nếu `PRODUCT_BUNDLE_IDENTIFIER` ∈ {com.tanphat.app, com.tanphat.erp.hrm.app, com.tanphat.soft.app} ⇒ PlistBuddy thêm `voip` và `audio` vào
  `UIBackgroundModes` của `${TARGET_BUILD_DIR}/${INFOPLIST_PATH}` (bỏ qua nếu đã có). Flavor khác không đổi. `aps-environment` đã có trong Runner.entitlements.
- Android TPE manifest thêm: `USE_FULL_SCREEN_INTENT`, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_MICROPHONE`, `FOREGROUND_SERVICE_CAMERA`, `POST_NOTIFICATIONS`;
  `<activity android:name=".MainActivity" android:supportsPictureInPicture="true" android:showWhenLocked="false" tools:node="merge"/>` (bật màn khoá bằng code,
  không cố định); `<service android:name=".CallForegroundService" android:foregroundServiceType="microphone|camera" android:exported="false"/>`.
- [ ] Phiên chính kiểm: `flutter build ios --flavor tpeLocal` ⇒ Info.plist trong .app có `voip`,`audio`; `--flavor etek` ⇒ KHÔNG có. `aapt dump xmltree`
  APK tpeDev có các quyền trên, APK etek không có. Ghi kết quả vào ledger.

### Task 28: App — CallPush: phân tích payload + đăng ký thiết bị
**Files:** Create `app/lib/ui/chat/call/call_push.dart`; Modify `chat_call_api_service.dart` (+ `registerDevice`, `unregisterDevice`),
`user_repository_impl.dart` (logout: `CallPush.beforeLogout()` cạnh `CallController.beforeLogout()`);
Test `test/ui/chat/call/call_push_test.dart`, `chat_call_api_service_test.dart`.
**Produces:**
- `class CallPushPayload {String type /*call.incoming|call.ended*/; int callId; String callUuid; bool isVideo; int? callerId; String callerName; String? callerAvatar;
  static CallPushPayload? tryParse(Map<String, dynamic> data)}` — null khi `kind != 'call'`, thiếu `call_id`/`call_uuid`, type lạ.
- `class EndedCallMemo {void mark(String uuid); bool wasEnded(String uuid)}` nhớ 60s (đồng hồ tiêm được).
- `ChatCallApiService.registerDevice({required String voipToken, required String apnsEnv, required String bundleId, String? appVersion})` ⇒ `POST v1/assign/chat/calls/devices`;
  `unregisterDevice(String token)` ⇒ `DELETE v1/assign/chat/calls/devices/{Uri.encodeComponent(token)}`.
- `@LazySingleton() class CallPush` : `Future<void> onVoipToken(String token)` (đăng ký nếu khác token đã gửi trong phiên; lỗi ⇒ thử lại lần init sau),
  `static Future<void> beforeLogout()` (gỡ token đã gửi, timeout 3s, lỗi bỏ qua), `String apnsEnv()` theo Global Constraints.
- [ ] Test: `tryParse` đủ trường + chuỗi số ⇒ int; thiếu `call_uuid` ⇒ null; `kind:'chat'` ⇒ null. `test_ended_truoc_incoming_khong_do_chuong`:
  `mark(uuid)` rồi `wasEnded(uuid)` true, sau 61s false. API: đúng path/method/body; token có ký tự đặc biệt được mã hoá. `onVoipToken` gọi 1 lần cho cùng token.
- [ ] Implement → PASS → analyze.

### Task 29: App iOS — CallKit cho mọi cuộc gọi (đến + đi) + PushKit
**Files:** Create `app/lib/ui/chat/call/call_kit_bridge.dart` (interface + bản thật bọc `FlutterCallkitIncoming`); Modify `call_controller.dart`,
`ui/call_layer.dart` (iOS: không vẽ `CallIncomingView` khi phase incoming — CallKit lo), `call_ringer.dart` (iOS: `ringIncoming` không phát — CallKit đổ chuông),
`ios/Runner/AppDelegate.swift` (PKPushRegistry + `CallkitIncomingAppDelegate`); Test `test/ui/chat/call/call_controller_callkit_test.dart`.
**Interfaces:**
- `abstract class CallKitBridge { Future<void> showIncoming(CallPushPayload p); Future<void> startOutgoing({required String uuid, required String name, required bool video});
  Future<void> setConnected(String uuid); Future<void> setMuted(String uuid, bool muted); Future<void> end(String uuid); Future<List<String>> activeUuids();
  Stream<CallKitAction> get actions; Future<String?> voipToken(); }`
- `sealed class CallKitAction` : `CallKitAccept(String uuid)`, `CallKitDecline(String uuid)`, `CallKitEnded(String uuid)`, `CallKitMute(String uuid, bool muted)`,
  `CallKitAudioActivated()`, `CallKitAudioDeactivated()`, `CallKitVoipToken(String token)`.
- Bản thật: `CallKitParams(id: uuid, nameCaller, handle: name, type: video?1:0, duration: 45000, ios: IOSParams(handleType:'generic', supportsVideo:true,
  maximumCallGroups:1, maximumCallsPerCallGroup:1, includesCallsInRecents:false, ringtonePath:'call_ring.caf', audioSessionMode:'voiceChat',
  configureAudioSession: false))`. `extra: {call_id}`.
- Controller (chỉ `Platform.isIOS` + bridge != null): incoming (socket hoặc push) ⇒ `showIncoming` 1 lần/uuid (Review Focus 2); `CallKitAccept` ⇒ chờ
  `init()` xong (tối đa 10s, Review Focus 3) rồi `accept()`; lỗi / hết phiên ⇒ `end(uuid)`; `CallKitDecline` ⇒ `decline()`; `CallKitEnded` khi connecting/ongoing ⇒
  `hangup()`; `CallKitMute` ⇒ đặt mic (không vòng lại `setMuted`); mic đổi từ app ⇒ `setMuted`. Gọi đi ⇒ `startOutgoing` lúc phase outgoing, `setConnected` khi ongoing.
  Mọi đường về idle ⇒ `end(uuid)`. Vào phòng LiveKit chỉ sau `CallKitAudioActivated` (hoặc 2s dự phòng) — CallKit giữ phiên âm thanh.
- Native AppDelegate: `PKPushRegistry(queue: .main)`, `desiredPushTypes = [.voIP]`; token ⇒ `SwiftFlutterCallkitIncomingPlugin.sharedInstance?.setDevicePushTokenVoIP`;
  `didReceiveIncomingPushWith`: payload `type=='call.incoming'` và uuid chưa kết thúc ⇒ `showCallkitIncoming(data, fromPushKit: true)`; `call.ended` ⇒ có cuộc
  ⇒ `endCall`; không có ⇒ báo rồi `endCall` ngay; luôn gọi `completion()`. `didActivateAudioSession` ⇒ `RTCAudioSession.sharedInstance().audioSessionDidActivate`
  + `isAudioEnabled = true` (và ngược lại khi deactivate) — đặt `RTCAudioSession.sharedInstance().useManualAudio = true` lúc khởi động (chỉ bundle TPE).
- `CallPush.onVoipToken` nối `CallKitVoipToken` + `voipToken()` lúc `init()`.
- [ ] Test (FakeCallKitBridge + fake API, `fakeAsync`): `test_socket_va_push_cung_cuoc_chi_mot_man` (incoming socket rồi push cùng uuid ⇒ `showIncoming` 1 lần);
  `test_nghe_tu_callkit_truoc_khi_init_xong` (Accept trước config ⇒ accept sau init; quá 10s ⇒ `end`); `test_nghe_khi_het_phien_ket_thuc_callkit` (accept 401 ⇒ `end` +
  idle); decline ⇒ API decline + không `end` 2 lần; mute 2 chiều không lặp; gọi đi ⇒ `startOutgoing`, accepted+peer ⇒ `setConnected`; hangup ⇒ `end`;
  Android (`isIOS:false`) ⇒ bridge không bị gọi.
- [ ] Implement → PASS → analyze. Phiên chính: build iOS tpeLocal + thử ① ② ③ ④ trên iPhone thật (T35).

### Task 30: App — tạm dừng camera khi rời app (iOS) + chip "Camera tạm dừng"
**Files:** Modify `call_controller.dart` (lifecycle), `call_media.dart` (+ `Future<void> setPausedFlag(bool on)`, sự kiện `CallPeerCamPaused(bool)`),
`livekit_call_media.dart` (`localParticipant.setAttributes({'cam_paused': on ? '1' : '0'})`, nghe `ParticipantAttributesChanged`), `ui/call_window_view.dart`
(chip "Camera tạm dừng" icon `videocam_off`, dưới tên, khi peer tắt hình và `cam_paused=1`); Test `call_controller_test.dart`.
- Hành vi: iOS + `AppLifecycleState.paused`/`hidden` + phase ongoing + `camOn` ⇒ tắt camera, nhớ `_autoPaused=true` + vị trí camera, `setPausedFlag(true)`;
  `resumed` + `_autoPaused` ⇒ bật lại cùng vị trí, `setPausedFlag(false)`. Tự tắt camera trước đó ⇒ không bật lại (Review Focus 5). Android không tạm dừng (PiP T32).
- [ ] Test `test_tam_dung_camera_khi_nen_chi_bat_lai_neu_tu_dong_tat` (2 nhánh) + peer `CallPeerCamPaused(true)` ⇒ `state.peerCamPaused` true.
- [ ] Implement → PASS.

### Task 31: App Android — đổ chuông khi tắt app / khoá máy
**Files:** Create `app/lib/ui/chat/call/call_android_bridge.dart` (interface + bản thật MethodChannel `tpe/call_android` + `flutter_local_notifications`);
Modify `firebase_messaging_helper.dart` (`_handleBackgroundMessage`: `CallPushPayload.tryParse` ⇒ `CallAndroidNotifier.showIncoming/cancel` — KHÔNG đụng nhánh push chat),
`main.dart` (foreground `onMessage` cùng đường, chỉ flavor TPE), `call_controller.dart` (Android: incoming từ push khi app mở = như socket, khử trùng theo id),
`MainActivity.kt` (method `setShowOnLock(bool)` ⇒ `setShowWhenLocked`+`setTurnScreenOn`; intent extra `call_action` `accept|open` ⇒ chuyển cho Dart qua `getLaunchCallAction`);
Test `test/ui/chat/call/call_android_test.dart`.
**Interfaces:**
- `class CallAndroidNotifier { static Future<void> showIncoming(CallPushPayload p); static Future<void> cancel(int callId); }` — id thông báo = `callId`, kênh
  `tpe_call_incoming`, `fullScreenIntent: true`, `category: AndroidNotificationCategory.call`, actions `decline` (showsUserInterface:false) / `accept`
  (showsUserInterface:true), payload JSON `{call_id, action}`. `ended` trước ⇒ `EndedCallMemo` chặn (Review Focus 1).
- `abstract class CallAndroidBridge { Future<void> setShowOnLock(bool on); Future<String?> takeLaunchAction(); /* 'accept:<id>' | 'open:<id>' */ ...T32 }`
- Từ chối ở nền: handler nền đọc access token qua lớp lưu token sẵn có của app (cùng chỗ `authAppServerClient` đọc) ⇒ `POST calls/{id}/decline`; không có token /
  lỗi ⇒ bỏ qua (BE chốt nhỡ 45s).
- Mở app từ thông báo / full-screen: controller khôi phục cuộc qua `active()` + payload; `accept` action ⇒ `accept()` sau init (dùng chung cơ chế chờ T29);
  hết phiên ⇒ huỷ thông báo + toast "Phiên đăng nhập đã hết, mở app để đăng nhập lại" (`test_android_nghe_khong_co_token`). Màn incoming (GĐ3 ②) bật
  `setShowOnLock(true)` khi phase incoming/connecting/ongoing mở từ push, `false` khi idle.
- [ ] Test: payload ⇒ tham số thông báo đúng (kênh, category, 2 action, chữ "Cuộc gọi thoại đến"); ended ⇒ cancel đúng id; ended trước incoming ⇒ không show;
  `takeLaunchAction 'accept:5'` ⇒ controller gọi accept(5) sau init; app đang mở có socket + push cùng id ⇒ 1 màn.
- [ ] Implement → PASS → analyze. Phiên chính: thử ⑥ ⑦ trên OPPO (T35).

### Task 32: App Android — dịch vụ nền khi đang gọi + PiP
**Files:** Create `android/app/src/main/kotlin/jp/flutter/app/CallForegroundService.kt`; Modify `MainActivity.kt` (methods `startCallService{name,video,muted}`,
`updateCallService{muted}`, `stopCallService`, `setPipEnabled(bool)`; `onUserLeaveHint` ⇒ PiP nếu bật; `onPictureInPictureModeChanged` ⇒ gọi Dart `pipChanged(bool)`;
broadcast từ action thông báo ⇒ Dart `serviceAction('mute'|'end')`), `call_android_bridge.dart`, `call_controller.dart`, `ui/call_layer.dart` (+ `ui/call_pip_view.dart`).
- Dịch vụ: thông báo ⑨ "Cuộc gọi đang diễn ra" (tên + "Cuộc gọi thoại · mm:ss" bằng `setUsesChronometer`), nút Tắt mic/Bật mic + Kết thúc, chạm ⇒ mở MainActivity;
  `startForeground(id, n, MICROPHONE | (video ? CAMERA : 0))`. Controller: connecting/ongoing ⇒ start (1 lần); mic đổi ⇒ update; idle ⇒ stop. `setPipEnabled` = ongoing.
- PiP: `PictureInPictureParams` tỉ lệ 3:4 (thoại) / 2:3 (video); Flutter ở PiP ⇒ `CallLayer` chỉ vẽ `CallPipView`: thoại = avatar 54 + tên + đồng hồ trên nền
  navy (⑧); video = hình người kia phủ kín + đồng hồ góc (⑩). Không nút (PiP Android tự có).
- [ ] Test (FakeAndroidBridge): ongoing ⇒ startCallService 1 lần; toggleMic ⇒ update; hangup ⇒ stop + setPipEnabled(false); `serviceAction('end')` ⇒ hangup;
  `pipChanged(true)` ⇒ CallLayer có key `call_pip`, không có `call_window`.
- [ ] Implement → PASS → analyze. Phiên chính: thử ⑧ ⑨ ⑩ trên OPPO (T35).

### Task 33: App — hộp xin quyền Android ⑪ + logo trên màn cuộc gọi ⑫
**Files:** Create `app/lib/ui/chat/call/ui/call_permission_prompt.dart`, `ui/call_brand_logo.dart`; Modify `call_android_bridge.dart` (+ `Future<bool> canFullScreen()`,
`openFullScreenSettings()`), `list/chat_list_page.dart` (gọi prompt sau khi vào tab Chat lần đầu trong phiên), `ui/call_incoming_view.dart`, `ui/call_window_view.dart`
(chèn logo); Test `call_permission_prompt_test.dart`, `call_layer_test.dart`.
- ⑪: Android + flavor TPE + controller.enabled + (`canFullScreen()==false` HOẶC quyền thông báo chưa cấp) + lần hiện trước > 7 ngày (lưu khoá `call_perm_prompt_at` bằng lớp lưu trữ cục bộ sẵn có của app — tìm nơi app đang lưu cờ tương tự, KHÔNG thêm gói) ⇒ `showAppConfirm` title "Nhận cuộc gọi khi khoá máy", text như mockup, acceptText "Mở Cài đặt", cancelText "Để sau".
- ⑫: `CallBrandLogo` chỉ vẽ khi `BuildConfig.flavor` thuộc TPE; `SvgPicture.asset(tanphat_logo_2026_vector.svg, width: 220, colorFilter: srcIn #fff)`, `Opacity .85`;
  đặt giữa khối tên và cụm nút trên màn đến / gọi đi / đang gọi thoại / video tắt hình; màn có hình video ⇒ không vẽ.
- [ ] Test: prompt hiện khi thiếu quyền + quá 7 ngày, không hiện lần 2 trong 7 ngày, không hiện ở iOS; logo có key `call_brand_logo` ở incoming/voice, không có khi
  `remoteVideoOn`, không có ở flavor khác.
- [ ] Implement → PASS → analyze. (`flutter_svg` 2.0.10+1 đã có.)

### Task 34: Web — thông báo có nút, tiêu đề tab, dải nhắc, logo cổng
**Files (hrm-client):** `static/sw.js` (nhánh `data.kind === 'call'` TRƯỚC nhánh chat), `utils/chat/callSession.js` (`showSystemNotification` qua
`window.__chatSwReady` `reg.showNotification` + actions; đóng bằng `reg.getNotifications({tag})`; bỏ điều kiện `chatNotifySettings.desktop()`; nhấp nháy tiêu đề),
`plugins/chat-sw.js` (relay type `call-accept|call-decline|call-open`), `components/BasicSubsystem.vue` hoặc `plugins/call-layer.client.js` (nghe ⇒
`acceptIncoming(false)` / `declineIncoming()` khi `call.id` khớp), `components/chat/ConversationList.vue` (lời dải nhắc),
`components/chat/call/CallWindow.vue`, `CallIncomingCard.vue` (+ `CallBrandLogo.vue` mới: lấy logo 1 lần qua store/getter dùng chung, ẩn khi lỗi / màn có video);
e2e `HRM/e2e/tests/assign/chat-goi-dien.spec.ts`.
- SW: `notificationclick` với `data.kind==='call'`: action `decline` ⇒ postMessage `{type:'call-decline', callId}` tới 1 tab (không focus; không có tab ⇒ bỏ);
  action `accept` ⇒ focus tab (ưu tiên tab đang có thẻ) + `{type:'call-accept', callId}`; thân ⇒ focus + `call-open`. Không có tab ⇒ `openWindow('/assign/messages')`.
- Notification: title "📞 {tên} đang gọi thoại/video cho bạn", body "Bấm Nghe để vào cuộc gọi", tag `call_<id>`, `requireInteraction`, `renotify`,
  actions `[{action:'accept',title:'Nghe'},{action:'decline',title:'Từ chối'}]`, `data:{kind:'call', callId}`. SW không sẵn ⇒ giữ `new Notification` cũ.
- Tiêu đề: đổ chuông + tab ẩn ⇒ đổi luân phiên "📞 Cuộc gọi đến…" / tiêu đề hiện tại mỗi 1s; dừng ⇒ trả đúng tiêu đề lúc dừng (tính lại `titleWithUnread`).
- Kiểm FE bằng Playwright theo CLAUDE.md (đo DOM): logo `naturalWidth>0`, nằm giữa tên và nút không chồng; tab ẩn (ép `visibilityState`) ⇒ `reg.showNotification`
  được gọi với 2 action; giả `call-accept` message ⇒ cửa sổ cuộc gọi mở + API accept; tiêu đề đổi trong 2s rồi trả lại khi huỷ. Chạy lại TOÀN BỘ `chat-goi-dien.spec.ts`.
- [ ] e2e FAIL → code → PASS (đọc dòng tổng kết serial).

### Task 35: Kiểm máy thật (PHIÊN CHÍNH)
- Cần: khoá APNs .p8 + Key ID (user) đặt vào `.env.goi-dien-test`; app tpeLocal cài lại trên iPhone (debug ⇒ sandbox) + OPPO; web Chrome thật của user (KHÔNG cửa sổ
  Playwright — luôn giả lập focus ⇒ không ra thông báo).
- Kịch bản (ghi Đạt/Lỗi vào `thu-may-that.md` mục F): ① iPhone khoá máy ⇒ CallKit đổ chuông, vuốt nghe ⇒ 2 chiều; ② app mở ⇒ băng CallKit; ③ nút ETEK SOFTS mở app;
  ④ về màn chính giữa cuộc ⇒ tiếng còn, Dynamic Island/viên xanh, chạm quay lại; ⑤ video rời app ⇒ bên kia "Camera tạm dừng", quay lại tự bật;
  kill app rồi gọi ⇒ vẫn đổ chuông (iOS + Android); ⑥ OPPO khoá máy ⇒ màn app trên màn khoá; ⑦ OPPO dùng app khác ⇒ thông báo nổi, Từ chối không mở app;
  ⑧ ⑨ ⑩ PiP + thông báo đang gọi, Tắt mic/Kết thúc từ thông báo; ⑪ hộp quyền; ⑫ logo; người gọi huỷ khi máy kia khoá ⇒ màn tự tắt; nghe trên web ⇒ iPhone/OPPO tắt chuông;
  Ⓦ1 Nghe/Từ chối từ thông báo macOS; Ⓦ2 tiêu đề tab; Ⓦ3 logo web.
- OPPO: ghi nhận cần "Tự khởi động" / pin hay không để quyết lời hộp ⑪.

### Checkpoint — 26/11/2026 (7)
Vừa hoàn thành: thử iPhone thật lượt 1 (thu-may-that.md mục E); chẩn đoán web không hiện popup (cửa sổ Playwright giả lập focus — code GĐ2 đúng, đã đo `show`);
user DUYỆT mockup + thiết kế GĐ4 (design §12, mockup-app-gd4.html ①–⑫ Ⓦ1–Ⓦ3, logo app + logo cổng web); plan GĐ4 Task 26–35 ở trên.
Đang làm dở: môi trường thử local vẫn chạy (LiveKit 7880 PID trong scratchpad logs/lk.pid, IP Mac 192.168.2.4; :8090/:8897/worker/Nuxt :3090; flutter run iPhone).
Bước tiếp theo: user xem plan + cho phép code (repo · nhánh · file ở từng Task); user gửi khoá APNs .p8 + Key ID.
Blocked: khoá APNs (chỉ chặn phần thử iOS T35, không chặn code); hạ tầng LiveKit prod.

### Checkpoint — 26/11/2026 (8)
Vừa hoàn thành: GĐ4 Task 26–34 + review tổng + vòng sửa (I1 decline CallKit sau init, I2 Vào lại cùng UUID, I3 token VoIP sau hết phiên, M1) + Task 36 (bổ sung, user 'làm': web chip "Camera tạm dừng" đọc `cam_paused`). User chốt M2 = 1a (Tập trung chặn CallKit ⇒ chấp nhận).
Kiểm: app chat 891 pass (+4 đỏ cũ ngoài luồng), analyze 181 info 0/0; web e2e chat-goi-dien 17 passed (8.2m); APK debug tpeLocal + etek build ĐẠT (manifest etek không có quyền gọi); make gen DI khớp.
Mốc (staged, chưa commit): app tree 3ab5739e · client tree 6eecc50b · api tree f4ef7071. Sổ: wt-tpe-app-goi-dien/.superpowers/sdd/plan/progress.md; kịch bản máy thật còn mở: final-gd4-review.md (16 kịch bản) + báo cáo từng task.
Bước tiếp theo: Task 35 thử máy thật (cần khoá APNs .p8 + Key ID; iPhone + OPPO; Chrome thật). Môi trường local đang chạy (PID ở scratchpad phiên 830a86a4 logs/*.pid).
Deferred: POST token lỗi mạng ⇒ logout không DELETE; logo minTop không co theo textScale; M4 tập UUID không dọn; M5 apns_env tpeDev Xcode release.

### Checkpoint — 27/11/2026 — ĐÃ DEPLOY PROD TPE
- Push gop_db: hrm-api 3440fd3e2 (feat 420ce8e4f) · hrm-client eb5ec32c0 (feat 3b03f06b6 + .yarnrc/yarn.lock). TPE_APP develop e032589 (feat b065c6d + fix bảo mật nonce intent Android).
- build_tpe.sh lần 1: migration 2026_11_30_000001_create_chat_call_tables chạy xong; client lỗi yarn (machina@7 engines node>=22) ⇒ thêm .yarnrc `--ignore-engines true` + yarn.lock đủ gói ⇒ lần 2 EXIT 0, site 200. Kéo theo Phase 39 (user đồng ý).
- .env prod (bản cũ `.env.bak_truoc_goi_dien_20261127`): CHAT_CALL_MODE=all (user chọn bật cho tất cả), LIVEKIT_URL=wss://call.eteksofts.com + khoá VM .104. queue:restart. Webhook prod 401 (route có, chặn chữ ký).
- Còn: APNS_* (khoá .p8 — nút Download Apple mờ, đang tìm file cũ / đối chiếu Key ID Firebase); app phát hành store/TestFlight (bản hiện tại trên store chưa có gọi điện ⇒ NV chỉ dùng app sẽ không nhận chuông tới khi cập nhật); thử OPPO; nhóm B iPhone.
- 27/11 (2): logo màn cuộc gọi web cố định Tân Phát (static/images/call-logo-tanphat.jpg, bỏ portalLogo — logo cổng prod đã đổi ETEK SOFTS). e2e 17 passed (sau gộp GĐ44 chat). Push gop_db client 6bdfa5130 + build_tpe.sh EXIT 0, logo prod 200. Khoá APNs GZX6V5WJ44 đã cấu hình prod (xem apns-key-phuong-an.md). Local .env: LiveKit Mac, APNS_KEY_ID tạm để trống (e2e) — thử nhóm B thì bật lại + trỏ LiveKit prod.

## Điều tra 08/12/2026 — chậm 2–3s sau khi nghe + bật loa lúc chờ thì tiếng bé (CHƯA sửa)
Nhật ký os_log iPhone 14 Pro Max, ETEK SOFTS 2.4.0 (124), ghi bằng `xctrace record --instrument os_log --all-processes` (không cần cài / ký).
- **Tiếng bé (gọi đi, iOS):** loa ngoài bật đúng 1:54.41, rồi plugin CallKit tự đặt lại playAndRecord + mode Default ở 1:54.53 và 1:55.78 (hẹn 1,2s) ⇒ về loa trong 1:56.03;
  người dùng tắt/bật loa 2:21–2:23 mới ra loa ngoài. Không có lần chạm nào quanh 1:55. Gốc: `connectedCall` gán `self.data = Data(args: {id})` ⇒ `configureAudioSession` về mặc định true,
  đè `false` app đã truyền lúc `startCall`; `CXAnswerCallAction` sau đó gọi `configureAudioSession()` 2 lần.
- **Chậm (nhận cuộc):** bấm Nghe 48.48 → phiên âm thanh 48.76 → bắt đầu vào phòng 48.97 → bật mic 50.23 (vào phòng ~1,25s) → máy âm thanh chạy 50.64 → đổi loa ngoài ⇒ loa trong 50.74–51.15.
  Tổng ~2,7s. Gọi đi: vào phòng 1:52.68 → bật mic 1:53.96 → báo đã nối 1:54.43 (~1,75s).

### Sửa 08/12/2026 — ĐÃ PUSH develop TPE_APP dfc6ba09 (commit a63dbee5), user tự phát hành, ĐÃ thử iPhone thật (loa đạt)
Worktree `wt-tpe-app-call-loa`, nhánh `fix/call-loa-va-do-tre` (từ develop 83ddc12e). Chỉ TPE_APP.
- [x] Loa ngoài bé: plugin CallKit giữ `configureAudioSession` của cuộc đang có khi Dart chỉ gửi `id` (`idOnlyData`, README_TPE mục 3).
- [x] iPhone gọi đi: nối sẵn phòng lúc đổ chuông (`CallMedia.prepare`: không mic, `autoSubscribe: false`); nghe ⇒ tắt tút chờ xong mới mở mic + nhận tiếng. Nối sẵn hỏng ⇒ `join` nối lại từ đầu.
- [x] Cả hai đầu: đặt loa TRƯỚC khi mở âm thanh, mở mic song song với nối phòng.
- [x] Android KHÔNG nối sẵn: `room.connect` đổi chế độ âm thanh + giành focus ngay lúc tút chờ; chưa đo máy thật.
- [x] Test cuộc gọi 250 ca đạt.
- [x] Cài lên iPhone (08/12 đã có chứng chỉ Development; team 54UWG4H5CH; cần `CALL_APNS_SANDBOX=true` để nhận push VoIP), ghi os_log so trước/sau.
- [x] User thử 2 iPhone OK: loa chọn lúc chờ, huỷ lúc chờ, bên kia từ chối, gọi video. Không thử riêng: tút chờ có đứt không.

#### Đo lần 1 bản sửa (08/12 06:52, iPhone 14 Pro Max, app com.tanphat.erp.hrm.app build `--flavor tpeDev --dart-define=FLAVOR=tpeProd --dart-define=CALL_APNS_SANDBOX=true`)
- dev-hrm và hrm-crm CHƯA cấu hình LiveKit ⇒ không có nút gọi; thử phải trỏ cổng thật.
- Gọi đi: tắt tút chờ → máy âm thanh chạy ~0,75s; loa ngoài đặt trước khi chạy. CHƯA kết luận được lỗi loa: Mac (web đầu kia) lấy micrô của chính iPhone qua Continuity Camera ⇒ iOS ngắt phiên ở 45,94s, máy âm thanh khởi động lại hỏng 10 lần.
- Nhận cuộc: bấm Nghe → máy âm thanh chạy ~0,55s (trước ~2,15s), đặt thẳng loa trong, không đổi qua loa ngoài. Chưa đo được mốc nghe tiếng đầu tiên.
- [x] Đo lại cuộc gọi đi sau khi tắt Continuity Camera trên iPhone (lần 2 bên dưới).
- [ ] Ngoài luồng: sau khi bị app khác ngắt âm thanh, cuộc gọi không tự có tiếng lại tới lúc cúp (27s). Cần thử với ngắt thường gặp (cuộc gọi SIM).

#### Đo lần 2 (08/12 07:02) + user thử 2 iPhone
- Gọi đi sang web: ra loa ngoài từ đầu tới lúc user tự tắt (41s), không còn bị đặt lại mode Default; đổi phiên → báo nối máy ~0,55s (trước ~1,75s).
- User nghe vẫn bé khi đầu kia là web trên Mac; gọi giữa 2 iPhone: **loa to từ đầu, user xác nhận OK**. Nghi "micrô Mac thu nhỏ" KHÔNG được số đo ủng hộ: mức tiếng nhận về (RTAID dlfev, trung bình 10s) từ web -24,5/-56/-30/-34/-35 dB, từ iPhone lúc user nói loa đã to (call1 02:33–02:38) -29/-34 dB; mức đưa ra loa (dlout) và âm lượng 44% cũng ngang nhau. CHƯA rõ nguyên nhân.
- [x] User thử 2 iPhone: gọi video, huỷ lúc đang chờ, bên kia từ chối — OK.
- [ ] Còn thử Android.
- [ ] iPhone gọi web: user nghe loa ngoài vẫn bé. Đo 2 cuộc liền nhau (web rồi iPhone), đầu kia ở phòng khác, cùng âm lượng.
- 08/12 sự cố: MySQL prod khởi động lại 06:59 ⇒ worker chat-push + agent FATAL tới 07:28, tắt app không đổ chuông; đã bật lại, user thử lại OK.
- [ ] Đổ chuông chậm: `RingCallPush::send` gửi APNs tuần tự ~0,8s/thiết bị (cuộc 953: 12 thiết bị, máy cuối sau 9s) — chưa được phép sửa.
- [ ] Worker `tpe-chat-push`, `tpe-chat-push-bulk`, `tpe-agent` không tự bật lại khi MySQL ngừng lâu: chỉnh cấu hình supervisor trên prod. Phải hỏi và làm NGOÀI GIỜ (nạp lại 3 nhóm). Chưa rõ vì sao MySQL khởi động lại 06:59.

### Checkpoint — 08/12/2026 (wrap up)
Vừa hoàn thành: sửa loa ngoài bé + rút ngắn chờ sau khi nghe; đã push develop TPE_APP dfc6ba09 (gồm sửa giật bàn phím f551d97d). Bật lại 4 worker prod sau sự cố MySQL.
Đang làm dở: không có code dở; 2 worktree `wt-tpe-app-call-loa`, `wt-tpe-app-ban-phim` sạch, xoá được khi user đồng ý.
Bước tiếp theo: user phát hành app (develop → tpe kéo theo ~100 commit khác). Việc đã đề xuất, chờ user cho phép: gửi push đổ chuông tới nhiều thiết bị cùng lúc (`RingCallPush::send`, hrm-api, nhánh riêng, chỉ local).
Blocked: iPhone gọi web nghe loa bé — chờ user đo 2 cuộc liền nhau; Android chưa thử máy thật.
