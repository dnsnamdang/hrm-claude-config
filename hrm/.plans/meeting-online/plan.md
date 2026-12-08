# Họp trực tuyến trong HRM — Kế hoạch triển khai

> **Cho agent thực thi:** BẮT BUỘC dùng superpowers:subagent-driven-development (khuyên) hoặc superpowers:executing-plans, làm lần lượt từng task. Các bước dùng checkbox (`- [ ]`).

**Goal:** Phiếu Meeting hình thức Online có phòng họp HRM (LiveKit) để nhân viên vào họp nhiều người, chia sẻ màn hình, chat, và nhật ký vào/ra được lưu vào phiếu.

**Architecture:** BE (Laravel, `Modules/Assign`) giữ toàn bộ luật: tạo phòng/link theo phiếu, khung giờ vào, cấp token LiveKit, quyền chủ trì (gọi RoomService của LiveKit từ server), lưu chat + nhật ký, nhận webhook LiveKit. Web (Nuxt 2) chỉ hiển thị: trang phòng họp dùng `livekit-client`. Chat trong họp do BE lưu rồi phát xuống phòng bằng `SendData` của LiveKit — để GĐ2 khách không có socket chat vẫn nhận được.

**Tech Stack:** Laravel 8 / PHP 7.4 (prod TPE PHP 8.1), MySQL, LiveKit server tự dựng (`wss://call.eteksofts.com`), `livekit-client` 2.23.0 (đã có ở hrm-client), Nuxt 2 + bootstrap-vue, PHPUnit, Playwright (`HRM/e2e`).

**Spec:** `HRM/.plans/meeting-online/design.md` (đã duyệt 03/12/2026). Đọc kèm khi làm.

## Global Constraints

- **Code chỉ bắt đầu khi user cho phép rõ ràng từng GĐ** (CLAUDE.md gốc). GĐ0 đụng máy chủ prod ⇒ hỏi từng bước, nêu lệnh.
- Nhánh + triển khai: xem mục "Nhánh & triển khai" ngay dưới. Commit khi xong từng GĐ (user cho phép); push / merge vẫn hỏi.
- Migration chỉ chạy vào DB local `db_gop_6_11` sau khi hỏi, chạy lẻ `--path`.
- Model mới `extends App\Models\BaseModel`; bảng có `created_by`, `updated_by`, `timestamps()`.
- Quyền: **dùng quyền xem phiếu `Meeting::canView()`** cho dữ liệu họp trên phiếu; vào phòng theo §5.2 design. KHÔNG thêm mã quyền mới.
- Bật/tắt: `config/meeting_online.php` `mode` = `off` (mặc định) | `pilot` (chỉ phiếu có `host_employee_id` thuộc `MEETING_ONLINE_PILOT_HOST_IDS`) | `all`.
- Hằng số từ spec: mở phòng **15 phút trước `start_date`**; hết hạn vào **`end_date` + 120 phút** (người trong phòng không bị cắt); phiếu chỉ **Lên lịch (1) / Chốt lịch (2)** mới vào được; **Hoàn thành (3) / Huỷ (4)** ⇒ đóng phòng cho tất cả; mã link ngẫu nhiên ≥ 10 ký tự, cố định theo phiếu.
- Tên phòng LiveKit có tiền tố `mtg_` (để webhook chung tách khỏi cuộc gọi 1–1).
- Identity LiveKit: nhân viên `e:<employees.id>`, khách `g:<participant_id>` (GĐ2).
- FE màn mới: chỉ `V2Base*`, popup `V2BaseModal`, xác nhận `$confirm`, nút trong `V2Footer`; chữ đỏ chỉ cho lỗi; số `en-US`.
- Tải: không query trong vòng lặp, eager load, phân trang con trỏ cho chat; tính cho 1.000–2.000 người dùng.

## Nhánh & triển khai

**User chốt 03/12/2026:** làm xong GĐ nào thì **commit GĐ đó** trên nhánh feature; **chỉ merge sang `gop_db` khi đã xong hết (GĐ1–GĐ4) và user yêu cầu.**
Công tắc `MEETING_ONLINE_MODE=off` mặc định vẫn giữ — để lúc merge + deploy prod lần đầu không ai thấy gì cho tới khi bật `.env`.

**Repo và nhánh**

| Repo | Nhánh | Tách từ | Worktree | Dùng ở GĐ |
|---|---|---|---|---|
| hrm-api | `gop_db-hop-truc-tuyen` | `origin/gop_db` | `websites/wt-hop-truc-tuyen/hrm-api` | 1–3 |
| hrm-client | `gop_db-hop-truc-tuyen` | `origin/gop_db` | `websites/wt-hop-truc-tuyen/hrm-client` | 1–3 |
| TPE_APP | `feature/hop-truc-tuyen` | `develop` | `websites/wt-tpe-app-hop-truc-tuyen` | 4 |
| ERP | — không đụng — | | | |

- Dựng worktree: `cp -Rc` vendor / node_modules (không symlink); tạo symlink `.superpowers` trong worktree trước khi chạy SDD; `.env` riêng của worktree
  chỉ để thử local (LiveKit trên Mac, queue database). Các checkout chính (`HRM/hrm-api`, `HRM/hrm-client`) không bị đổi nhánh — phiên khác đang dùng.
- GĐ0 không có nhánh: chỉ đổi cấu hình máy chủ LiveKit (VM .104), ghi lại mọi lệnh + bản sao `livekit.yaml` trước khi sửa vào `ha-tang-gd0.md`.

**Vòng đời mỗi GĐ (GĐ1 → GĐ4)**

1. Đầu GĐ: merge `origin/gop_db` mới nhất vào nhánh feature (merge, không rebase) — chạy lại test MeetingOnline + ChatCall. Nhánh sống lâu ⇒ làm đều mỗi GĐ để xung đột nhỏ.
2. Code + test trên worktree, thử local (LiveKit trên Mac hoặc LiveKit prod như đợt gọi 1–1).
3. Xong GĐ (test + e2e qua): **commit GĐ đó** trên nhánh feature (user đã cho phép theo GĐ). Push nhánh feature vẫn hỏi (repo · nhánh · số commit).
4. Không merge `gop_db` giữa chừng ⇒ tester `hrm_crm` (chạy `gop_db`) chưa thử được trong lúc làm; kiểm ở local. Cần tester thử sớm thì hỏi user cách riêng.

**Khi xong hết GĐ1–GĐ4 và user yêu cầu merge**

1. Liệt kê commit + migration + biến `.env` của cả đợt ⇒ merge `gop_db-hop-truc-tuyen` vào `gop_db` (cả 2 repo), app `feature/hop-truc-tuyen` vào `develop`. Hỏi push.
2. Tester `hrm_crm`: deploy theo skill `deploy-hrm` (migration lẻ `--path`, `route:cache`, build client Node 14), bật `pilot` cho tester thử.
3. Prod TPE (`/var/www/tpe`): deploy khi user cho phép, giữ `MEETING_ONLINE_MODE=off`, kiểm site 200 ⇒ hỏi bật `pilot` với danh sách chủ trì user đưa. Các cổng khác không bật — cập nhật sau.

**Migration theo GĐ** (mỗi bản hỏi trước, chạy lẻ `--path`, local → hrm_crm → prod TPE)
- GĐ1: `2026_12_xx_000001_create_meeting_online_tables` (3 bảng mới, không đụng bảng cũ).
- GĐ2: dự kiến không có (cột phòng chờ đã tạo sẵn ở GĐ1).
- GĐ3: dự kiến 1 bản cho bản ghi âm — chốt khi viết chi tiết GĐ3.

**Biến `.env` cần thêm** (hrm-api): `MEETING_ONLINE_MODE`, `MEETING_ONLINE_PILOT_HOST_IDS`, `MEETING_ONLINE_JOIN_BASE_URL` (prod TPE `https://hrm.eteksofts.com` — kiểm lại tên miền
cổng TPE trước khi deploy). LiveKit dùng lại `LIVEKIT_URL/KEY/SECRET` đã có.

**Webhook LiveKit cho nhiều môi trường:** máy chủ LiveKit hiện gửi webhook về một địa chỉ (prod). Muốn tester `hrm_crm` dùng chung máy LiveKit thì thêm
địa chỉ webhook của hrm_crm vào `livekit.yaml` (`webhook.urls` nhận nhiều địa chỉ; mỗi môi trường bỏ qua phòng không có trong DB của mình) — cần khởi động lại
LiveKit ⇒ hỏi giờ làm (ngoài giờ, không có cuộc gọi đang diễn ra). Làm cùng đợt cài Egress ở Task 0.3 để chỉ khởi động lại 1 lần.

**App TPE (GĐ4):** merge vào `develop` cùng đợt merge cuối ⇒ build store theo skill `app-build-release` (user hoặc dev build).
App mới gặp BE cũ: nút "Vào họp" ẩn khi API không trả `online_room` ⇒ không lỗi.

**Rút lui khi có sự cố:** đặt `MEETING_ONLINE_MODE=off` + `php artisan config:cache` ⇒ công tắc biến mất, link `/hop/...` báo "Phòng họp HRM đang tạm dừng",
nút "Vào họp" ẩn; dữ liệu đã có giữ nguyên. Không cần gỡ code hay rollback migration.

## Review Focus

1. **Một nhân viên mở 2 tab / 2 thiết bị cùng phòng** (identity trùng ⇒ LiveKit đá phiên cũ): tab mới thay tab cũ, nhật ký không bị 2 dòng cùng mở. Test ở Task 4.
2. **Webhook `participant_left` bị mất** (mạng, LiveKit khởi động lại): khi `room_finished` hoặc phiếu đóng, mọi dòng nhật ký còn mở được đóng bằng giờ kết thúc phòng. Test ở Task 4.
3. **Đổi chủ trì trên phiếu khi đang họp**, hoặc chủ trì rời phòng: quyền chủ trì chuyển đúng người, không có lúc 2 người hoặc 0 người cầm quyền khi trong phòng còn nhân viên trên phiếu. Test ở Task 5.
4. **Tắt công tắc "Dùng phòng họp HRM" khi phòng đã có người vào**: không xoá phòng / nhật ký; trả 422 "Phòng họp đã được sử dụng". Test ở Task 3.
5. **Người dùng chặn quyền camera/mic hoặc máy không có thiết bị**: vẫn vào phòng được để nghe/xem/chat, nút mic/camera hiện trạng thái tắt kèm lý do. Test e2e ở Task 8.

---

## GĐ0 — Đo tải + thử ghi âm trên máy chủ (không code ứng dụng)

Đầu ra: `HRM/.plans/meeting-online/ha-tang-gd0.md` có số đo + cấu hình đề xuất ⇒ user duyệt chi phí. Mỗi lệnh trên VM hỏi trước. Truy cập: `etek_root@124.158.4.24` → VM .104 (`erp_tpe`), xem `HRM/.plans/agent-chat/chat/goi-thoai-video/ha-tang-lenh.md`.

### Task 0.1: Hiện trạng máy chủ (chỉ đọc)
- [x] Ghi CPU/RAM/ổ (`nproc`, `free -h`, `df -h`), phiên bản LiveKit, `livekit.yaml` (đã có `redis`? cổng UDP/TCP/TURN), tải hiện tại (`top` lúc giờ hành chính).
- [x] Ghi vào `ha-tang-gd0.md` mục 1 (03/12). Phát hiện: VM chỉ 4 GB RAM; máy chủ gốc cấp vượt RAM, swap gần đầy.

### Task 0.2: Đo tải họp nhiều người
- [ ] Ngoài giờ làm việc, từ Mac chạy `lk load-test --url wss://call.eteksofts.com --api-key … --api-secret … --room mtg_loadtest_<n> --video-publishers 5 --subscribers 0 --duration 3m` cho lần lượt 3, 6, 10, 15 phòng song song (script lặp phòng).
- [ ] Mỗi mức ghi: CPU VM (%), RAM, băng thông vào/ra (`ifstat`/`vnstat` trên host), số gói mất (`lk` in ra). Dừng nâng mức khi CPU > 80% hoặc mất gói > 2%.
- [ ] Ghi bảng vào `ha-tang-gd0.md` mục 2 + kết luận: số cuộc 5 người video chịu được trên máy hiện tại.

### Task 0.3: Thử Egress ghi âm
- [ ] Hỏi user rồi mới cài: LiveKit Egress (docker `livekit/egress`) trên VM .104, nối Redis của LiveKit (bật `redis` trong `livekit.yaml` nếu chưa có — phải restart LiveKit ⇒ hỏi giờ chạy).
- [ ] Thử 2 kiểu trên phòng thử 4 người nói, 10 phút: (a) RoomComposite `audio_only` → `.ogg`; (b) TrackEgress từng người. Đo CPU mỗi kiểu, dung lượng file.
- [ ] Đưa file (a) vào màn biên bản AI trên dev (tải tay) xem Whisper ra chữ, tách người nói được. Ghi kết luận chọn kiểu ghi vào `ha-tang-gd0.md` mục 3.

### Task 0.4: Đường dự phòng cho mạng chặn UDP
- [ ] Từ một mạng chặn UDP (điện thoại 4G + tường lửa Mac chặn UDP ra), vào phòng thử bằng web: xác nhận nối qua TCP 7881 / TURN TLS 5349 (xem `chrome://webrtc-internals` candidate type `relay`/`tcp`).
- [ ] Nếu không nối được: đề xuất bật TURN TLS qua 443 (cần tên miền + chứng chỉ riêng, vd `turn.eteksofts.com`) — ghi vào `ha-tang-gd0.md` mục 4, hỏi user.

### Task 0.5: Đề xuất hạ tầng
- [ ] Từ số đo: cấu hình máy (vCPU/RAM), chạy Egress chung hay tách, băng thông cam kết cần xin. Gửi user duyệt chi phí. GĐ1 pilot chạy được trên máy hiện tại nếu Task 0.2 đạt ≥ 3 cuộc 5 người.

---

## GĐ1 — Họp nội bộ từ phiếu (web)

Phạm vi: nhân viên có tên trên phiếu vào phòng, thoại/video/chia sẻ màn hình, chat, quyền chủ trì, nhật ký vào/ra hiện ở phiếu. Người không có tên trên phiếu: GĐ1 trả 403 (phòng chờ làm ở GĐ2).

### Task 1: Cấu hình, bảng, model

**Files:**
- Create: `hrm-api/config/meeting_online.php`
- Create: `hrm-api/Modules/Assign/Database/Migrations/2026_12_xx_000001_create_meeting_online_tables.php`
- Create: `hrm-api/Modules/Assign/Entities/Meeting/Online/MeetingOnlineRoom.php`, `MeetingOnlineParticipant.php`, `MeetingOnlineMessage.php`
- Modify: `hrm-api/Modules/Assign/Entities/Meeting/Meeting.php` — thêm `onlineRoom(): HasOne`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineConfigTest.php`

**Interfaces — Produces:**
- `config('meeting_online.mode')` `off|pilot|all`; `pilot_host_ids` int[] (env `MEETING_ONLINE_PILOT_HOST_IDS`, cùng cách parse như `config/chat_call.php`); `open_before_minutes`=15; `close_after_minutes`=120; `max_participants`=30. LiveKit url/key/secret đọc lại từ `chat_call.livekit.*` (không khai trùng).
- Bảng `meeting_online_rooms`: `meeting_id` (unique), `code` string(16) unique, `room_name` string(100) unique (`mtg_<code>`), `status` string(10) `idle|live|closed`, `acting_host_identity` string(40) nullable, `started_at`, `ended_at`, `ended_by` nullable, audit.
- Bảng `meeting_online_participants` (mỗi lần vào = 1 dòng): `room_id`, `identity` string(40), `employee_id` nullable, `guest_name` string(100) nullable, `guest_phone` string(20) nullable, `role` string(10) `host|member|guest`, `lobby_status` string(10) nullable (GĐ2), `admitted_by` nullable, `device` string(10) `web|ios|android`, `joined_at`, `left_at` nullable, audit. Index (`room_id`,`identity`,`left_at`), (`employee_id`).
- Bảng `meeting_online_messages`: `room_id`, `participant_id`, `employee_id` nullable, `sender_name` string(100), `body` text nullable, `file_id` nullable (bảng `files` chung, `table='meeting_online_messages'`), audit. Index (`room_id`,`id`).
- Không có cột mới trên `meetings`: có dòng `meeting_online_rooms` = công tắc BẬT.

- [x] Test `test_config_defaults`: `mode` = `off` khi không có env; `pilot_host_ids` parse `"13, 27,,"` ⇒ `[13,27]`.
- [x] Test `test_meeting_has_online_room_relation`: tạo room cho 1 meeting ⇒ `$meeting->onlineRoom->code` đúng.
- [x] Chạy fail ⇒ viết code ⇒ hỏi user chạy migration lẻ `--path` vào `db_gop_6_11` ⇒ chạy test pass:
  `vendor/bin/phpunit Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineConfigTest.php`

### Task 2: Luật vào phòng + token (service)

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Meeting/Online/MeetingOnlineService.php`
- Modify: `hrm-api/Modules/Assign/Services/Chat/Call/LiveKitToken.php` — THÊM method mới (không sửa method cũ; file dùng chung ⇒ báo user trong lúc xin phép code)
- Create: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/MeetingOnlineController.php`
- Modify: `hrm-api/Modules/Assign/Routes/Meeting/api.php` — nhóm `/{id}/online` trong `v1/assign/meeting`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineJoinTest.php`

**Interfaces — Produces:**
- `LiveKitToken::forIdentity(string $room, string $identity, string $name, string $metadataJson = '{}'): string` — grant như `forJoin` + `canPublishData: true`.
- `MeetingOnlineService::isEnabledFor(Meeting $m): bool` (mode + pilot theo `host_employee_id`).
- `MeetingOnlineService::joinWindow(Meeting $m): array{open_at: Carbon, close_at: Carbon}`.
- `MeetingOnlineService::join(Meeting $m, int $employeeId, string $device): array{result: string, token?: string, livekit_url?: string, identity?: string, role?: string, open_at?: string}` — `result` ∈ `ok|not_found|forbidden|not_open|expired|closed|not_configured|full`.
- `MeetingOnlineService::listedEmployeeIds(Meeting $m): int[]` = `host_employee_id` ∪ `meeting_employees.employee_id` (không null).
- Route `POST v1/assign/meeting/{id}/online/join` body `{device}` ⇒ 200 `{token, livekit_url, identity, role, room: {...}}`; mã lỗi: forbidden 403, not_open 409 kèm `open_at`, expired/closed 410, not_configured 503, full 409.

- [x] Test các ca (mỗi ca 1 hàm, `Carbon::setTestNow`):
  - `test_listed_member_gets_token_in_window` — start 10:00, now 09:46 ⇒ 200, `role=member`, `identity="e:<id>"`, tạo 1 dòng participant `joined_at` not null.
  - `test_host_role` ⇒ `role=host`.
  - `test_before_window_returns_open_at` — now 09:44 ⇒ 409, `open_at` = 09:45.
  - `test_after_end_plus_120_expired` — end 11:00, now 13:01 ⇒ 410; now 12:59 ⇒ 200.
  - `test_draft_meeting_not_joinable` (status 0) ⇒ 410; `test_done_or_cancelled_closed` (3, 4) ⇒ 410.
  - `test_unlisted_employee_forbidden` ⇒ 403 (GĐ1).
  - `test_disabled_mode_off` ⇒ 403; `test_pilot_only_listed_hosts`.
  - `test_room_full` — đã có 30 dòng đang mở ⇒ 409.
- [x] Chạy fail ⇒ code ⇒ pass. Token kiểm bằng giải `payload` base64 (như `LiveKitTokenTest`).

### Task 3: Công tắc trên phiếu + đóng phòng theo trạng thái

**Files:**
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/MeetingController.php` — sau khi lưu ở `store`/`update` gọi `syncRoom`
- Modify: `hrm-api/Modules/Assign/Entities/Meeting/Meeting.php` — hook `saved`: status đổi sang 3/4 ⇒ `closeRoom`
- Modify: `MeetingTransformer` (dùng ở `MeetingController@show` qua `$this->transform(..., MeetingTransformer::class)`) — thêm khoá `online_room`; request `MeetingCreateApiRequest` + request update nhận `use_hrm_room`
- Create: `GET v1/assign/meeting/online/config` trong `MeetingOnlineController`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineRoomSyncTest.php`

**Interfaces — Produces:**
- `MeetingOnlineService::syncRoom(Meeting $m, bool $useHrmRoom): void` — BẬT & `mode_id=2` & `isEnabledFor` ⇒ tạo room (nếu chưa), ghi `meetings.online_link = <MEETING_ONLINE_JOIN_BASE_URL>/hop/<code>`; TẮT ⇒ room chưa có dòng participant nào thì xoá room + xoá `online_link` NẾU nó đang là link HRM; room đã dùng ⇒ ném `ValidationException` `use_hrm_room` "Phòng họp đã được sử dụng".
- `MeetingOnlineService::closeRoom(MeetingOnlineRoom $r, ?int $byEmployeeId): void` — status `closed`, `ended_at`, đóng mọi dòng participant còn mở, gọi RoomService `DeleteRoom` (bỏ qua lỗi 404).
- Resource `online_room`: `{enabled: bool, code, url, status, open_at, close_at, can_join: bool (người xem có tên trên phiếu & trong khung giờ), is_live: bool, used: bool}` hoặc `null`.
- `GET …/online/config` ⇒ `{mode, pilot_host_ids}` (FE quyết hiện công tắc theo chủ trì đang chọn).
- Request `store`/`update` nhận thêm `use_hrm_room` (boolean, nullable). Phiếu cũ có `online_link` dán tay & không có room ⇒ FE mặc định TẮT; BE không bao giờ ghi đè link ngoài khi `use_hrm_room` không gửi lên.

- [x] Test: `test_turn_on_creates_room_and_link`, `test_code_is_random_and_unique` (≥ 10 ký tự, `[A-Za-z0-9]`), `test_turn_off_unused_room_removes_room_and_hrm_link`, `test_turn_off_used_room_422` (Review Focus 4), `test_external_link_untouched_without_flag`, `test_reschedule_keeps_code`, `test_status_done_closes_room_and_open_rows` (Http::fake RoomService), `test_mode_direct_no_room`.
- [x] Chạy fail ⇒ code ⇒ pass. Chạy lại toàn bộ test Meeting có sẵn liên quan store/update để chắc không vỡ: `vendor/bin/phpunit --filter Meeting Modules/Assign/Tests`.

### Task 4: Webhook + nhật ký vào/ra

**Files:**
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/Chat/ChatCallController.php` — `livekitWebhook`: room bắt đầu `mtg_` ⇒ `MeetingOnlineService::handleWebhook`, ngược lại giữ nguyên `CallService::handleWebhook`
- Modify: `MeetingOnlineService.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineWebhookTest.php`

**Interfaces — Produces:**
- `MeetingOnlineService::handleWebhook(string $event, string $room, array $body): void` xử lý `participant_joined` (room `idle`→`live`, `started_at` nếu chưa có; tính lại người cầm quyền chủ trì), `participant_left` (đóng dòng mở mới nhất của identity; tính lại chủ trì), `room_finished` (room `idle`, đóng mọi dòng còn mở bằng thời điểm sự kiện). Phòng `closed` giữ `closed`.
- `join()` (Task 2): trước khi tạo dòng mới, đóng dòng còn mở cùng identity (Review Focus 1).

- [x] Test: `test_webhook_routes_mtg_rooms_only` (room `call_x` không đụng bảng họp; chữ ký sai 401 như cũ), `test_left_closes_latest_open_row`, `test_rejoin_same_identity_closes_previous_row` (Review Focus 1), `test_room_finished_closes_dangling_rows` (Review Focus 2), `test_chat_call_webhook_still_works` (chạy lại `ChatCallFinalizeTest`, `ChatCallFlowTest` ⇒ pass).

### Task 5: Quyền chủ trì

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Meeting/Online/LiveKitRoomAdmin.php` — gọi Twirp RoomService bằng `LiveKitToken::forRoomAdmin` + `roomServiceUrl`
- Modify: `MeetingOnlineService.php`, `MeetingOnlineController.php`, routes
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineHostTest.php`

**Interfaces — Produces:**
- `LiveKitRoomAdmin::listParticipants(string $room): array`, `mute(string $room, string $identity): void` (MutePublishedTrack mọi track micro), `remove(string $room, string $identity): void`, `deleteRoom(string $room): void`, `sendData(string $room, array $payload, ?array $identities = null): void`.
- `MeetingOnlineService::recomputeActingHost(MeetingOnlineRoom $r): ?string` — chủ trì phiếu đang trong phòng ⇒ identity đó; không có ⇒ nếu `acting_host_identity` hiện tại vẫn trong phòng và là người trên phiếu thì giữ (trường hợp đã được trao); không thì nhân viên trên phiếu có dòng mở `joined_at` sớm nhất; không ai ⇒ null. Đổi ⇒ `sendData` `{type:'host.changed', identity}`.
- Routes (người gọi phải là người đang cầm quyền chủ trì, nếu không 403): `POST /{id}/online/mute {identity}`, `/remove {identity}`, `/end`, `/transfer-host {identity}` (người nhận phải là nhân viên trên phiếu đang trong phòng, 422 nếu không). `end` ⇒ `deleteRoom`, room `idle` (phiếu vẫn mở, vào lại được trong khung giờ).

- [x] Test (Http::fake RoomService, kiểm request gửi đi): `test_only_acting_host_can_mute`, `test_host_absent_earliest_member_holds`, `test_host_returns_takes_back` , `test_transfer_then_original_host_rejoins_takes_back` , `test_change_host_on_form_while_live` (Review Focus 3: sửa `host_employee_id` ⇒ hook gọi `recomputeActingHost`), `test_remove_closes_row`, `test_end_deletes_room`.

### Task 6: Chat trong họp + dữ liệu đọc trên phiếu

**Files:**
- Modify: `MeetingOnlineService.php`, `MeetingOnlineController.php`, routes
- Create: `hrm-api/Modules/Assign/Transformers/MeetingOnline/MeetingOnlineMessageResource.php`, `MeetingOnlineParticipantResource.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineChatTest.php`

**Interfaces — Produces:**
- `POST /{id}/online/messages` `{body?: string max 2000, file?: file max 20 MB}` (ít nhất 1 trong 2) — chỉ người đang có dòng mở trong phòng (403 nếu không) ⇒ lưu ⇒ `sendData` `{type:'chat.message', message}` ⇒ 200 message.
- `GET /{id}/online/messages?before_id=&limit=50` — người trong phòng HOẶC `Meeting::canView()`; sắp theo id giảm, phân trang con trỏ.
- `GET /{id}/online/log` — `Meeting::canView()`; mỗi dòng: tên, nhãn (Chủ trì/Nhân viên/Khách), thiết bị, `joined_at`, `left_at`, số phút; kèm tổng hợp theo người (tổng phút, lần vào đầu, lần ra cuối) để gợi ý điểm danh.

- [x] Test: `test_send_requires_open_row`, `test_send_stores_and_broadcasts` (kiểm payload `sendData`), `test_body_or_file_required`, `test_history_cursor`, `test_history_visible_with_canView_after_meeting`, `test_log_forbidden_without_canView`, `test_log_aggregate_minutes`.

### Task 7: Web — công tắc, link, nút "Vào họp", tab dữ liệu họp

**Files:**
- Modify: `hrm-client/pages/assign/meeting/components/MeetingForm.vue` (ô `online_link` ~dòng 371) — `mode_id==2` & chủ trì hợp lệ theo `online/config` ⇒ công tắc "Dùng phòng họp HRM"; BẬT ⇒ ẩn ô dán link, hiện link HRM (sau khi lưu) + nút "Sao chép link mời"; gửi `use_hrm_room`
- Modify: `hrm-client/pages/assign/meeting/components/GeneralInfo.vue` — link + "Sao chép link mời" + nút "Vào họp" (chỉ khi `online_room.can_join`; ẩn hẳn khi không)
- Create: `hrm-client/pages/assign/meeting/components/MeetingOnlineLog.vue` (tab/khối trên trang chi tiết: nhật ký + lịch sử chat, chỉ đọc)
- Create: `hrm-client/utils/meeting/meetingOnlineApi.js`
- Test e2e: `HRM/e2e/tests/meeting-online-phieu.spec.ts`

- [x] Rà khuôn có sẵn trước khi dựng (công tắc, nút sao chép, bảng) ⇒ ghi "copy pattern từ <file:dòng>" vào đầu file.
- [x] e2e (tài khoản namdangit, cả ca có/không quyền): bật công tắc + lưu ⇒ phiếu hiện link `/hop/<code>`; tắt khi chưa dùng ⇒ link mất; nhân viên không có tên trên phiếu không thấy nút "Vào họp"; mode `off` ⇒ không có công tắc. Đo DOM (số phần tử, `href`).

### Task 8: Web — trang phòng họp

**Files:**
- Create: `hrm-client/pages/assign/meeting/_id/room.vue` (layout toàn màn, không sidebar)
- Create: `hrm-client/utils/meeting/meetingRoom.js` — lớp bọc `livekit-client` `Room` cho nhiều người (dùng lại `mapQuality`/xử lý lỗi từ `utils/chat/callRoom.js`, export thêm nếu cần — không đổi hành vi 1–1)
- Create: `hrm-client/components/meeting/online/` — `RoomStage.vue` (lưới camera / màn chia sẻ to + camera nhỏ), `RoomControlBar.vue` (mic, camera, chia sẻ màn hình, chat, người tham gia, rời họp; chủ trì thêm "Kết thúc cho tất cả"), `RoomChatPanel.vue`, `RoomPeoplePanel.vue` (chủ trì: tắt mic, mời ra, trao quyền)
- Test e2e: `HRM/e2e/tests/meeting-online-room.spec.ts` (2 context trình duyệt, `--use-fake-device-for-media-stream --use-fake-ui-for-media-stream`, copy khung từ `e2e` của `chat-goi-dien.spec.ts`)

**Interfaces — Consumes:** API Task 2, 5, 6; `sendData` payload `chat.message`, `host.changed`.

- [x] e2e các ca: 2 nhân viên vào ⇒ mỗi bên thấy 2 ô video (đếm phần tử `video`); A chia sẻ màn hình ⇒ B thấy khối màn chia sẻ to, camera thu nhỏ (đo kích thước); chat A ⇒ B nhận ≤ 3s và tin nằm trong `GET messages`; chủ trì tắt mic B ⇒ B hiện mic tắt; chủ trì rời ⇒ B có nút quyền chủ trì; vào trước giờ 16' ⇒ trang báo giờ mở; chặn quyền camera/mic ⇒ vẫn vào, nghe được, nút hiện trạng thái tắt (Review Focus 5); 2 tab cùng người ⇒ tab cũ báo "Bạn đã vào từ nơi khác" (Review Focus 1).
- [x] Chạy TOÀN BỘ 2 spec meeting-online + `chat-goi-dien.spec.ts` (đảm bảo gọi 1–1 không vỡ); đọc dòng tổng kết (serial ⇒ "did not run" không phải pass).

### Task 9: Cấu hình chạy thử + tài liệu
- [x] `.env.example`: `MEETING_ONLINE_MODE`, `MEETING_ONLINE_PILOT_HOST_IDS`, `MEETING_ONLINE_JOIN_BASE_URL`.
- [x] Ghi `HRM/.plans/meeting-online/chay-thu-local.md` (worktree, LiveKit local `rtc.node_ip` = IP LAN, queue worker, lệnh e2e) — copy khung từ `goi-thoai-video/chay-thu-local.md`.
- [x] Danh sách việc deploy (migration nào, env nào) để hỏi user khi lên prod.

---

## GĐ2 — Khách vào bằng link + phòng chờ

Viết 03/12/2026 trên nền code GĐ1 thật (nhánh `gop_db-hop-truc-tuyen`, api `a00d212e4`, client `f2193cf47`). Spec §5.2–5.3.
**Không có migration**: các cột `guest_name`, `guest_phone`, `lobby_status`, `admitted_by` đã tạo ở GĐ1. Code phải được user cho phép riêng trước khi bắt đầu.

### Quyết định thiết kế GĐ2 (Claude chốt — user soát)
- **Phiên khách = token ký HMAC, không lưu DB**: `{pid, rid, exp}` ký bằng `APP_KEY`, gửi qua header `X-Meeting-Guest`. Sống tới `close_at` của phòng (tối đa 12 giờ). Khách không có tài khoản nên không dùng JWT.
- **Mọi người không có tên trên phiếu đều qua phòng chờ** (dòng participant `role=guest`, `lobby_status=waiting`, `joined_at=NULL`, identity `g:<participant_id>`):
  - Khách vô danh: tên do khách nhập, nhãn "Khách".
  - Nhân viên đã đăng nhập nhưng không có tên trên phiếu: dòng có `employee_id`, tên thật, nhãn "Nhân viên"; identity vẫn là `g:<pid>` để mọi luật "khách" áp như nhau và không lẫn với `e:` của người có tên trên phiếu.
- **Khách chờ bằng hỏi định kỳ** (3 giây/lần) `GET .../lobby/status`; mỗi lần hỏi chạm `updated_at`. Dòng chờ quá 60 giây không hỏi ⇒ coi là bỏ đi (không hiện cho người duyệt; dọn khi chạm tới). Lý do: khách không có socket chat; số khách chờ cùng lúc nhỏ nên tải không đáng kể (vẫn có throttle).
- **Dòng chờ KHÔNG bị luật dọn "pending quá 120 giây" của GĐ1 xoá**: luật đó chỉ áp cho dòng không có `lobby_status`. Dòng `admitted` mà chưa nối LiveKit thì áp `PENDING_TTL` tính từ lúc duyệt.
- **"Đang trong phòng" có quyền chat** = dòng đã nối (`joined_at` NOT NULL, `left_at` NULL) VÀ (là nhân viên có tên trên phiếu HOẶC `lobby_status=admitted`). Khách KHÔNG bao giờ cầm quyền chủ trì (`recomputeActingHost` bỏ qua `g:`).
- **Ai duyệt**: nhân viên có tên trên phiếu đang ở trong phòng (đã nối) — không riêng người cầm quyền chủ trì (spec §5.2).
- **Chống lạm dụng**: throttle `throttle:20,1` (theo IP) cho API công khai vào phòng chờ, `throttle:60,1` cho hỏi trạng thái / chat khách, `throttle:30,1` cho `by-code` (việc bắt buộc mang từ GĐ1). Tên khách 1–100 ký tự, SĐT tuỳ chọn ≤ 20 ký tự `[0-9 +()-]`. Không làm captcha ở GĐ2.
- **Nhãn không giả được**: nhãn lấy từ BE (`role`/`employee_id` của dòng) và đi vào token LiveKit dưới dạng metadata do server ký; GĐ1 đã bỏ `canUpdateOwnMetadata`.

### Việc phải hỏi user trong GĐ2 (chưa tự làm)
- Đăng nhập xong quay lại link họp: `pages/login.vue` (dùng chung) chỉ xử lý `redirect_page` cho SSO ERP. GĐ2 KHÔNG đụng: trang `/hop` cho người chưa đăng nhập đi luồng khách, có thêm nút "Tôi là nhân viên — đăng nhập". Sửa login.vue để quay lại link ⇒ hỏi user riêng (hàm dùng chung).

### Task 10: Token phiên khách

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Meeting/Online/MeetingGuestToken.php`
- Modify: `hrm-api/config/meeting_online.php` — `guest_token_max_hours` = 12
- Test: `hrm-api/Modules/Assign/Tests/Unit/MeetingGuestTokenTest.php`

**Interfaces — Produces:**
- `MeetingGuestToken::issue(int $participantId, int $roomId, Carbon $expiresAt): string` (base64url payload + "." + HMAC-SHA256 bằng `config('app.key')`).
- `MeetingGuestToken::verify(string $token): ?array{pid:int, rid:int, exp:int}` — sai chữ ký / hết hạn / hỏng định dạng ⇒ `null` (so chữ ký bằng `hash_equals`).

- [x] Test: `test_issue_then_verify_roundtrip`, `test_tampered_payload_rejected`, `test_expired_rejected`, `test_garbage_rejected` (chuỗi rỗng, không có dấu chấm, base64 hỏng).

### Task 11: API công khai — phòng chờ của khách

**Files:**
- Create: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/MeetingOnlinePublicController.php`
- Create: `hrm-api/Modules/Assign/Services/Meeting/Online/MeetingLobbyService.php`
- Modify: `hrm-api/Modules/Assign/Routes/Meeting/api.php` — nhóm KHÔNG `auth:api`, prefix `v1/public/meeting-online`
- Modify: `MeetingOnlineService.php` — luật dọn pending bỏ qua dòng có `lobby_status`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineLobbyPublicTest.php`

**Interfaces — Produces** (mọi response có `status` máy đọc được):
- `GET /{code}` ⇒ `{meeting_name, start_date, end_date, open_at, close_at, room_status}`; mã không có / phòng đóng ⇒ 404 / 410. Không lộ tên khách hàng, thành phần.
- `POST /{code}/lobby` `{name, phone?}`, header `Authorization` TUỲ CHỌN: có JWT nhân viên hợp lệ ⇒ có tên trên phiếu ⇒ 409 `status=listed` (FE chuyển sang luồng "Vào họp"); không có tên ⇒ dòng chờ có `employee_id`, tên thật. Ngoài khung giờ ⇒ 409 `not_open` + `open_at` / 410. ⇒ 200 `{guest_token, participant_id, lobby_status:'waiting'}`. Sau khi tạo ⇒ `sendData` `{type:'lobby.changed'}` tới phòng (after commit).
- `GET /{code}/lobby/status` (header `X-Meeting-Guest`) ⇒ chạm `updated_at`; `waiting` ⇒ `{lobby_status:'waiting', staff_present: bool}`; `rejected` ⇒ `{lobby_status:'rejected'}`; `admitted` ⇒ `{lobby_status:'admitted', token, livekit_url, identity:'g:<pid>'}` (token LiveKit qua `LiveKitToken::forIdentity`, name = tên khách, metadata `{"label":"Khách"|"Nhân viên"}`); token sai/hết hạn/khác phòng ⇒ 401.
- `POST /{code}/lobby/leave` ⇒ dòng chờ thành `left_at=now`.
- `MeetingLobbyService::staffPresent(MeetingOnlineRoom $r): bool` = có nhân viên có tên trên phiếu đang nối.

- [x] Test: khách vào phòng chờ ⇒ 200 + dòng waiting; trước giờ mở ⇒ 409 `not_open`; phòng đóng ⇒ 410; nhân viên có tên trên phiếu ⇒ 409 `listed`; nhân viên không có tên ⇒ dòng có `employee_id`; tên rỗng / 101 ký tự / SĐT có chữ ⇒ 422; status với token phòng khác ⇒ 401; token hết hạn ⇒ 401; dòng chờ không bị dọn sau 130 giây; throttle: lần thứ 21 trong 1 phút ⇒ 429.

### Task 12: Nhân viên duyệt phòng chờ + quyền của khách trong phòng

**Files:**
- Modify: `MeetingOnlineController.php`, `MeetingLobbyService.php`, `MeetingOnlineService.php`, routes
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineLobbyStaffTest.php`

**Interfaces — Produces:**
- `GET /{id}/online/lobby` (auth) — người gọi là nhân viên có tên trên phiếu đang nối ⇒ danh sách dòng `waiting` còn sống (`updated_at` ≤ 60 giây) `{participant_id, name, label, phone_masked, waited_seconds}`; khác ⇒ 403.
- `POST /{id}/online/lobby/{pid}/admit` và `/reject` — cùng điều kiện người gọi; dòng không còn `waiting` ⇒ 409; ghi `admitted_by`; admit ⇒ `sendData` `{type:'lobby.changed'}`.
- `canChat` / GET messages: chấp nhận dòng khách `admitted` đã nối (quy tắc ở "Quyết định thiết kế").
- Thao tác chủ trì `mute` / `remove` nhận identity `g:\d+` (việc bắt buộc mang từ GĐ1); `transfer-host` tới `g:` ⇒ 422.
- `recomputeActingHost` / `isActingHost` bỏ qua `g:`.
- Route `by-code` gắn `throttle:30,1`.

- [x] Test: nhân viên đang trong phòng thấy danh sách chờ; nhân viên có tên nhưng chưa vào phòng ⇒ 403; duyệt ⇒ status của khách trả token; từ chối ⇒ `rejected`; duyệt 2 lần ⇒ 409; dòng chờ quá 60 giây không hiện; chủ trì mute / remove khách ⇒ gửi đúng request LiveKit; trao quyền cho khách ⇒ 422; khách đã nối không bao giờ cầm quyền chủ trì kể cả khi là người nối sớm nhất.

### Task 13: Webhook + chat + nhật ký cho khách

**Files:**
- Modify: `MeetingOnlineService.php` (`handleWebhook`, `log`, `sendMessage`), `MeetingOnlinePublicController.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineGuestRoomTest.php`

**Interfaces — Produces:**
- `participant_joined` với `g:<pid>`: dòng `admitted` cùng phòng ⇒ gán `joined_at`; không có / `rejected` / `waiting` ⇒ `remove` sau commit, không ghi dòng (giống luật I2 của GĐ1).
- `POST /v1/public/meeting-online/{code}/messages` và `GET .../messages` (header `X-Meeting-Guest`) — cùng luật tệp, cùng resource, cùng `sendData` như chat nhân viên; `sender_name` = tên khách; resource thêm `sender_label`.
- `log()`: nhãn "Khách" (vô danh) / "Nhân viên" (nhân viên khách mời) / "Chủ trì"; dòng bị từ chối hoặc chỉ chờ rồi bỏ đi KHÔNG vào nhật ký vào/ra.

- [x] Test: khách được duyệt nối ⇒ dòng có `joined_at`; khách bị từ chối nối bằng token cũ ⇒ remove, không ghi dòng; khách chat ⇒ lưu + phát; khách gửi `.html` ⇒ 422; nhật ký có nhãn đúng và không có dòng bị từ chối.

### Task 14: Web — trang `/hop/<mã>` công khai + phòng chờ

**Files:**
- Modify: `hrm-client/middleware/authenticated.js` — thêm `/hop` vào `publicPaths` (hàm dùng chung: thay đổi 1 dòng, không đổi hành vi trang khác — nêu trong lúc xin phép code GĐ2)
- Modify: `hrm-client/pages/hop/_code.vue` (GĐ1 đã có, chỉ cho người đăng nhập)
- Create: `hrm-client/components/meeting/online/LobbyForm.vue`, `LobbyWaiting.vue`, `DevicePreview.vue`
- Create: `hrm-client/utils/meeting/meetingGuestApi.js` (axios riêng không đi qua interceptor đăng nhập; token phiên khách lưu `sessionStorage` theo `code`)
- Test e2e: `HRM/e2e/tests/assign/meeting-online-guest.spec.ts`

- [x] Kiểm các middleware còn lại (`checkPermission`, `menu-visibility`, `modules`, `force-change-password`) với người chưa đăng nhập ở `/hop/...` — chỉ sửa nếu chặn; ghi rõ trong report.
- [x] Luồng: đã đăng nhập + có tên trên phiếu ⇒ vào phòng như GĐ1; đã đăng nhập + không có tên ⇒ phòng chờ (tên thật, không cho sửa); chưa đăng nhập ⇒ nhập tên/SĐT + xem trước camera/mic ⇒ phòng chờ ("Đang chờ người chủ trì cho vào" / "Chưa có người chủ trì trong phòng") ⇒ được duyệt thì vào phòng; bị từ chối ⇒ màn "Người chủ trì đã từ chối"; có nút "Tôi là nhân viên — đăng nhập".
- [x] Dùng được trên trình duyệt điện thoại (khách chủ yếu mở link từ Zalo): đo bố cục ở khổ 390×844.

### Task 15: Web — phòng họp cho khách + giao diện duyệt của nhân viên

**Files:**
- Modify: `hrm-client/pages/assign/meeting/_id/room.vue` (tách phần dùng chung để chạy cả chế độ khách) hoặc Create `hrm-client/components/meeting/online/RoomShell.vue` dùng chung cho `room.vue` và `/hop` chế độ khách
- Modify: `RoomPeoplePanel.vue` (khối "Phòng chờ (n)" + Cho vào / Từ chối; nút tắt mic / mời ra cho khách), `RoomControlBar.vue` (huy hiệu số người chờ + tiếng báo khi có người mới chờ), `RoomStage.vue` (nhãn "Khách" cạnh tên)
- Modify: `hrm-client/utils/meeting/meetingRoom.js` nếu cần đọc metadata nhãn
- Test e2e: thêm ca vào `meeting-online-guest.spec.ts`

- [x] Khách trong phòng: mic, camera, chat, xem màn chia sẻ, rời họp; KHÔNG có nút của chủ trì, KHÔNG có danh sách chờ.
- [x] Nhân viên trong phòng: nhận `lobby.changed` ⇒ tải `GET lobby`, huy hiệu + tiếng báo; Cho vào / Từ chối hiện thẳng trong khối Phòng chờ (không cần là chủ trì).

### Task 16: Kiểm tổng GĐ2
- [x] E2E 3 bối cảnh: chủ trì (namdangit, NV 13), khách vô danh, nhân viên không có tên trên phiếu (thuydt.qttt, NV 34 — không thêm vào phiếu ở spec này). Ca: chờ ⇒ duyệt ⇒ vào ⇒ chat 2 chiều ⇒ chủ trì tắt mic khách ⇒ mời khách ra ⇒ khách vào lại bằng token cũ bị chặn; ca từ chối; ca bỏ đi khi đang chờ; ca không có nhân viên trong phòng.
- [x] Bảo mật: token khách phòng A gọi phòng B ⇒ 401; khách gọi API nhân viên ⇒ 401; khách giả nhãn qua data channel bị bỏ (FE GĐ1 đã bỏ gói có người gửi); throttle.
- [x] Chạy lại toàn bộ PHPUnit `MeetingOnline` + 3 spec e2e meeting-online; đọc dòng tổng kết.
- [x] Mạng khách (kết quả Task 0.4): nếu TURN/TCP 443 chưa sẵn thì ghi rủi ro, không chặn GĐ2.

## GĐ2b — Giao diện v2 (thương hiệu + thông tin NV như CHAT + tìm nhanh)

**XONG 04/12/2026** — api `8a286990d..50cdd3432`, client `f5fae2a21..3b0ffcee6` (nhánh gop_db-hop-truc-tuyen, chưa push). PHPUnit MeetingOnline 221 OK; e2e phieu 12 · room 18 · guest 29 passed.

Theo design §11 + `mockup-giao-dien-v2.html`. Không migration. Code phải được user cho phép riêng.
- [x] Task 17 (BE): hồ sơ NV trong metadata LiveKit (join NV + token khách được duyệt), `waitingList` thêm hồ sơ, API công khai `info` thêm chủ trì + `company_id` phiếu; join trả `meeting_company_id`. Test PHPUnit (không có SĐT trong metadata).
- [x] Task 18 (FE): khung phòng họp PA1 navy — thanh đầu (logo, tên + mã họp, đồng hồ, chỗ ghi âm), ô hình biển tên 2 dòng + chip công ty + nhãn + mic + viền đang nói, panel 3 tab (Người tham gia / Chat / Phòng chờ) + thẻ nhắc xin vào, menu ⋮ thao tác chủ trì, "Rời họp ▾", bố cục chia sẻ màn hình; dùng lại avatar/format của chat.
- [x] Task 19 (FE): ô tìm nhanh trong Người tham gia + Phòng chờ (bỏ dấu), desktop + mobile.
- [x] Task 20 (FE): trang /hop + phòng chờ theo mockup (desktop 2 cột, mobile nút ghim đáy, khối chủ trì, xem trước camera có mức micro).
- [x] Task 21: e2e cập nhật toàn bộ 3 spec + đo DOM theo mockup (màu nền, biển tên, chip, ô tìm) ở 1440×900 và 390×844.

## GĐ3 — Ghi âm ⇒ biên bản AI (chi tiết, viết 04/12/2026)

**XONG 04/12/2026** — api `50cdd3432..e77154081`, client `3b0ffcee6..b6e04b822` (chưa push). PHPUnit MeetingOnline 301 OK; e2e phieu 16 · room 24 · guest 30. Thêm theo user: tab "Họp trực tuyến" trước Biên bản, phân trang 2 bảng, thời gian theo giây + Vắng mặt (gợi ý), nhãn đoạn ghi theo biên bản AI; sửa GĐ1: giữ quyền chủ trì 30s khi rớt mạng + API rời phòng nhả quyền ngay.

**User chốt 04/12:** ghi ở MÁY CHỦ bằng LiveKit Egress, làm chuẩn 1 lần (không làm bản ghi ở trình duyệt). Chức năng không gấp go-live.
Code phải được user cho phép riêng. Migration GĐ3 phải nêu tên + DB trước khi chạy.

### Cách chạy (Claude chốt, user sửa được)
- **Kiểu ghi:** RoomComposite `audio_only` ⇒ 1 file OGG/Opus cho mỗi đoạn bật–tắt, đưa thẳng vào luồng biên bản AI hiện có (tách người nói như file tải tay).
  Ghi riêng từng người (TrackEgress) nhẹ CPU hơn và biết chắc ai nói nhưng phải đổi luồng chuyển chữ ⇒ để sau; Task 0.3 đo CPU cả 2 kiểu,
  nếu RoomComposite quá nặng cho máy dự kiến thì quay lại hỏi user trước khi code tiếp.
- **Nơi file ra:** Egress tải lên S3 (CMC, prefix riêng `meeting-online-rec/<env>/`, KHÔNG public) ⇒ job của HRM tải về đĩa `meeting_ai.disk`
  (đúng chỗ file biên bản AI đang lưu), nối các đoạn bằng ffmpeg, xoá đoạn trên S3 sau khi nối xong.
- **Ai bật/tắt:** người đang giữ quyền chủ trì (acting host, R9). Chủ trì rời phòng ⇒ vẫn ghi tiếp tới khi chủ trì mới tắt hoặc phòng kết thúc.
- **Thông báo:** cờ `recording` trong metadata phòng LiveKit (mọi người kể cả khách nhận ngay, người vào sau đọc lúc nối) + API trạng thái phòng
  chờ / `info` công khai trả `recording` ⇒ khách thấy "Cuộc họp đang được ghi âm" từ phòng chờ.
- **Tạo biên bản:** phòng kết thúc ⇒ nối mọi đoạn của PHIÊN đó ⇒ 1 bản `MeetingAiMinute` mới (bản cũ `is_current=false`, như tải tay) ⇒
  `TranscribeMeetingAudio::send`. Phiếu đang có bản chuyển chữ (UPLOADED/TRANSCRIBING) ⇒ job tự hẹn lại 5 phút, tối đa 24 giờ, không bỏ.
  KHÔNG sửa `MeetingAiMinuteController@upload` (file dùng chung): viết `MeetingRecordingMinuteCreator` riêng làm đúng 3 bước của upload()
  (đổi is_current, create, send). Gộp 2 nơi thành 1 service dùng chung = việc sau, hỏi user.
- **Webhook:** LiveKit gửi `egress_started / egress_updated / egress_ended` về cùng URL webhook hiện có; nhánh chuyển sang luồng họp theo
  `egressInfo.roomName` tiền tố `mtg_` (cùng chỗ GĐ1 đã thêm cho `mtg_`).

### Task 22: Môi trường ghi âm local (không phải source)
- [x] HỎI user trước: cài Docker trên Mac (đề xuất `colima` + `docker` CLI qua brew, nhẹ hơn Docker Desktop).
- [x] Redis local cho LiveKit (`redis:` trong `scratchpad/livekit-meeting.yaml`) + container `livekit/egress` (config: ws_url
  `ws://host.docker.internal:7880`, api key/secret dev, redis, S3 dev prefix) ⇒ khởi động lại LiveKit local (theo PID).
- [x] Thử tay: `StartRoomCompositeEgress audio_only` vào phòng thử 2 người 2 phút ⇒ file OGG trên S3 nghe được; ghi lại vào `chay-thu-local.md`.

### Task 23 (BE): Bảng + bật/tắt ghi âm
**Files:** migration `Modules/Assign/Database/Migrations/2026_12_04_000001_create_meeting_online_recordings_table.php`; model
`Entities/Meeting/Online/MeetingOnlineRecording.php`; `Services/Meeting/Online/LiveKitEgress.php`; `MeetingOnlineService` (start/stop);
`MeetingOnlineController` + route; `config/meeting_online.php` khối `recording`; `LiveKitToken::forRecord(room)` (THÊM, không đổi hàm cũ).
- Bảng `meeting_online_recordings` (mỗi dòng = 1 đoạn bật–tắt): `room_id`, `meeting_id`, `session_started_at` (= rooms.started_at của phiên),
  `egress_id` (unique), `status` (starting / active / ending / done / failed), `started_by` (employee), `stopped_by`, `started_at`, `ended_at`,
  `file_key`, `file_size`, `duration_ms`, `error`, `meeting_ai_minute_id` (null tới khi nối), `merged_at`, timestamps. Index (room_id, session_started_at).
- `POST assign/meetings/{id}/online-room/recording` `{action: start|stop}`: chỉ acting host (403), phòng phải live (409), khoá dòng phòng;
  start khi đang có đoạn starting/active ⇒ trả trạng thái hiện tại (không tạo đoạn 2); Egress lỗi/chưa cấu hình ⇒ 503 câu rõ. Thành công ⇒
  `UpdateRoomMetadata` `{recording: true|false, recording_since}` (giữ các khoá metadata khác nếu có).
- Config: `recording.enabled` (rỗng / false ⇒ ẩn nút), `recording.s3_prefix`, `recording.max_hours` (mặc định 4 — truyền vào egress để tự dừng).
- PHPUnit (Http::fake Twirp Egress + RoomService): không phải chủ trì 403; khách 401; phòng chưa live 409; start 2 lần ⇒ 1 đoạn;
  stop khi không ghi ⇒ 200 không gọi Egress; Egress 500 ⇒ 503 và không còn dòng starting; metadata gửi đúng; khoá token có `roomRecord`.

### Task 24 (BE): Webhook egress + nối file ⇒ biên bản AI
**Files:** `ChatCallController` (nhánh webhook egress `mtg_`), `MeetingOnlineService::onEgress*`, job `Jobs/FinalizeMeetingRecording.php`
(queue `meeting_ai`, có ffmpeg), `Services/Meeting/Online/MeetingRecordingMinuteCreator.php`.
- `egress_started` ⇒ active; `egress_ended` ⇒ done (file_key/size/duration từ `fileResults`) hoặc failed (`error`) ⇒ nếu là đoạn đang ghi thì
  tắt cờ metadata + broadcast. Sự kiện không khớp `egress_id` ⇒ bỏ qua, log.
- `room_finished` / đóng phòng / `endMeeting` ⇒ stop mọi đoạn đang ghi của phòng, rồi dispatch `FinalizeMeetingRecording(room_id, session_started_at)`.
- Job: chờ mọi đoạn của phiên hết starting/active/ending (hẹn lại 1 phút, tối đa 30 phút ⇒ coi như failed); 0 đoạn done ⇒ thôi (ghi nhật ký);
  tải đoạn done từ S3 ⇒ `ffmpeg -f concat` (cùng codec, không mã hoá lại) ⇒ lưu `meeting-ai/<meeting_id>/rec_<...>.ogg` trên `meeting_ai.disk`;
  phiếu đang bận ⇒ `release(300)` (đếm tới 24 giờ); tạo minute (`audio_name` = "Ghi âm phòng họp <ngày giờ>.ogg", `created_by` = người bật ghi đầu
  tiên); gắn `meeting_ai_minute_id` + `merged_at`; xoá đoạn trên S3. Chạy lại job ⇒ không tạo minute thứ 2 (kiểm `merged_at` dưới khoá).
- PHPUnit: webhook từng trạng thái; room_finished stop + dispatch; job nối 2 đoạn (Storage::fake + ffmpeg giả qua Process/ binder) ⇒ 1 minute,
  is_current đổi, `TranscribeMeetingAudio` được gửi (Queue::fake); bận ⇒ release; chạy 2 lần ⇒ 1 minute; mọi đoạn failed ⇒ không minute.

### Task 25 (FE): Nút ghi âm + thông báo
**Files:** `RoomControlBar.vue`, `RoomShell.vue`, `meetingRoom.js` (đọc room metadata), `pages/hop/_code.vue` + `LobbyWaiting.vue`,
`MeetingOnlineLog.vue`; theo mockup v2 (chỗ ghi âm ở thanh đầu đã chừa từ Task 18).
- Chủ trì: nút "Ghi âm" (xác nhận "Mọi người trong phòng sẽ thấy thông báo đang ghi âm") / "Dừng ghi"; lỗi 503 ⇒ toast câu của BE.
- Mọi người (cả khách, cả người vào sau): chấm đỏ + "Cuộc họp đang được ghi âm" ở thanh đầu khi metadata `recording=true`; toast 1 lần khi
  bắt đầu / dừng. Trang /hop + phòng chờ: dòng nhắc khi `recording`.
- Phiếu (khối họp trực tuyến): các đoạn ghi (giờ, thời lượng, ai bật) + trạng thái "Đang nối file / Đã tạo biên bản AI" + nút mở tab Biên bản.
- Kiểm Playwright đo DOM ở 1440×900 và 390×844 (CLAUDE.md).

### Task 26: Kiểm tổng GĐ3
- [x] E2E (môi trường Task 22): chủ trì bật ⇒ NV 34 + khách thấy thông báo; người vào sau thấy ngay; không phải chủ trì không có nút;
  dừng ⇒ hết thông báo; bật–tắt 2 đoạn ⇒ kết thúc phòng ⇒ phiếu có 1 bản biên bản AI mới trạng thái "đang chuyển chữ" (local không chạy Whisper).
- [x] Chạy lại 3 spec meeting-online cũ + PHPUnit MeetingOnline + MeetingAi; soát tổng GĐ3; cập nhật `chay-thu-local.md` + mục deploy.

### Deploy GĐ3 (chưa làm, mỗi bước hỏi user)
- GĐ0 Task 0.3 trên máy chủ thật (đo CPU) ⇒ chốt chỗ chạy Egress (VM .104 nâng cấp hoặc máy mới).
- LiveKit prod: thêm `redis`, cài `livekit/egress`, khởi động lại (hỏi giờ). S3: khoá + prefix cho Egress (không public).
- HRM: migration `2026_12_04_000001_*`, `.env` `MEETING_ONLINE_RECORDING=true`, `MEETING_ONLINE_REC_S3_*` (nên khoá S3 riêng chỉ quyền prefix ghi âm — để trống sẽ dùng `AWS_*` và gửi khoá chính sang Egress), `MEETING_ONLINE_REC_MAX_HOURS`, `MEETING_ONLINE_FFMPEG`; LiveKit URL phải wss/https; webhook LiveKit gửi cả `egress_*`; worker `meeting_ai` chạy Finalize + StopMeetingRecording; thử 1 lượt Whisper thật trên file OGG nối ở dev-hrm trước khi bật prod, ffmpeg đã có (biên bản AI), worker `meeting_ai` đang chạy.

## GĐ4 — Phòng họp trên app TPE (chi tiết, viết 04/12/2026)

**User chốt 04/12:** phạm vi ĐẦY ĐỦ như web, trừ việc tự chia sẻ màn hình của mình (vẫn XEM được màn hình người khác chia sẻ). Code phải được user cho phép riêng.
**Nhánh:** TPE_APP `feature/hop-truc-tuyen` từ `develop` (chốt 03/12). BE dùng lại API GĐ1–GĐ3 trên `gop_db-hop-truc-tuyen` (chỉ sửa BE nếu thiếu, hỏi trước).
**Luật làm app** (TPE_APP/CLAUDE.md + bộ skill `app-*` ở HRM/.claude/skills): `fvm flutter`; hỏi trước khi sửa widget dùng chung (`common_view/`, `custom_view/`, `base/`, `utils/`); mọi nút có icon (`PrimaryButton`/`SecondaryButton`/`DangerButton`); "xong" = đã thử trên máy ảo (skill `app-simulator-test`). Subagent chỉ code + `flutter analyze` + unit test; **phiên chính tự chạy máy ảo** (bài học: agent nền không build/simulator).

### Cách làm (Claude chốt, user sửa được)
- **Tái dùng phần gọi 1–1** (`ui/chat/call/`): mẫu `CallMedia` → viết `MeetingMedia` (nhiều người: danh sách participant + track camera/màn hình/mic theo từng người, người đang nói), `LiveKitMeetingMedia` thật + bản giả để unit test; dùng lại `AppCallPermissions`/`CallPermissionPrompt`, `CallWakelock`, `CallGlassBar`/`CallBarButton`/`CallChip`/`CallClock`, `VideoTrackRenderer`, loa (`setSpeakerOutputPreferred`), `ChatPersonAvatar` + dòng chức danh (mã phòng) + chip công ty (luật `company_code ≠ meeting_company_code` như web).
- **Không đổ chuông / không CallKit** (họp không có cuộc gọi đến). Xuống nền: giữ tiếng (iOS UIBackgroundModes `audio` đã có ở 3 flavor TPE), camera tự tạm dừng như gọi 1–1; Android dùng foreground service + PiP sẵn có (xem chỗ đang gắn cứng `CallController` ⇒ tách giao diện nhỏ nếu cần — hỏi trước khi sửa file dùng chung).
- **Đang gọi 1–1 thì không vào họp được và ngược lại** (1 phiên media tại 1 thời điểm) — báo câu rõ.
- **Realtime trong phòng** theo gói data LiveKit từ máy chủ như web (`from` null): `host.changed`, `recording.changed`, `chat.message`, `lobby.changed`, các gói mời ra / tắt mic. Đọc metadata phòng/participant như web (`roomPeople.js` là chuẩn: hồ sơ, ẩn máy ghi `kind == EGRESS` / `EG_`). Nối lại ⇒ `GET state` (chủ trì, ghi âm, `host_grace_remaining_ms` ⇒ hẹn hỏi lại như web).
- **Thiết bị gửi lên join:** `device: ios|android`.
- **Ngoài phạm vi:** khách vào bằng app (khách vẫn dùng link web), tự chia sẻ màn hình, push mời vào họp, ghi hình.

### Task 27: Mockup app (thiết kế, không phải source)
- [x] (05/12, vẽ ở `hop-truc-tuyen-app.pen`) Vẽ trong `meeting-mobile.pen` (khu mới, theo khuôn màn gọi 1–1 của app + màu navy web v2), các khung: (1) Hub phiếu Meeting có khối "Họp trực tuyến" + nút "Vào họp" (trạng thái: chưa mở · đang họp x người · đã đóng) và thẻ meeting trong lịch có nút vào nhanh; (2) màn chuẩn bị (xem trước camera, mic, loa); (3) phòng họp dọc: 1 / 2 / 3–4 / 5+ người (vuốt trang), viền người đang nói, biển tên; (4) có người chia sẻ màn hình (dọc + xoay ngang, chạm phóng to); (5) thanh điều khiển + menu ⋯; (6) sheet Người tham gia (tìm nhanh, phòng chờ, thao tác chủ trì) ; (7) sheet Chat; (8) chấm đỏ "Cuộc họp đang được ghi âm" + nút Ghi âm cho chủ trì; (9) cửa sổ thu nhỏ trong app; (10) màn lỗi/kết thúc (chưa mở, đầy, bị mời ra, cuộc họp kết thúc).
- [x] User duyệt mockup ⇒ mới làm Task 28+. (05/12)

### Task 28 (app data): API + model
- `MeetingOnlineApiService` (`@LazySingleton`, theo `chat_call_api_service.dart`): join, leave, state, mute, remove, end, mute-all, transfer-host, recording, messages (GET/POST), lobby (GET, admit, reject, admit-all, reject-all), log. Model join/state/message/lobby; map lỗi join (403/409 not_open+open_at/409 full/410/503) ra câu tiếng Việt.
- `MeetingFormData.onlineRoom` đọc `online_room` {enabled, code, url, status, open_at, close_at, can_join, is_live, used}; thẻ lịch đọc cờ tương ứng nếu API danh sách có (không có ⇒ chỉ hub, ghi lại, hỏi trước khi thêm vào BE).
- Unit test parse + map lỗi.

### Task 29 (app lõi): MeetingRoomController + MeetingMedia
- Vòng đời: chuẩn bị ⇒ join API ⇒ connect ⇒ trong phòng ⇒ nối lại / rời (gọi `leave` rồi ngắt, lỗi vẫn rời) / bị mời ra / kết thúc / phòng đóng. Chặn khi đang gọi 1–1.
- Người tham gia + hồ sơ từ metadata, ẩn máy ghi; người đang nói; track màn hình chia sẻ; chủ trì hiện hành; cờ ghi âm (join + metadata + gói); đồng hồ thời lượng (`started_at` + lệch giờ `server_time`); hẹn hỏi lại chủ trì vắng theo `host_grace_remaining_ms`.
- Unit test bằng `MeetingMedia` giả: vào/ra, đổi chủ trì, ghi âm bật/tắt, bị mời ra, nối lại, máy ghi bị ẩn.

### Task 30 (app UI): màn phòng họp
- Lưới video theo mockup + phân trang, chế độ chia sẻ màn hình, thanh điều khiển (mic, camera, đổi camera, loa, người tham gia, chat, ⋯, rời), chip ghi âm, đồng hồ, biển tên, cửa sổ thu nhỏ trong app.

### Task 31 (app UI): người tham gia, phòng chờ, chủ trì, chat
- Sheet Người tham gia (tìm bỏ dấu), Phòng chờ (cho vào / từ chối / cho tất cả), menu chủ trì (tắt mic, mời ra, trao quyền, tắt mic tất cả, bật/tắt ghi âm, kết thúc cho tất cả — xác nhận bằng `showAppConfirm`), sheet Chat (lịch sử + gửi, tin của mình theo `client_nonce` như web).

### Task 32 (app hệ thống): nền, quyền, lối vào
- Quyền mic/camera (cho vào với mic/camera tắt khi bị từ chối), wakelock, xuống nền giữ tiếng, Android foreground service + PiP, iOS tạm dừng camera khi nền.
- Lối vào: nút "Vào họp" ở Hub (theo `online_room`), thẻ meeting ở lịch/tổng quan; mở phòng từ link `/hop/<mã>` khi đã đăng nhập (nếu app đang xử lý link — kiểm trước).

### Task 33: Kiểm tổng GĐ4
- [x] `flutter analyze` sạch, unit test xanh. (397 test, 05/12)
- [x] (05/12: 1 máy ảo iOS NV 13 + web NV 34 + khách; ĐẠT) Máy ảo iOS (2 máy: NV 13 + NV 34) + web cùng phòng: vào/ra, mic/cam, nói ⇒ viền, chia sẻ màn hình từ web ⇒ app xem, chat 2 chiều, chủ trì trên app tắt mic / mời ra / duyệt khách web / ghi âm / kết thúc, người vào sau thấy ghi âm, rớt mạng (tắt Wi-Fi máy ảo) ⇒ nối lại, xuống nền giữ tiếng. Theo ma trận của skill `app-simulator-test`.
- [x] Android (máy ảo/thiết bị nếu có): PiP + foreground service. (05/12 AVD Android 15 ĐẠT)
- [x] Soát tổng GĐ4; cập nhật `chay-thu-local.md` (chạy app tpeLocal trỏ API :8090 + LiveKit LAN IP).

---

### Checkpoint — 03/12/2026 (tối) — GĐ2 XONG
Vừa hoàn thành: GĐ2 Task 10–16 (subagent-driven, mỗi task soát + soát tổng + 1 lượt sửa cuối). Commit trên nhánh `gop_db-hop-truc-tuyen`:
api 23c84a978..8a286990d, client 5cebacb41..f5fae2a21 (đầu GĐ2 đã merge origin/gop_db). CHƯA push, CHƯA merge.
Test: PHPUnit MeetingOnline 189 OK + 2 unit token OK; e2e guest 25, room 16, phieu 12 passed (chạy lần lượt).
Quyết định đã chốt trong GĐ2: R13–R26 trong sổ wt-hop-truc-tuyen/hrm-api/.superpowers/sdd/plan-meeting-online/progress.md.
CHẶN BẬT PROD: TrustProxies::$proxies = null (file dùng chung) — nếu prod có proxy, mọi khách chung IP ⇒ giới hạn chống spam thành giới hạn toàn hệ thống. Cần user cho kiểm IP thật trên prod + sửa.
Hoãn (ghi sổ): gói chat.message qua LiveKit còn employee_id của nhân viên vào qua phòng chờ; "Từ chối tất cả" bỏ sót dòng chờ đang vắng; dấu mời ra chỉ trong cache; đăng nhập xong không quay lại link; JWT hết hạn trên /hop về /login (code dùng chung).
Bước tiếp theo: user thử tay GĐ2; GĐ0 hạ tầng khi có máy; viết chi tiết GĐ3 (ghi âm ⇒ biên bản AI).
Blocked: push nhánh + xoá 5 dòng files rác — auto-mode chặn, user tự chạy.

### Checkpoint — 05/12/2026 — GĐ4 (app) CODE XONG
- TPE_APP nhánh `feature/hop-truc-tuyen` (worktree `websites/wt-hop-truc-tuyen/tpe-app`, từ origin/develop f4ec292) → HEAD 77852d2, 18 commit, CHƯA push.
- hrm-api `gop_db-hop-truc-tuyen` thêm: c34c6bbf1 (online_room ở danh sách meeting cho app), 2b706b8f9 (gọi 1–1 cho người đang họp ⇒ bận). CHƯA push.
- User chốt 05/12: mockup duyệt (5+ người ô mình nổi, chip xám, chat gửi tệp, 30 người); thẻ Tổng quan có nút Vào họp (BE trả online_room); chặn gọi 1–1 khi đang họp (app + BE trả bận); deep link /hop để sau; PiP Android làm (× chỉ đóng khung).
- Kiểm: 397 unit/widget test; chạy thử iOS máy ảo (NV 13) + web (NV 34) + khách — ảnh scratchpad gd4-test/. Lỗi tìm được khi chạy thử đã sửa (body rỗng const, Hub tải lại, chữ…).
- CÒN: build Android (Kotlin chưa biên dịch) + PiP trên máy; chặn gọi 1–1 qua socket thật; iOS VoIP khi đang họp; danh sách đầy đủ ở tpe-app/.superpowers/sdd/plan/review-gd4-final.md.
- Lỗi có sẵn ngoài GĐ4 (ghi lại): build_runner develop hỏng ở chat_room_page.dart (chatFilePickNotice); chat_call_api_service gửi body `const {}` ⇒ Hủy/Cúp lỗi ở bản debug; màn chọn phân hệ bấm MEETING mở Chấm công (2 lần trên máy ảo, chưa kiểm nguyên nhân).

### Checkpoint — 05/12/2026 (khuya) — wrap up
Vừa hoàn thành: Task 33 phần iOS + soát tổng GĐ4 (đánh dấu ở checkpoint trên). Thử build Android debug tpeLocal (AVD Pixel_API_35).
Đang làm dở: build Android FAIL sau 14' ở `:app:mergeTpeLocalDebugNativeLibs` — "No space left on device" (đầy ổ, KHÔNG phải lỗi code). Chưa rõ compileKotlin đã qua chưa.
Bước tiếp theo (phiên mới, sau khi user restart máy):
1. Kiểm dung lượng trống (`df -h /`), cần ≥ 10 GB cho Gradle.
2. Build lại: trong `wt-hop-truc-tuyen/tpe-app/app`: `fvm flutter build apk --debug --flavor tpeLocal -t lib/main.dart --dart-define=FLAVOR=tpeLocal --dart-define=APP_API_BASE_URL=http://10.0.2.2:8090/api/`.
3. Bật môi trường thử lại (restart máy tắt hết): API :8090 (php -S, hrm-api worktree), Nuxt :3090, LiveKit theo `HRM/.plans/meeting-online/livekit-local.yaml` (sửa node_ip = IP LAN mới), colima + container hrm-egress/hrm-s3, redis.
4. Emulator: `~/Library/Android/sdk/emulator/emulator -avd Pixel_API_35`; adb (không có trong PATH) `~/Library/Android/sdk/platform-tools/adb reverse tcp:7880 tcp:7880` + `tcp:8090` (LIVEKIT_URL=ws://127.0.0.1:7880).
5. Cài APK, vào họp cùng web NV 34, thử PiP (về Home ⇒ khung nổi, nút mic/rời, × chỉ đóng khung), foreground service, và PiP gọi 1–1 không có nút họp.
Blocked: ổ đĩa đầy (user restart máy để giải phóng).
Dữ liệu local chưa trả: phiếu 14126 (giờ đã dời), meeting_employees 41157 (NV 34 thêm vào phiếu). .env worktree hrm-api vẫn ở khối thử (bản gốc .env.bak_goc).

### Checkpoint — 05/12/2026 22:15 — Android ĐẠT
User dọn ổ (không restart). Build Android debug tpeLocal THÀNH CÔNG (Kotlin biên dịch qua). Máy ảo Pixel_API_35 (Android 15), NV 13:
- Vào họp phiếu 14126 ĐẠT (lần đầu "Không vào được" vì mất adb reverse 7880 — môi trường; nối lại + Thử lại thì vào).
- Home ⇒ tự vào PiP (mode=pinned), khung hiện tên + "Chỉ có bạn"; foreground service + thông báo tpe_call_ongoing (2 nút).
- Nút mic trong PiP: tắt mic thật (WebRTC MuteStream 1), biểu tượng đổi, mở lại app thanh nút khớp "Bật mic".
- × của PiP: chỉ đóng khung, vẫn trong phòng (không participant_left, thông báo còn), mở lại app tiếp tục đồng hồ.
- Rời họp trong PiP (chủ trì) ⇒ app bật lên sheet Rời họp/Kết thúc/Huỷ ⇒ Rời họp: POST leave, participant_left, thông báo mất, về Tổng quan.
- Ảnh: scratchpad gd4-test/a01..a08.
Còn chưa kiểm: PiP gọi 1–1 không dính nút họp (local không có socket chat), Android < 12, máy thật, iOS VoIP khi đang họp.
LiveKit local đã khởi động lại với node_ip 192.168.2.4.

### Việc trước khi bật prod — webhook LiveKit nặng (06/12/2026, từ thử tải GĐ0 Task 0.2)
- Đo: 1.218 webhook/~10' thử tải (đều 200) ⇒ hrm-app ~2 lõi CPU; gần hết là sự kiện bị bỏ qua nhưng vẫn khởi động Laravel.
- User duyệt hướng D → A (06/12):
  - D: log nginx có `$request_time` cho cổng TPE — script `nginx-timed-log.sh` (thư mục này), user tự chạy `ssh -p 2225 erp_tpe@124.158.4.24 'bash -s' < nginx-timed-log.sh` (Claude Code chặn sửa nginx prod).
  - A: `public/livekit-webhook.php` + `app/Support/LiveKit/WebhookEarlyFilter.php` (lọc sớm, không cần khoá: chỉ BỎ sự kiện mà CallService/MeetingOnlineService vốn bỏ qua; còn lại require index.php, Laravel kiểm chữ ký như cũ) + test. Khi deploy thêm nginx `location = /api/v1/assign/chat/calls/livekit-webhook` → fastcgi SCRIPT_FILENAME livekit-webhook.php. Claude Code chặn tạo file trong app/ — chờ user mở quyền.
  - Sau: B (xử lý vào/rời phòng họp qua hàng đợi), C (`config:cache`/`event:cache` — rà env() toàn repo, việc riêng).
- 06/12 00:33: D ĐÃ CHẠY (user tự chạy script; bản cũ `/etc/nginx/bak-20261206/`; log mới `/var/log/nginx/tpe-timed.log`, có rt=/urt=). Đo 14 webhook phòng thử `wh-test-0612` (đều là sự kiện bị bỏ qua): **TB 0.170s, 0.149–0.185s** mỗi cái ⇒ chi phí gần như toàn bộ là khởi động Laravel. Đầu giờ 150 người vào cùng lúc ≈ 450 sự kiện × 0.17s ≈ 76 giây-CPU dồn trong vài chục giây ⇒ khớp ~2 lõi lúc thử tải. A sẽ đưa sự kiện bị bỏ về vài ms.
- 06/12 00:45: A CODE XONG (chưa commit — auto mode chặn git commit, user tự commit): `app/Support/LiveKit/WebhookEarlyFilter.php`, `public/livekit-webhook.php`, `tests/Unit/LiveKitWebhookEarlyFilterTest.php` (6 test/30 assertion). Thử thật qua php -S router: sự kiện bị bỏ 200 trong 0.004s; chuyển + sai chữ ký ⇒ 401 (Laravel); chuyển + đúng chữ ký ⇒ 200.
  - **Deploy**: nginx site hrm.eteksofts.com thêm TRƯỚC `location ^~ /api/`:
    `location = /api/v1/assign/chat/calls/livekit-webhook { include snippets/fastcgi-php.conf; fastcgi_param SCRIPT_FILENAME $document_root/livekit-webhook.php; fastcgi_pass unix:/var/run/php/php8.1-fpm.sock; }` (đối chiếu khối `location ~ \.php$` thật của site lúc deploy) ⇒ `nginx -t` ⇒ reload ⇒ đo lại `rt=` webhook trong `tpe-timed.log`.

---
## Checkpoint 06/12/2026 (cuối phiên) — ĐỌC TRƯỚC KHI LÀM TIẾP

**Đã push (chưa merge/deploy):** api `gop_db-hop-truc-tuyen` d9cc71458 · client `gop_db-hop-truc-tuyen` a5e417a51 · TPE_APP `feature/hop-truc-tuyen` d8a21a87.

**Xong trong phiên:**
- GĐ0 hạ tầng: Egress + redis LiveKit, load test, vnstat etekserver, thư hỏi CMC (`hoi-cmc-bang-thong.md`), Task 0.4 ĐẠT sau 2 sửa PROD (nginx stream 443 SNI ⇒ TURN 5349 trên .104; SNAT hairpin trong `/usr/local/sbin/call-ip23.sh`) — chi tiết `ha-tang-gd0.md` §4.
- Lọc sớm webhook `public/livekit-webhook.php` (cần nginx location khi deploy, mẫu ở mục webhook phía trên).
- GĐ5a bảng trắng web + BE: `bang-trang/design.md`, `bang-trang/plan.md`, sổ `bang-trang/so-tien-do-gd5a.md`. Migration `2026_12_07_000001` (đã chạy local).
- Ghi âm chỉ lưu, gửi chuyển chữ tay: `ghi-am-khong-tu-chuyen-chu.md` + `-plan.md` + `-so-tien-do.md`. Migration `2026_12_07_000002` (đã chạy local).

**Việc còn lại:**
1. GĐ5b app bảng trắng — CHỜ user chốt: chỉ xem / vẽ bút tự do + tẩy (đề xuất) / đủ công cụ (so Teams: mobile vẽ được; Meet: không có bảng riêng).
2. Merge + deploy prod TPE — **theo `deploy.md` (06/12, mẫu nginx webhook ở trên SAI, dùng mẫu trong deploy.md)**: nginx location webhook; worker `meeting_ai` (job FinalizeMeetingRecording + FinalizeMeetingWhiteboard, chung hàng với chuyển chữ — cân nhắc worker riêng); S3 ghi âm (`meeting_online.recording.s3.*`) + `meeting_ai.disk`; migrations 2026_12_03_000001, 2026_12_04_000001, 2026_12_07_000001, 2026_12_07_000002 (chạy lẻ `--path`, hỏi user); TrustProxies; build app.
3. Đo lại trên dev: độ trễ lưu nét bảng trắng (local php -S 1–2 s, ngưỡng spec 1 s); thử "Tải PNG" + nghe ghi âm khi API/client khác host (CORS).
4. Tối thứ Hai 07/12: đọc vnstat giờ cao điểm + log LiveKit udp4/tcp4 của người dùng thật (`ha-tang-gd0.md` cuối).
5. Minor còn để lại: xem các sổ tiến độ (mục "minor (deferred)").

**Bẫy môi trường local:** Mac hay đổi IP LAN (192.168.1.58 ↔ 192.168.2.4) ⇒ phòng họp e2e "out" ⇒ sửa `node_ip` trong scratchpad `livekit-meeting.yaml` + `livekit-local.yaml` rồi restart LiveKit theo PID cổng 7880. `.env` hrm-api có 2 dòng DB_PASSWORD (lấy dòng đầu). e2e `meeting-complete-after-minutes` hỏng do storageState của cổng 3091 (không liên quan).

### Checkpoint — 08/12/2026 (wrap up)
Vừa hoàn thành: GĐ5b app xem bảng trắng, đã gộp `develop` TPE_APP `83ddc12e` (chi tiết: `bang-trang/plan-app-xem.md`).
Đang làm dở: không.
Bước tiếp theo: build + phát hành app (liệt kê phần khác trong develop chưa phát hành cho user duyệt trước); web sửa gói tin của người vừa vào phòng bị coi là của máy chủ; K3 đo tải 10 người; P2b nối lại mạng chập chờn; dev hrm_crm chưa có đợt 2. DB local còn role tạm TMP_MO_E2E_* (gỡ bằng `meeting-online-perm.php <hrm-api> revoke`).
Blocked:
