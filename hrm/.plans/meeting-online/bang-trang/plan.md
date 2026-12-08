# Bảng trắng trong họp trực tuyến (GĐ5) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Bảng trắng dùng chung trong phòng họp trực tuyến: web xem + vẽ, chủ trì cấm vẽ từng người, người vào muộn thấy đủ, hết phiên lưu ảnh SVG vào phiếu; app TPE chỉ xem.

**Architecture:** Máy chủ HRM là nguồn đúng duy nhất: nét hoàn chỉnh POST lên API (kiểm quyền, giới hạn) ⇒ lưu DB ⇒ phát cho cả phòng bằng `LiveKitRoomAdmin::sendData`. Nét đang vẽ dở của nhân viên phát thẳng qua data channel LiveKit (lossy) chỉ để xem trước. Hết phiên (móc vào `stopRecordingsAndFinalize`) dựng SVG từ dữ liệu nét ⇒ lưu cạnh ghi âm ⇒ xoá nét.

**Tech Stack:** Laravel 8 (PHP 7.4 local / 8.1 prod TPE), MySQL, LiveKit 1.13 + `livekit-client` 2.23, Nuxt 2 + Vue 2 + bootstrap-vue, Konva (mới thêm), PHPUnit, node:test (Node 20) cho util FE, Playwright `HRM/e2e`; app Flutter (GĐ5b).

**Spec:** `HRM/.plans/meeting-online/bang-trang/design.md` (duyệt 06/12/2026). Nền: `../design.md`, `../plan.md` (GĐ1–GĐ4).

**Mặc định đã chốt (design):** tẩy xoá được nét của bất kỳ ai; hoàn tác chỉ nét mình, không có "làm lại"; một trang; mở bảng = ai cũng được, đóng / xoá cả bảng = chủ trì; bảng và chia sẻ màn hình loại trừ nhau (kiểm ở client); hết phiên ⇒ ảnh + bảng trống.

**Nơi làm:** worktree `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-hop-truc-tuyen/{hrm-api,hrm-client,tpe-app}`, nhánh `gop_db-hop-truc-tuyen` (api, client) và `feature/hop-truc-tuyen` (tpe-app). **Code phải được user cho phép rõ ràng theo từng GĐ** (CLAUDE.md); chạy migration chỉ vào DB local, nêu tên file trước.

## Global Constraints

- Khách (`identity` `g:<rowId>`) giữ `canPublishData=false`; nhân viên `e:<employeeId>`.
- FE: sự kiện `wb.*` (trừ `wb.live`, `wb.live.end`) chỉ nhận khi `onData` trả identity `null` (gửi từ máy chủ); `wb.live*` chỉ nhận từ identity khác `null` và không nằm trong danh sách cấm.
- Payload phát ra / trả cho khách: chỉ `identity` + `display_name` người vẽ, KHÔNG `employee_id` (R27).
- Giới hạn: ≤ 2.000 điểm/nét; điểm là mảng số nguyên phẳng `[x1,y1,x2,y2,…]`; payload `wb.item.added` ≤ 15 KB (BE từ chối 422); chữ ≤ 500 ký tự; ≤ 5.000 nét còn sống/phiên (409); ≤ 10 nét/giây/identity (429).
- Màu cho phép đúng 5 mã: `#212529` (đen), `#dc3545` (đỏ), `#0d6efd` (xanh dương), `#198754` (xanh lá), `#fd7e14` (cam). Độ dày đúng 3 giá trị: `2`, `4`, `8`. Cỡ chữ theo độ dày: 2⇒16, 4⇒24, 8⇒36.
- `kind` ∈ `pen|line|arrow|rect|ellipse|text`.
- Phóng to 25%–400%. Ảnh lưu: SVG, khung = hình bao + lề 40, tối đa 8000×8000 (vượt ⇒ thu tỉ lệ bằng `viewBox`).
- Tên ảnh ở phiếu: `Bảng trắng – HH:mm dd/mm/yyyy` (giờ kết thúc phiên).
- Chuỗi giao diện: "Bảng trắng", "Xoá cả bảng", "Cấm vẽ", "Cho vẽ lại", "Chủ trì đã tắt quyền vẽ của bạn", "Vừa khung", "Tải PNG".
- Chỉ cổng TPE. Không đổi hành vi GĐ1–GĐ4 (chat, ghi âm, phòng chờ).
- FE phải kiểm bằng Playwright đo DOM; test quyền đủ 4 vai: chủ trì, thành viên, khách, người bị cấm. Tài khoản test namdangit.

## Review Focus

1. Người bị cấm gọi thẳng API thêm / xoá nét (bỏ qua giao diện) ⇒ 403, không phát sự kiện — test ở Task 2.
2. Sự kiện `wb.item.added` tới TRONG lúc người vào muộn đang GET bảng ⇒ không mất, không trùng nét — test ở Task 6.
3. Phiên bị kết thúc 2 lần (webhook `room_finished` tới sau khi chủ trì đã bấm kết thúc) ⇒ đúng 1 ảnh — test ở Task 5.
4. Nét có chữ chứa `<`, `&`, `"` hoặc tiếng Việt ⇒ SVG hợp lệ, hiện đúng chữ, không chèn được thẻ — test ở Task 4.
5. Bảng đang mở + chủ trì rời / đổi chủ trì ⇒ chủ trì mới đóng/xoá được, danh sách cấm còn nguyên — test ở Task 2.

---

## GĐ5a — Máy chủ + web

### Task 1: Bảng dữ liệu + model

**Files:**
- Create: `hrm-api/Modules/Assign/Database/Migrations/2026_12_07_000001_create_meeting_online_whiteboard_tables.php`
- Create: `hrm-api/Modules/Assign/Entities/Meeting/Online/MeetingOnlineWhiteboardItem.php`, `MeetingOnlineWhiteboardBan.php`, `MeetingOnlineWhiteboardSnapshot.php`
- Modify: `hrm-api/Modules/Assign/Entities/Meeting/Online/MeetingOnlineRoom.php` (cột mới vào `$casts`/`$fillable`)
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineWhiteboardSchemaTest.php`

**Interfaces:**
- Produces:
  - `meeting_online_rooms`: thêm `whiteboard_open` boolean default false, `whiteboard_opened_by` string(40) nullable (identity).
  - `meeting_online_whiteboard_items`: `id`, `room_id` (index), `session_started_at` datetime nullable, `client_uid` char(36), `identity` string(40), `display_name` string(191), `kind` string(10), `data` json, `deleted_at` nullable, `deleted_by` string(40) nullable, timestamps; unique (`room_id`,`client_uid`); index (`room_id`,`session_started_at`,`deleted_at`).
  - `meeting_online_whiteboard_bans`: `id`, `room_id`, `session_started_at` nullable, `identity` string(40), `banned_by` string(40), timestamps; unique (`room_id`,`session_started_at`,`identity`).
  - `meeting_online_whiteboard_snapshots`: `id`, `room_id`, `meeting_id` (index), `session_started_at` nullable, `ended_at` datetime, `file_key` string, `width` int, `height` int, `item_count` int, timestamps; unique (`room_id`,`session_started_at`).
  - Model: `MeetingOnlineWhiteboardItem` (`$casts = ['data' => 'array']`, scope `alive()` = `whereNull('deleted_at')`, scope `ofSession(MeetingOnlineRoom $r)` theo `session_started_at = $r->started_at` hoặc null như `MeetingOnlineService` dòng ~1010).

- [ ] **Step 1: Viết test** `test_bang_va_cot_bang_trang_ton_tai` (Schema::hasColumns cho 3 bảng + 2 cột phòng) và `test_item_alive_va_of_session` (phiên A có 2 nét trong đó 1 đã xoá, phiên B có 1 nét ⇒ `ofSession(A)->alive()->count() === 1`).
- [ ] **Step 2: Chạy test, thấy FAIL**: `php vendor/bin/phpunit Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineWhiteboardSchemaTest.php`
- [ ] **Step 3: Viết migration + 3 model + sửa `MeetingOnlineRoom`** theo khuôn `2026_12_04_000001_create_meeting_online_recordings_table.php`.
- [ ] **Step 4: Hỏi user rồi mới chạy** `php artisan migrate --path=Modules/Assign/Database/Migrations/2026_12_07_000001_create_meeting_online_whiteboard_tables.php` vào DB local (xem trước bằng `--pretend`). Chạy test ⇒ PASS.
- [ ] **Step 5: Commit** `feat(hop-truc-tuyen): bảng dữ liệu bảng trắng (GĐ5)`

### Task 2: WhiteboardService — luật nghiệp vụ

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Meeting/Online/MeetingWhiteboardService.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineWhiteboardTest.php`

**Interfaces:**
- Consumes: Task 1 models; `MeetingOnlineService::isActingHost(MeetingOnlineRoom, int)` (nhân viên), `$room->acting_host_identity`; `LiveKitRoomAdmin::sendData(string $room, array $payload)`; tên phòng LiveKit như `MeetingOnlineService` đang dùng.
- Produces (mọi hàm nhận `MeetingOnlineParticipant $row` = dòng đang mở của người gọi; trả mảng `['result' => ok|forbidden|banned|closed|too_many|rate_limited|invalid, ...]`, hằng `RESULT_*` trong class):
  - `state(MeetingOnlineRoom $r): array` ⇒ `['open'=>bool,'opened_by'=>?string,'items'=>array,'banned'=>string[]]` (items: `id, client_uid, identity, display_name, kind, data`).
  - `open(MeetingOnlineRoom $r, MeetingOnlineParticipant $row): array` — ai trong phòng cũng được; đã mở ⇒ ok, không phát lại.
  - `close(...)`, `clear(...)` — chỉ người cầm chủ trì (identity = `acting_host_identity`) ⇒ khác ⇒ `forbidden`.
  - `addItem(MeetingOnlineRoom $r, MeetingOnlineParticipant $row, array $input): array` — `$input` = `client_uid, kind, data`; trả thêm `'item'`. Thứ tự kiểm: bảng đóng ⇒ `closed`; bị cấm ⇒ `banned`; sai dạng ⇒ `invalid` (kèm lỗi); ≥ 5.000 nét sống ⇒ `too_many`; > 10 nét/giây/identity ⇒ `rate_limited` (đếm bằng `RateLimiter` khoá `wb:<room>:<identity>`); `client_uid` đã có ⇒ trả item cũ, không phát lại.
  - `removeItem(MeetingOnlineRoom $r, MeetingOnlineParticipant $row, int $itemId): array` — người không bị cấm xoá được nét bất kỳ (tẩy); bảng đóng ⇒ `closed`.
  - `setBan(MeetingOnlineRoom $r, MeetingOnlineParticipant $hostRow, string $identity, bool $banned): array` — chỉ chủ trì; không tự cấm mình (`invalid`).
  - `static validateItem(array $input): array` (lỗi theo trường) — kiểm `kind`, màu (5 mã), độ dày (2/4/8), điểm: mảng số nguyên chẵn phần tử, 2..4000 số (≤ 2.000 điểm) cho `pen`; đúng 4 số cho `line|arrow|rect|ellipse`; `text` có `x,y,text` (1..500 ký tự); `json_encode($payload)` ≤ 15360 byte.
  - Sự kiện phát: `wb.opened {opened_by}`, `wb.closed`, `wb.cleared`, `wb.item.added {item}`, `wb.item.removed {id}`, `wb.ban.changed {identity, banned}`.

- [ ] **Step 1: Viết test** (giả `LiveKitRoomAdmin` bằng `$this->mock`, ghi lại các `sendData`):
  - `test_mo_bang_ai_trong_phong_cung_duoc_va_phat_wb_opened`
  - `test_dong_va_xoa_ca_bang_chi_chu_tri` (thành viên ⇒ forbidden, không phát)
  - `test_them_net_hop_le_luu_va_phat_khong_co_employee_id` (payload `item` không có khoá `employee_id`)
  - `test_them_net_khi_bang_dong_tra_closed`
  - `test_nguoi_bi_cam_them_hoac_xoa_net_tra_banned_va_khong_phat` *(Review Focus 1)*
  - `test_client_uid_trung_tra_net_cu_khong_phat_lai`
  - `test_validate_mau_do_day_kind_diem_chu_va_15kb` (màu `#123456` ⇒ lỗi; 2.001 điểm ⇒ lỗi; text 501 ký tự ⇒ lỗi)
  - `test_qua_5000_net_tra_too_many` · `test_qua_10_net_mot_giay_tra_rate_limited`
  - `test_doi_chu_tri_nguoi_moi_dong_duoc_danh_sach_cam_con` *(Review Focus 5)*
  - `test_cam_khach_ap_theo_identity_g` · `test_chu_tri_khong_tu_cam_minh`
- [ ] **Step 2: Chạy, thấy FAIL.**
- [ ] **Step 3: Viết `MeetingWhiteboardService`** — ghi DB trong transaction + `lockForUpdate` dòng phòng cho open/close/clear/setBan; phát `sendData` sau commit (`DB::afterCommit` hoặc sau `transaction()`), như `MeetingOnlineService` đang làm với chat.
- [ ] **Step 4: Chạy test ⇒ PASS**; chạy lại cả thư mục `Modules/Assign/Tests/Feature/MeetingOnline` ⇒ không đỏ ca cũ.
- [ ] **Step 5: Commit** `feat(hop-truc-tuyen): luật bảng trắng — mở/đóng/vẽ/tẩy/cấm (GĐ5)`

### Task 3: API nhân viên + khách, trạng thái lúc vào phòng

**Files:**
- Modify: `hrm-api/Modules/Assign/Routes/Meeting/api.php` (nhóm `/{id}/online/...` và nhóm `v1/public/meeting-online/{code}`)
- Create: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/MeetingWhiteboardController.php` (nhân viên + khách, 2 nhóm hàm)
- Modify: `MeetingOnlineController::join` / `state` và `MeetingLobbyService` (chỗ trả kết quả duyệt/nối cho khách) — thêm `whiteboard_open`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineWhiteboardApiTest.php`

**Interfaces:**
- Consumes: Task 2 service; `MeetingOnlineService::canChat(Meeting, MeetingOnlineRoom, int)` ⇒ dòng mở của nhân viên; `MeetingLobbyService::chatSession(string $code, ?string $guestHeader)` ⇒ `['result','room','row']` của khách.
- Produces — route (nhân viên, auth:api):
  - `GET  /v1/assign/meeting/{id}/online/whiteboard`
  - `POST /v1/assign/meeting/{id}/online/whiteboard/open|close|clear`
  - `POST /v1/assign/meeting/{id}/online/whiteboard/items` · `DELETE /v1/assign/meeting/{id}/online/whiteboard/items/{itemId}`
  - `POST /v1/assign/meeting/{id}/online/whiteboard/ban` body `{identity, banned}`
  - Khách (header `X-Meeting-Guest`, `throttle:meeting_guest`): `GET /v1/public/meeting-online/{code}/whiteboard`, `POST .../whiteboard/items`, `DELETE .../whiteboard/items/{itemId}`, `POST .../whiteboard/open`.
  - Mã lỗi: `closed`/phòng đóng ⇒ 409, `forbidden`/`banned` ⇒ 403, `invalid` ⇒ 422, `too_many` ⇒ 409 (`status: too_many`), `rate_limited` ⇒ 429. Phản hồi khách lọc như chat khách (không `employee_id`).
  - `join` / `state` (nhân viên) và kết quả nối của khách có thêm `whiteboard_open: bool`.

- [ ] **Step 1: Viết test**: mỗi route ⇒ 200 với người hợp lệ; nhân viên không ở trong phòng ⇒ 403; khách sai token ⇒ 401; khách gọi `close/clear/ban` ⇒ không có route (404); người bị cấm POST items ⇒ 403; phòng đóng ⇒ 409; 11 nét trong 1 giây ⇒ 429; `join` trả `whiteboard_open`.
- [ ] **Step 2: Chạy, thấy FAIL.**
- [ ] **Step 3: Viết controller + route + thêm cờ vào join/state/khách.**
- [ ] **Step 4: PASS + chạy lại cả thư mục MeetingOnline.**
- [ ] **Step 5: Commit** `feat(hop-truc-tuyen): API bảng trắng cho nhân viên và khách (GĐ5)`

### Task 4: Dựng SVG từ dữ liệu nét

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Meeting/Online/WhiteboardSvg.php`
- Test: `hrm-api/tests/Unit/WhiteboardSvgTest.php`

**Interfaces:**
- Produces: `WhiteboardSvg::render(array $items): array` ⇒ `['svg' => string, 'width' => int, 'height' => int]` (`$items` dạng `state()['items']`). Rỗng ⇒ `['svg'=>'','width'=>0,'height'=>0]`.
  - `pen` ⇒ `<path>` (nét tròn đầu `stroke-linecap="round" stroke-linejoin="round"`, không tô); `line` ⇒ `<line>`; `arrow` ⇒ `<line>` + đầu mũi tên `<polygon>` dài 4×độ dày; `rect` ⇒ `<rect>`; `ellipse` ⇒ `<ellipse>` nội tiếp khung 2 điểm; `text` ⇒ `<text>` font `Roboto, Arial, sans-serif`, cỡ theo bảng Global Constraints, xuống dòng bằng `<tspan>`.
  - Nền trắng `<rect fill="#fff">`; khung = hình bao (tính cả độ dày, chữ ước rộng 0.6×cỡ×số ký tự) + lề 40; vượt 8000 ⇒ `width/height` thu tỉ lệ, `viewBox` giữ toạ độ gốc.
  - Mọi chữ qua `htmlspecialchars(..., ENT_XML1 | ENT_QUOTES, 'UTF-8')`; màu chỉ lấy từ 5 mã cho phép (mã khác ⇒ đen).

- [ ] **Step 1: Viết test**: `test_rong_tra_svg_rong`; `test_moi_loai_net_ra_dung_the` (đếm `<path>`, `<line>`, `<rect>` (trừ nền), `<ellipse>`, `<text>`, `<polygon>`); `test_khung_bao_cong_le_40`; `test_vuot_8000_thu_ti_le_giu_viewbox`; `test_chu_tieng_viet_va_ky_tu_dac_biet_hop_le` *(Review Focus 4)* — chữ `Tổng <b>&"x"` ⇒ `simplexml_load_string($svg)` không lỗi và không có phần tử `b`.
- [ ] **Step 2: FAIL. Step 3: Viết. Step 4: PASS.**
- [ ] **Step 5: Commit** `feat(hop-truc-tuyen): dựng ảnh SVG bảng trắng (GĐ5)`

### Task 5: Lưu ảnh khi hết phiên + hiện ở phiếu (API)

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/Meeting/Online/MeetingOnlineService.php` — trong `stopRecordingsAndFinalize(int $roomId, string $roomName, ?Carbon $session, ?int $byEmployeeId)` gọi `MeetingWhiteboardService::finalizeSession(int $roomId, ?Carbon $session)`; `log()` thêm khoá `whiteboards`
- Modify: `MeetingWhiteboardService` (thêm `finalizeSession`)
- Modify: route + `MeetingWhiteboardController` — `GET /v1/assign/meeting/{id}/online/whiteboards/{snapshotId}/url` (kiểm `$meeting->canView()`, trả link ký tạm) + route ký `GET v1/assign/meeting/online-whiteboard/{snapshotId}` (`signed:relative`, `Content-Type: image/svg+xml`, `Content-Disposition: inline`, header `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'`) theo khuôn `MeetingAiMinuteController::audioUrl` / `audioStream`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineWhiteboardFinalizeTest.php`

**Interfaces:**
- Produces:
  - `MeetingWhiteboardService::finalizeSession(int $roomId, ?Carbon $session): ?MeetingOnlineWhiteboardSnapshot` — chạy sau commit; có nét sống ⇒ `WhiteboardSvg::render` ⇒ ghi tệp `whiteboards/<meeting_id>/<room_id>-<YmdHis>.svg` lên `RecordingDisk` (đĩa ghi âm) ⇒ tạo snapshot (`firstOrCreate` theo `room_id`+`session_started_at` ⇒ chạy lại không tạo trùng) ⇒ xoá mềm hết nét phiên, xoá cấm phiên, `whiteboard_open=false`. Không nét ⇒ chỉ dọn, trả null.
  - `log()['whiteboards']`: `[{id, name: "Bảng trắng – HH:mm dd/mm/yyyy", ended_at, width, height, item_count}]`.

- [ ] **Step 1: Viết test**: có nét ⇒ 1 snapshot + tệp tồn tại + nét sống = 0 + `whiteboard_open` false; không nét ⇒ không snapshot; gọi `finalizeSession` 2 lần cùng phiên (giả chủ trì kết thúc rồi webhook `room_finished`) ⇒ đúng 1 snapshot *(Review Focus 3)*; phiên mới sau đó bảng trống; `log()` có `whiteboards` với đúng tên; URL: người không xem được phiếu ⇒ 403, link ký trả `image/svg+xml`, link sai chữ ký ⇒ 403.
- [ ] **Step 2: FAIL. Step 3: Viết. Step 4: PASS + chạy lại cả thư mục MeetingOnline (đặc biệt `MeetingOnlineRecordingFinalizeTest`, `MeetingOnlineWebhookTest`).**
- [ ] **Step 5: Commit** `feat(hop-truc-tuyen): hết phiên lưu ảnh bảng trắng vào phiếu (GĐ5)`

### Task 6: Mô hình bảng phía web (thuần JS, không giao diện)

**Files:**
- Create: `hrm-client/utils/meeting/whiteboardModel.js`
- Test: `hrm-client/tests/unit/meeting/whiteboardModel.test.mjs` (chạy `~/.nvm/versions/node/v20.20.1/bin/node --experimental-default-type=module --test tests/unit/meeting/whiteboardModel.test.mjs`)

**Interfaces:**
- Produces: `export function createWhiteboardModel({ selfIdentity })` ⇒ object:
  - `load(state)` (từ GET: `open, opened_by, items, banned`) — áp các sự kiện đã xếp hàng trong lúc tải, bỏ trùng theo `id`.
  - `beginLoad()` (bắt đầu xếp hàng sự kiện) · `applyServerEvent(evt)` (`wb.opened|closed|cleared|item.added|item.removed|ban.changed`).
  - `addLocal(item)` (nét tạm của mình, key `client_uid`) · `confirmLocal(clientUid, serverItem)` · `dropLocal(clientUid)`.
  - `applyLive(identity, msg)` / `endLive(identity, strokeUid)` — bỏ qua nếu identity bị cấm.
  - `lastOwnItemId()` ⇒ id nét sống mới nhất có `identity === selfIdentity` (cho hoàn tác).
  - Getter: `items` (đã xác nhận + tạm, theo thứ tự), `liveStrokes`, `open`, `isBanned(identity)`.
  - `export function simplifyPoints(points, tolerance)` (Ramer–Douglas–Peucker trên mảng phẳng, làm tròn số nguyên, giữ ≤ 2.000 điểm).

- [ ] **Step 1: Viết test**: sự kiện `item.added` tới giữa `beginLoad()` và `load()` ⇒ có đúng 1 lần *(Review Focus 2)*; `item.added` cùng `client_uid` với nét tạm ⇒ thay, không nhân đôi; `cleared` xoá cả nét tạm; `lastOwnItemId` bỏ qua nét người khác và nét đã xoá; `applyLive` của người bị cấm bị bỏ; `simplifyPoints` giảm 5.000 điểm thẳng hàng còn 2, không vượt 2.000.
- [ ] **Step 2: FAIL. Step 3: Viết. Step 4: PASS.**
- [ ] **Step 5: Commit** `feat(hop-truc-tuyen): mô hình dữ liệu bảng trắng phía web (GĐ5)`

### Task 7: Khung vẽ Konva + gắn vào phòng họp

**Files:**
- Modify: `hrm-client/package.json` (thêm `konva` bản hỗ trợ trình duyệt cũ nhất dự án đang nhắm, ghim phiên bản chính xác)
- Create: `hrm-client/components/meeting/online/RoomWhiteboard.vue` (khung + thanh công cụ)
- Modify: `RoomStage.vue` (khi `whiteboard_open` ⇒ bảng ở khung chính, video thu về dải bên như chia sẻ màn hình), `RoomControlBar.vue` (nút "Bảng trắng"; khoá khi có người chia sẻ màn hình và ngược lại), `RoomShell.vue` (nạp trạng thái từ join/state, nối `onData` vào model), `utils/meeting/meetingOnlineApi.js` + `utils/meeting/meetingGuestApi.js` (hàm gọi API Task 3), `utils/meeting/meetingRoom.js` (`publishLive(payload)` lossy topic `wb.live`, chỉ khi được phát data)

**Interfaces:**
- Consumes: Task 3 API, Task 6 model.
- Produces: `RoomWhiteboard` props `{ model, canDraw: Boolean, isHost: Boolean, api: Object, publishLive: Function|null }`; emits `close`.
- Hành vi chốt: công cụ bút / đường / mũi tên / chữ nhật / ellipse / chữ / tẩy / tay; 5 màu, 3 độ dày (Global Constraints); Ctrl+Z ⇒ `DELETE` nét `lastOwnItemId()`; "Xoá cả bảng" (chỉ chủ trì) qua hộp xác nhận chung của dự án; cuộn ⇒ phóng 25–400%; "Vừa khung"; rê chuột lên nét ⇒ tooltip `display_name`; nét đang vẽ phát `wb.live` ≤ 20 lần/giây, buông ⇒ `simplifyPoints` ⇒ POST; lỗi 403/409/429 ⇒ `dropLocal` + toast; người bị cấm: thanh công cụ mờ + dòng "Chủ trì đã tắt quyền vẽ của bạn", vẫn kéo/phóng.

- [ ] **Step 1: Đọc skill `modal-popup`, `button-convention`, `info-icon-tooltip` trước khi dựng.** Dựng `RoomWhiteboard.vue` + sửa 5 file trên.
- [ ] **Step 2: Kiểm bằng Playwright (2 trình duyệt: namdangit + tài khoản thứ hai có tên trên phiếu), đo DOM**: mở bảng ở A ⇒ B thấy khung chính là bảng (đo `getBoundingClientRect` khung bảng ≥ 60% chiều rộng stage); A vẽ 1 nét ⇒ B có đúng 1 nét trong ≤ 1 giây (đếm node Konva qua `window.__wb` chỉ bật ở dev, hoặc `data-testid` bộ đếm nét); B tải lại trang ⇒ vẫn thấy nét; đang chia sẻ màn hình ⇒ nút bảng `disabled`.
- [ ] **Step 3: Commit** `feat(hop-truc-tuyen): khung vẽ bảng trắng trên web (GĐ5)`

### Task 8: Cấm vẽ trên giao diện + khách

**Files:**
- Modify: `hrm-client/components/meeting/online/RoomPeoplePanel.vue` (menu từng người, chỉ chủ trì: "Cấm vẽ" / "Cho vẽ lại", có biểu tượng đang bị cấm), trang khách `/hop/<code>` dùng `meetingGuestApi`
- Test e2e: `HRM/e2e/tests/meeting-online-whiteboard.spec.ts`

- [ ] **Step 1: Viết e2e (serial) đủ 4 vai**: chủ trì cấm thành viên B ⇒ B thấy dòng "Chủ trì đã tắt quyền vẽ của bạn", công cụ `disabled`, B gọi thẳng `POST …/whiteboard/items` bằng `page.request` ⇒ 403; "Cho vẽ lại" ⇒ B vẽ được; khách (link `/hop/<code>`, chủ trì duyệt) vẽ 1 nét ⇒ nhân viên thấy nét sau khi khách buông; khách không thấy nút "Xoá cả bảng"; thành viên không thấy "Cấm vẽ"; chủ trì "Xoá cả bảng" ⇒ 0 nét ở mọi máy. Kèm các ca Task 7 Step 2.
- [ ] **Step 2: Chạy toàn bộ e2e meeting-online** (đọc dòng tổng kết — serial: ca hỏng làm các ca sau "did not run").
- [ ] **Step 3: Commit** `feat(hop-truc-tuyen): cấm vẽ bảng trắng + bảng trắng cho khách (GĐ5)`

### Task 9: Ảnh bảng trắng ở phiếu Meeting (web)

**Files:**
- Modify: `hrm-client/pages/assign/meeting/components/MeetingOnlineLog.vue` — khối ghi âm đổi tiêu đề "Ghi âm & bảng trắng"; mỗi ảnh: tên, ảnh thu nhỏ (`<img>` từ link ký), bấm ⇒ xem lớn; nút "Tải PNG" (vẽ SVG lên `<canvas>` kích thước gốc ⇒ `toBlob('image/png')` ⇒ tải tên `<tên ảnh>.png`)
- Test e2e: thêm vào `HRM/e2e/tests/meeting-online-whiteboard.spec.ts`

- [ ] **Step 1: Sửa component.**
- [ ] **Step 2: e2e**: sau khi chủ trì "Kết thúc họp" ⇒ phiếu có đúng 1 dòng tên bắt đầu "Bảng trắng – "; `<img>` `naturalWidth > 0`; "Tải PNG" ⇒ sự kiện download đuôi `.png`; tài khoản không xem được phiếu ⇒ không thấy khối (API 403).
- [ ] **Step 3: Chạy lại toàn bộ e2e meeting-online + PHPUnit thư mục MeetingOnline. Commit** `feat(hop-truc-tuyen): ảnh bảng trắng ở phiếu Meeting (GĐ5)`

---

## GĐ5b — App TPE chỉ xem (tóm tắt, viết chi tiết khi bắt đầu)

Làm theo `TPE_APP/CLAUDE.md` + skill `app-*`; worktree `wt-hop-truc-tuyen/tpe-app`.
- Model + API: `app/lib/ui/meeting/online/meeting_online_models.dart` thêm `WhiteboardItem` (đọc `kind/data/identity/display_name`), API GET bảng; `meeting_room_controller.dart` nhận `whiteboard_open` từ join, áp `wb.*` từ máy chủ và `wb.live*` từ người tham gia (cùng luật nguồn như web).
- Vẽ: widget mới `ui/meeting_room_whiteboard.dart` dùng `CustomPainter`, `InteractiveViewer` để kéo/phóng; `meeting_room_stage.dart` hiện bảng ở khung chính khi mở. PiP: giữ video, không hiện bảng.
- Không có công cụ vẽ. Không đổi phần gọi 1–1.
- Phiếu Meeting trên app: kiểm app có chỗ hiện ghi âm của phiếu chưa — chưa có thì KHÔNG làm ảnh bảng ở phiếu (design mục 4).
- Test: unit model + controller (khuôn `app/test/ui/meeting/online/*_test.dart`), chạy simulator theo skill `app-simulator-test`: web vẽ ⇒ app thấy nét; app vào muộn thấy đủ; xoay màn hình giữ góc nhìn.

## Sau khi xong

- Deploy: cùng đợt merge họp trực tuyến (GĐ1–GĐ5) — migration Task 1 chạy lẻ bằng `--path`; không cần đổi nginx thêm.
- Cập nhật `../plan.md` (checkpoint GĐ5) + memory `hop-truc-tuyen-meeting-online`.

---

# ĐỢT 2 — Đủ công cụ + phân trang (kế hoạch 07/12/2026)

**Spec:** `design-cong-cu-phan-trang.md` (duyệt 07/12). **Mockup:** `mockup-cong-cu-phan-trang.html`. **CHƯA được phép code** — hỏi user "làm" trước Task B1.

**Nơi làm:** nhánh mới `gop_db-bang-trang-dot-2` (hrm-api, hrm-client) tách từ `gop_db` SAU khi khoá mic + khung hình đã merge. App không đụng đợt này.

**Migration (1 bản, chỉ DB local khi làm):** `2026_12_08_000001_whiteboard_pages_and_edit.php`
- tạo `meeting_online_whiteboard_pages`: room_id, session_started_at, position, name, background, created_by_identity, deleted_at
- `_items` thêm: page_id (NULL), z_index, version (mặc định 1), locked_by, updated_by; index (room_id, session_started_at, page_id, deleted_at)
- `_rooms` thêm: whiteboard_page_id · `_snapshots` thêm: page_id, page_position, page_name; đổi khoá unique (room, session) ⇒ (room, session, page_id)
- tạo `meeting_online_whiteboard_images`: room_id, session_started_at, file_key, mime, width, height, size, uploaded_by
- Không UPDATE dữ liệu cũ. Buổi họp đang diễn ra lúc deploy: lần đọc / ghi đầu tiên tạo trang 1, nét `page_id` NULL tính là trang 1.

## Ràng buộc đợt 2
- `kind` thêm: `marker, arrow2, polyline, rrect, triangle, diamond, star, callout, note, image, table`. 6 loại cũ giữ nguyên dạng `data` ⇒ nét cũ vẽ được không cần chuyển đổi.
- `data` thêm (đều tuỳ chọn): `dash` solid|dash|dot · `fill` none|light|solid · `rotation` 0–359 · `text`, `size` S|M|L|XL, `bold`, `italic`, `align` · `image_id` · `rows`, `cols`, `cells`.
- Màu: mã hex 6 số bất kỳ (kiểm regex, không còn danh sách cứng). Độ dày 2/4/8/14.
- Giới hạn: 20 trang, 2.000 hình / trang, lô ≤ 50 hình, 10 lệnh / giây / người, gói ≤ 15 KB (lô lớn thì phát `wb.page.dirty` để máy khác tải lại trang), ảnh ≤ 10 MB và 60 ảnh / phiên.
- Chữ trong hình luôn escape khi dựng SVG; ảnh nhúng SVG dạng base64, chỉ jpg / png / webp.
- Tab đang mở bản cũ lúc deploy gặp `kind` lạ: bỏ qua, không lỗi trang.
- Người bị cấm vẽ: mọi API ghi trả 403 (thêm, sửa, xoá, trang, ảnh, con trỏ).

## Điểm phải soi khi review
1. Sửa hình bị khoá bằng cách gọi thẳng API ⇒ 403; chủ trì và người khoá thì được.
2. 2 người kéo cùng 1 hình ⇒ mọi máy ra cùng 1 kết quả (bản có version lớn nhất), không hình ma.
3. Hoàn tác sau khi người khác đã sửa / xoá hình đó ⇒ không ghi đè im lặng: báo "Hình đã được người khác sửa".
4. Chủ trì xoá trang đúng lúc người khác đang vẽ trên trang đó ⇒ họ về trang chủ trì, nét dở bỏ, có báo.
5. Đổi trang nhanh liên tục ⇒ không lẫn hình trang này sang trang kia.
6. Ảnh lưu ở phiếu giống bảng trên màn hình với MỌI loại hình.
7. Khách: không xem được ảnh / trang của phòng khác bằng cách đổi id.

## Phần BE (hrm-api)
- [x] **B1 Migration + entity** `MeetingOnlineWhiteboardPage`, `…Image`; scope `ofPage` (gồm `page_id` NULL = trang 1). Test schema + tương thích nét cũ.
- [x] **B2 Trang** — tách `MeetingWhiteboardPageService`: danh sách, thêm, đổi tên / nền, đổi thứ tự, nhân bản, xoá, chuyển trang chủ trì (`POST whiteboard/current-page`). Gói `wb.page.added|updated|removed|reordered|current`. Test quyền đủ 4 vai, trang cuối không xoá được, trần 20.
- [x] **B3 Loại hình mới** — tách `WhiteboardItemRules` (kiểm + chuẩn hoá `data` từng loại) khỏi `MeetingWhiteboardService`. Test bảng giá trị đúng / sai từng loại.
- [x] **B4 Sửa hình** — `PATCH whiteboard/items` (lô, kèm `version`): di chuyển, cỡ, xoay, kiểu, chữ, lớp, khoá; `POST items` nhận lô; `POST items/restore` cho hoàn tác xoá. Lệch version ⇒ 409 trả bản mới. Gói `wb.items.updated`. Test khoá, cấm, tranh chấp.
- [x] **B5 Ảnh** — tải lên (nhân viên + khách), kiểm nội dung thật, lưu kho ghi âm, link ký tạm theo phòng. Test tệp giả đuôi, quá cỡ, phòng khác.
- [x] **B6 Lưu cuối buổi** — `WhiteboardSvg` vẽ mọi loại mới; `FinalizeMeetingWhiteboard` mỗi trang có hình 1 ảnh, chạy lại không trùng; log phiếu trả tên trang. Test 2 lần kết thúc, trang trống bỏ qua, chữ có `<&"` và tiếng Việt.

## Phần FE (hrm-client)
- [x] **F1 Lõi hình** — `whiteboardShapes.js` vẽ mọi loại mới; `whiteboardModel.js` theo trang + `version`; test node cho thứ tự gói đến lộn xộn.
- [x] **F2 Tách `RoomWhiteboard.vue`** (1.066 dòng) thành khung + `WbToolbar`, `WbPropertyBar`, `WbPager`, `WbTextEditor`; chưa đổi hành vi, 22 ca e2e cũ phải đạt.
- [x] **F3 Chọn và sửa** — Konva Transformer, khung quét, thanh thuộc tính, phím tắt, chép / dán, khoá, lớp; hiện tên người đang kéo.
- [x] **F4 Công cụ** — bút dạ quang, đường, hình, chữ, ghi chú, bảng kẻ, ảnh (chọn / thả / dán), con trỏ chỉ (không lưu).
- [x] **F5 Hoàn tác / làm lại** — ngăn xếp thao tác của mình theo trang.
- [x] **F6 Trang** — thanh trang, khay ảnh nhỏ, theo chủ trì / "Về trang chủ trì", nền bảng, bắt dính lưới.
- [x] **F7 Tải về + phiếu** — PNG trang, PDF tất cả (`jspdf` có sẵn); phiếu Meeting hiện từng trang.

## Kiểm
- [x] **K1 E2e** (2 file: `meeting-online-whiteboard-edit.spec.ts` 9 ca, `meeting-online-whiteboard-pages.spec.ts` 10 ca; chưa có ca 4 vai cùng lúc) — gốc: `meeting-online-whiteboard-2.spec.ts`: 4 vai, 2 người sửa cùng hình, đổi trang nhanh, xoá trang đang vẽ, khách dán ảnh, lưu phiếu nhiều trang. Đo DOM ở 1440 và 390.
- [x] (đã so, còn K7 phông chữ) **K2 So ảnh** bảng trên màn hình với ảnh lưu ở phiếu cho từng loại hình.
- [ ] **K3 Tải** 2.000 hình / trang, 10 người: thời gian mở trang ≤ 2 giây, kéo hình ≥ 30 khung / giây, không giật video.
- [x] (07/12 22:xx) **K4** chạy lại toàn bộ PHPUnit MeetingOnline + e2e meeting-online.
- [x] (BE xong 07/12, chưa commit) **K5 (PHẢI xong trước khi merge) — trần dung lượng ảnh nhúng khi lưu cuối buổi.** Rà bảo mật tự động 07/12 báo, đã đọc code xác nhận (chưa chạy tái hiện): `MeetingWhiteboardImageService::dataUris()` đọc + base64 lại tệp cho TỪNG hình ảnh, không nhớ đệm theo id; `WhiteboardItemRules` không giới hạn số hình dùng chung 1 `image_id` ⇒ 1 ảnh 10 MB dán vài trăm lần làm SVG trang lên hàng GB, job `FinalizeMeetingWhiteboard` hết bộ nhớ / quá 300 giây, buổi họp mất ảnh bảng và nghẽn queue `meeting_ai`. Sửa (chỉ hrm-api, không migration, cần user cho phép): mỗi ảnh nhúng 1 lần trong `<defs>` + `<use>`; trần tổng dung lượng ảnh / trang theo cột `size` (kiểm lúc thêm / dán / khôi phục và trước khi dựng); thu nhỏ ảnh lớn trước khi nhúng; kèm test.

## Thứ tự
B1 → B2 → B3 → B4 → F1 → F2 → F3 → (B5 + F4) → F5 → F6 → (B6 + F7) → K1–K4. Dừng cho user thử trên local sau F3 và sau F6.

### Checkpoint — 07/12/2026 13:00
Vừa hoàn thành: máy chủ B1–B6; web F1, F2, F3, F5 (làm sớm vì đã sửa được hình thì Ctrl+Z phải đúng) + một phần F4 (bút dạ quang, mũi tên 2 đầu, 7 loại hình, gõ chữ trong hình). CHƯA commit cả 2 repo, nhánh `gop_db-bang-trang-dot-2`.
Test: PHPUnit bảng trắng 124/124 · node 28 + 4 · e2e mới `meeting-online-whiteboard-edit.spec.ts` 9/9. Bộ cũ `meeting-online-whiteboard.spec.ts`: 4 đạt rồi W4 đỏ (A không nhận hình B vừa vẽ trong 8 giây) lúc máy tải 16–20 do phiên khác chạy e2e ⇒ CHƯA kết luận, phải chạy lại khi máy rảnh.
Lỗi thật đã bắt + sửa: trang 1 tạo trước khi phiên bắt đầu (mọi nét sau bị từ chối); làm lại (redo) nhanh bị nuốt bước; nét đứt làm hỏng SVG.
Hợp đồng FE ↔ máy chủ: chữ gửi `text` + `lines` + `fs`; chữ rời thêm `w`; hình khung `points` 4 số + `rotation`; đường / bút sửa xong tính lại `points`. Vẽ web phải khớp `WhiteboardSvg.php`. Xem trước khi kéo: `wb.move` (nhân viên phát, không lưu).
Bước tiếp theo: kết luận W4 ⇒ user thử local ⇒ F4 còn lại (ghi chú dán, bảng kẻ, ảnh, con trỏ chỉ, gấp khúc) ⇒ F6 trang ⇒ F7.
Môi trường local đang bật: Nuxt 3090, API 8090, LiveKit 7980, Redis 6399 (tạm, tắt theo PID cổng khi xong; trả LIVEKIT_URL về 7880). Role tạm TMP_MO_E2E_* đang cấp cho NV 13, 24, 25, 34.

### Checkpoint — 07/12/2026 14:20
Vừa hoàn thành: F4 (ghi chú dán, bảng kẻ, ảnh chọn / thả / dán, gấp khúc, con trỏ chỉ), F6 (trang, khay, theo chủ trì, nền, bắt dính lưới), F7 (PNG / PDF trong phòng + phiếu "Tải tất cả (PDF)"). CHƯA commit 2 repo, nhánh `gop_db-bang-trang-dot-2`.
Test: PHPUnit MeetingOnline + Whiteboard 464/464 · tests/Unit/WhiteboardSvgTest 13/13 · node 32 + 4 · e2e whiteboard 22/22, whiteboard-edit 9/9, whiteboard-pages 10/10 (chạy MO_SLOW=4 vì máy nặng).
Lỗi thật đã sửa: (1) kết quả lưu về lúc bảng đang tải lại bị bản tải cũ đè (model `fresh`); (2) `highlighter` 11 ký tự > cột kind varchar(10), DB cắt im lặng ⇒ đổi tên loại thành `marker`; (3) khung vẽ giật tiêu điểm ô đổi tên trang; (4) thao tác vào trang vừa bị xoá.
Tồn: 22 ca tests/Unit/Permission, Rbac, WorkItemPeriod đỏ — không thuộc phần bảng trắng, chưa kiểm nguyên nhân. Chưa chạy lại các bộ e2e phòng họp khác (room, guest, mic-lock, speaker, phieu…). App chưa biết loại hình mới.
Bước tiếp theo: user thử local ⇒ chạy lại e2e phòng họp còn lại ⇒ hỏi commit / push / deploy (BE + web phải lên cùng nhau, có 1 migration).

### Checkpoint — 07/12/2026 14:30 (wrap up)
Vừa hoàn thành: B1–B6, F1–F7, K1; K3 mới đo 1 máy (2.000 hình: vào lại phòng 20,8 giây lúc máy tải nặng, kéo bảng 17 ms / khung), chưa đo 10 người.
Đang làm dở: không có file dở. Code CHƯA commit ở `wt-hop-truc-tuyen/{hrm-api,hrm-client}` nhánh `gop_db-bang-trang-dot-2`; e2e ở `HRM/e2e/tests/assign/meeting-online-whiteboard*.spec.ts` (ngoài git). Chạy e2e: `MO_SLOW=4 bash <scratchpad>/e2e.sh <spec>`.
Bước tiếp theo: user thử local ⇒ K4 chạy lại e2e phòng họp còn lại (room, guest, mic-lock, speaker, phieu, permission, recording-file) ⇒ K2 so ảnh từng loại hình ⇒ hỏi commit / push / deploy (BE + web lên cùng nhau; migration `2026_12_08_000001_whiteboard_pages_and_edit` mới chạy DB local).
Blocked: máy local gần hết bộ nhớ (swap ~25/26 GB) do nhiều phiên chạy song song ⇒ e2e phải nới giờ chờ.

### Checkpoint — 07/12/2026 16:40 (commit + push trước khi chuyển máy)
Vừa hoàn thành: user yêu cầu commit + push vì sắp chuyển dữ liệu sang máy mới. ĐÃ COMMIT + PUSH nhánh `gop_db-bang-trang-dot-2`: hrm-api `ba3e8ff0a` · hrm-client `72bba079e` (mỗi repo 1 commit, nhánh mới trên origin). Chưa merge, chưa deploy.
Đang làm dở: không có file dở. KHÔNG commit `.env.bak_goc` (bản gốc .env của worktree, có bí mật) — máy mới phải tự dựng lại .env.
Bước tiếp theo (máy mới): dựng lại worktree từ nhánh trên + `cp -Rc vendor`, chạy lẻ migration `2026_12_08_000001_whiteboard_pages_and_edit` vào DB local (hỏi user), bật LiveKit / API 8090 / Nuxt 3090 (sửa `node_ip`) ⇒ user thử local ⇒ K4 ⇒ K2 ⇒ K3 10 người ⇒ hỏi merge / deploy.
Blocked: e2e `HRM/e2e/tests/assign/meeting-online-*.spec.ts` nằm ngoài git — phải chép tay sang máy mới.

### Checkpoint — 07/12/2026 20:20 (máy mới)
Vừa hoàn thành: kiểm môi trường + TÁI HIỆN K5 bằng cách gọi thẳng `WhiteboardSvg::render` (không DB). Ảnh 10 MB: × 5 hình ⇒ SVG 67 MB / RAM 217 MB; × 20 ⇒ 267 MB / 817 MB (memory_limit 512M ⇒ Fatal ở WhiteboardSvg.php:66); × 60 ⇒ 800 MB / 2.418 MB. Lặp 1 ảnh hay nhiều ảnh KHÁC nhau đều nặng như nhau ⇒ chỉ nhúng 1 lần chưa đủ, phải có trần dung lượng / trang.
Đề xuất sửa K5 (chờ user cho phép): nhúng mỗi ảnh 1 lần (`<defs>` + `<use>`) + trần 40 MB ảnh khác nhau / trang (kiểm khi thêm / dán / khôi phục), kèm test. Chưa thu nhỏ ảnh.
Môi trường máy mới: worktree, vendor, .env, DB local (migration tới `2026_12_08_000001` đã chạy), 10 spec e2e còn đủ. THIẾU `node_modules` ở mọi checkout client và binary LiveKit; `.env` API đang trỏ LIVEKIT_URL 7980 (trả về 7880); `node_ip` hiện 192.168.2.5. Nhánh chậm origin/gop_db: api 12, client 13 commit.
Bước tiếp theo: user cho phép K5 ⇒ dựng môi trường, user thử tay ⇒ K4 ⇒ K2 ⇒ K3 ⇒ hỏi merge / deploy. Việc hẹn tối 07/12 (vnstat + log LiveKit) CHƯA làm.

### Checkpoint — 07/12/2026 20:40
Vừa hoàn thành: K5 phía hrm-api (user cho phép), CHƯA commit, nhánh `gop_db-bang-trang-dot-2`: `WhiteboardSvg` nhúng mỗi ảnh 1 lần (`<defs>` + `<use>`); trần `MAX_PAGE_BYTES` 40 MB ảnh khác nhau / trang, kiểm ở thêm / dán / sửa (đổi image_id) / khôi phục ⇒ 409 `images_too_big` (thêm 1 case ở `MeetingWhiteboardController`). Không thu nhỏ ảnh.
Đo: ảnh 10 MB × 60 hình 2.418 ⇒ 57 MB RAM; trang đầy 40 MB ⇒ 177–207 MB. Ảnh Chrome bản cũ / mới trùng (PSNR 104 dB). PHPUnit MeetingOnline 420/420, lọc Whiteboard 127/127.
Còn: web `SAVE_ERROR` (RoomWhiteboard.vue) chưa có mã `images_too_big` ⇒ chèn ảnh mới vượt trần chỉ báo "Không lưu được nét vẽ, thử lại." (dán thì hiện đúng câu). Thêm 1 dòng, chờ user cho phép đụng hrm-client.
Bước tiếp theo: dòng trên ⇒ dựng môi trường ⇒ user thử tay ⇒ K4 e2e ⇒ K2 ⇒ K3.

### Checkpoint — 07/12/2026 21:20
Vừa hoàn thành: web thêm câu `images_too_big` ở `SAVE_ERROR` (RoomWhiteboard.vue, chưa commit); dựng lại môi trường máy mới (Rosetta + npm ci bằng Node 12; LiveKit, log, `e2e.sh <spec>` ở `~/hrm-local-run`; S3 thử 9190; Egress CHƯA bật). Phiếu thử 14126 dời giờ 07/12 20:00 – 08/12 23:30.
E2e: whiteboard-pages 14 đạt (gồm ca mới C2b trần 40 MB); whiteboard-edit đạt ở lượt chạy lại (E1 đỏ lượt đầu, đếm hình chưa đủ 12 trong 15 giây, chưa tìm nguyên nhân); whiteboard ĐỎ ở W2 (bản sao có chờ trang tải xong thì 25/25). Số đạt gồm 3 bước đăng nhập.
**Lỗi thật mới (K6, đã tái hiện):** vẽ ngay khi vừa mở bảng ⇒ mất nét. Lúc đó `model.pageId` = null; GET bảng về thì `syncPages()` (whiteboard/wbPages.js) coi là đổi trang và gọi `cancelDraft()` + `polyFinish(true)` + bỏ chọn. Đo: giữ chuột 13 điểm, trang về ⇒ nét mất, A = B = 0 nét. Sửa đề xuất: lần đầu có trang (null ⇒ id) thì không huỷ thao tác đang làm; thêm ca e2e giữ chuột + GET chậm. CHỜ user cho phép.
Bước tiếp theo: user cho phép K6 + thử tay ⇒ K4 các bộ e2e phòng họp còn lại ⇒ K2 ⇒ K3.

### Checkpoint — 07/12/2026 21:45
Vừa hoàn thành: K6 (user cho phép) — `syncPages()` ở wbPages.js: lần đầu có trang (null ⇒ id) không huỷ nét đang vẽ, giữ lịch sử. Ca hồi quy W1b (giữ GET trang đầu tới khi đang vẽ dở). E2e không thử lại: whiteboard 26 · edit 12 · pages 14 đạt hết (mỗi số gồm 3 bước đăng nhập); E1 chập chờn trước đó nay đạt. CHƯA commit cả 2 repo.
Bước tiếp theo: user thử tay (phiếu 14126) ⇒ K4 các bộ còn lại (room, guest, mic-lock, speaker, phieu, permission, recording-file — cần bật Egress) ⇒ K2 ⇒ K3 ⇒ hỏi commit / merge / deploy.

### Checkpoint — 07/12/2026 (sau K4)
Vừa hoàn thành: K4 — e2e không thử lại, đạt hết: room 24 · guest 30 · mic-lock 8 · speaker 5 · phieu 16 · recording-file 16 · permission 5 (104 ca), cộng 3 bộ bảng trắng trước đó; PHPUnit MeetingOnline 420/420. `e2e.sh` nay chạy `--project=chromium --no-deps` (bước đăng nhập chung cần API :8000, không cần cho các bộ này).
Đang làm dở: không. Code CHƯA commit cả 2 repo.
Bước tiếp theo: K2 so ảnh từng loại hình ⇒ K3 đo 10 người ⇒ user thử tay ⇒ hỏi commit / merge / deploy.

### Checkpoint — 07/12/2026 (sau K2)
Vừa hoàn thành: K2 — so từng điểm ảnh 70 trường hợp (mọi loại hình × dày / đứt / nền / xoay / chữ, 3 loại nền) giữa `renderCanvas` của web và SVG máy chủ mở dạng ảnh trong Chrome, scale 2: hình / nét / nền / ảnh lệch ≤ 0,13%. Có chữ thì lệch 3–34% số điểm có màu, vì phông: SVG mở dạng ảnh không dùng được Roboto của web ⇒ rơi về Arial (ép cả 2 bên Arial ⇒ ≤ 0,28%).
**K7 (chờ user cho phép):** Arial rộng hơn Roboto tới ~7% (chữ đậm, chữ HOA), dòng đã ngắt theo Roboto ⇒ ở ảnh lưu dòng dài có thể lòi khỏi khung (TÍNH từ tỉ lệ, chưa chụp ca lòi thật). Đề xuất đổi phông bảng trắng sang Arial ở cả 2 bên: `WB_FONT` (hrm-client whiteboardShapes.js) + `WhiteboardSvg::textXml` (hrm-api), kèm test.
Bước tiếp theo: K7 ⇒ user thử tay ⇒ K3 đo 10 người ⇒ hỏi commit / merge / deploy.

### Checkpoint — 07/12/2026 (sau K7)
Vừa hoàn thành: K7 (user chọn Arial) — `WB_FONT` (whiteboardShapes.js) + `WhiteboardSvg::FONT` = 'Arial, sans-serif', kèm test. So lại 70 trường hợp: lệch ≤ 0,28%. PHPUnit Whiteboard 128, node 53, e2e whiteboard 23 · edit 9 · pages 11 đạt hết.
Bẫy: `meeting-online-permission.spec.ts` gỡ hết role tạm TMP_MO_E2E_* khi xong ⇒ các bộ khác vào phòng ra `blocked`; cấp lại: `php e2e/tests/assign/helpers/meeting-online-perm.php <hrm-api> grant` (đã cấp lại, đang còn trên DB local; gỡ bằng `revoke` khi xong hẳn).
Đang làm dở: không. CHƯA commit cả 2 repo (nhánh gop_db-bang-trang-dot-2).
Bước tiếp theo: user thử tay phiếu 14126 ⇒ K3 đo 10 người ⇒ hỏi commit / merge / deploy.

### Checkpoint — 07/12/2026 22:34 (ĐÃ DEPLOY PROD TPE)
Vừa hoàn thành: merge `gop_db` + deploy prod TPE (api `09ed4d878` · client `70cde32de`), migration `2026_12_08_000001_whiteboard_pages_and_edit` đã chạy. Phiếu IT: `docs/deploy-prod/2026-12-07-bang-trang-hop-truc-tuyen.md`.
Đang làm dở: không.
Bước tiếp theo: K3 đo 10 người; tìm nguyên nhân P2b chập chờn (full-reconnect: dòng mở của B = 0 dù B vẫn trong phòng, 2/3 lượt; `onParticipantJoined` / `isStaleLeft` giống prod cũ); GĐ5b app xem bảng trắng (chưa code). Dev hrm_crm chưa có đợt 2.
Blocked:

### Checkpoint — 08/12/2026 (wrap up)
Vừa hoàn thành: GĐ5b app xem bảng trắng, đã gộp `develop` TPE_APP `83ddc12e` (chi tiết: `plan-app-xem.md`).
Đang làm dở: không.
Bước tiếp theo: build + phát hành app (liệt kê phần khác trong develop chưa phát hành cho user duyệt trước); web sửa gói tin của người vừa vào phòng bị coi là của máy chủ; K3 đo tải 10 người; P2b nối lại mạng chập chờn; dev hrm_crm chưa có đợt 2. DB local còn role tạm TMP_MO_E2E_* (gỡ bằng `meeting-online-perm.php <hrm-api> revoke`).
Blocked:
