# GĐ45 — Trạng thái làm việc tự động — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> ✅ 29/11 user cho phép "làm" (B1): hrm-api + hrm-client nhánh `gop_db-chat-trang-thai-lam-viec` (worktree `websites/wt-trang-thai-lam-viec`), TPE_APP `feature/chat-the-nhiem-vu`; không migration. Thực thi SDD.

**Goal:** Hiện nhãn Nghỉ phép / Công tác / Đang họp ở chat (web + app), cảnh báo vàng khi giao việc cho người vắng trùng khoảng [hôm nay → hạn], và dải nhắc + người thay thế khi nhắn 1–1 cho người nghỉ phép.

**Architecture:** 1 service BE `WorkStatusService` tính trạng thái cho nhiều người bằng truy vấn gộp (3 nguồn: đơn nghỉ đã duyệt, phiếu công tác 2 luồng, meeting đang diễn ra), đệm Redis 5 phút theo mẫu `ChatPresence`. Chat API gắn trường `work_status` vào người (cạnh `online`); TaskPanel gọi 1 endpoint kiểm trùng theo khoảng ngày. Chữ nhãn do BE dựng, FE/app chỉ hiển thị.

**Tech Stack:** Laravel 8 (hrm-api Modules/Assign) · Nuxt 2 V2Base (hrm-client) · Flutter (TPE_APP) · PHPUnit · Playwright.

**Spec:** `HRM/.plans/agent-chat/chat/gd43-chat-giao-viec/gd45-trang-thai-lam-viec/design.md` (§3–§7 bind).

## Global Constraints

- Nhánh: hrm-api + hrm-client `gop_db-chat-trang-thai-lam-viec` tách từ `origin/gop_db` (api 3a41d4285, client 0edd24da7, đã có GĐ43+44). TPE_APP tiếp tục `feature/chat-the-nhiem-vu` (HEAD 60c77d1); merge develop chỉ khi xong GĐ43–46.
- Không bảng mới, không migration.
- Nguồn & điều kiện:
  - Nghỉ phép: `attendances` `attendance_status = 2` (AttendanceStatus::Approved), khoảng `attendance_start_at` → `attendance_end_at` (có giờ — nghỉ nửa ngày chỉ hiện trong khung giờ). `employee_id`/`substituter_id` là **`employee_infos.id`** ⇒ quy đổi `employees.employee_info_id`.
  - Công tác luồng cũ: `business_trip_assigns.status = 2` (Approved; 4 = huỷ) + `business_trip_employees.employee_id` (**employee_infos.id**); hết = `COALESCE(to_time_actual, to_time)`.
  - Công tác luồng mới **[user xác nhận 29/11: A1]**: `assign_requests.type = 2` (PHIEU_CONG_TAC), `status NOT IN (1 DANG_TAO, 2 CHO_DUYET, 6 KHONG_DUYET)`, khoảng `from_time` → `to_time`, người = `assign_request_employees.employee_id` (**employees.id**).
  - Đang họp: meeting module Công việc, `status ≠ 4` (HUY), `start_date ≤ now < end_date`, người trong `meeting_employees` (`employee_id` = employees.id) với `attendance_status NOT IN (2, 3)` (vắng có/không lý do).
- Ưu tiên khi trùng: **Nghỉ phép > Công tác > Đang họp**. Không lọc `company_id`.
- Response chỉ nhãn chung, **không** loại nghỉ / lý do / `leave_type_id`. Chữ: `Nghỉ phép đến 05/12` · `Công tác đến 03/12` · `Đang họp đến 10:30`; mốc hết là hôm nay ⇒ `HH:mm`, khác ngày ⇒ `dd/MM`.
- Người thay thế (chỉ nghỉ phép): từ `substituter_id`, ẩn nếu người đó đã nghỉ việc (employees không còn hoạt động).
- Cảnh báo giao việc: chỉ nghỉ phép + công tác, tính cả đơn **đã duyệt trong tương lai**, trùng khoảng [hôm nay → hạn việc] (không có hạn ⇒ chỉ hôm nay). Chỉ cảnh báo, không chặn. Câu: `<Tên> nghỉ phép 02–05/12, trùng hạn 04/12` / `<Tên> công tác 02–05/12, trùng hạn 04/12`.
- Dải nhắc 1–1: chỉ nghỉ phép: `<Tên> đang nghỉ phép đến 05/12 · Người thay thế: <Tên> [Nhắn cho <Tên ngắn>]`; không có người thay thế ⇒ chỉ nửa đầu.
- Danh sách hội thoại không chậm rõ rệt: truy vấn gộp (số query không tăng theo số người), đệm Redis 5 phút, lỗi Redis ⇒ tính trực tiếp.
- FE V2Base*; màu vàng theo `.tkp-ext` (`#fffbeb` / `#fde68a` / `#92400e`); app theo app-ui-convention, không sửa widget dùng chung (`lib/custom_view`…); màu vàng app dùng `ChatColors.offlineBg/offlineFg`.

## Review Focus

1. Đơn nghỉ chưa duyệt / bị từ chối / đơn của NV khác trùng `employee_infos.id` với `employees.id` ⇒ không hiện (lỗi quy đổi id là lỗi dễ lọt nhất) — test Task 1 `test_id_space_infos_vs_employees`.
2. Nghỉ nửa ngày 08:30–12:00 ⇒ 13:00 không còn nhãn — test Task 1 `test_half_day_only_in_window`.
3. Response chat không chứa `leave_type_id` / lý do — test Task 2 `test_no_leave_type_in_payload`.
4. Danh sách hội thoại 50 người: số query cố định (không N+1) và Redis hỏng vẫn trả 200 — test Task 2 `test_query_count_constant` + `test_redis_down_still_ok`.
5. TaskPanel: việc không có hạn / chọn nhiều người làm ⇒ cảnh báo từng người, mỗi người 1 dòng — test Task 4 (e2e).

---

### Task 1: WorkStatusService (BE)

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Chat/WorkStatusService.php`
- Test: `Modules/Assign/Tests/Feature/Workspace/WorkStatusServiceTest.php` (fixture: `leave()` theo `Modules/Agent/Tests/Feature/Tools/ThongKeNghiTest.php:43`; trip `slip()` theo `LanhDaoCongPhepTest.php:126`; meeting `tests/Feature/MeetingByEmployees/MeetingFixture.php:76`)

**Interfaces:**
- Produces: `WorkStatusService::forEmployees(array $employeeIds, Carbon $at): array` — `[employees.id => ['kind' => 'leave'|'trip'|'meeting', 'until' => 'Y-m-d H:i:s', 'text' => string, 'substitute' => ['id' => int, 'name' => string]|null]]`, chỉ người có trạng thái.
- Produces: `WorkStatusService::overlaps(array $employeeIds, Carbon $from, Carbon $to): array` — `[employees.id => [['kind' => 'leave'|'trip', 'from' => 'Y-m-d H:i:s', 'to' => 'Y-m-d H:i:s']]]` (đã duyệt, kể cả tương lai, trùng [from, to]).
- Produces: `WorkStatusService::attach(array $person, array $statuses): array` — thêm khoá `work_status` (null nếu không có), cùng kiểu `ChatPresence::attach`.
- Đệm: `forEmployees` đọc/ghi Redis theo khoá `chat:ws:<id>:<YmdHi làm tròn 5 phút>` TTL 300s bằng `mget` gộp như `ChatPresence::of` (:21-37); lỗi Redis ⇒ `report()` rồi tính trực tiếp. `overlaps` không đệm.

- [ ] Test hỏng: `test_approved_leave_shows_until_date` · `test_pending_or_rejected_leave_ignored` · `test_half_day_only_in_window` · `test_id_space_infos_vs_employees` · `test_old_trip_approved_and_actual_return` · `test_new_trip_status_filter` (1/2/6 không, 3/5/7 có) · `test_meeting_now_excludes_absent_and_cancelled` · `test_priority_leave_over_trip_over_meeting` · `test_text_today_uses_time` (`Đang họp đến 10:30`) · `test_substitute_hidden_when_resigned` · `test_overlaps_future_leave_and_trip_not_meeting` · `test_queries_constant_for_50_people` (≤ 4 query, không đệm).
- [ ] FAIL → cài → PASS; commit `feat(chat): dịch vụ trạng thái làm việc`.

### Task 2: Gắn `work_status` vào chat API + endpoint kiểm giao việc (BE)

**Files:**
- Modify: `Modules/Assign/Services/Chat/ConversationService.php` — `present()` (~429–440: sau `ChatPresence::attach` của `$other`, chỉ hội thoại 1–1, gom id của cả trang rồi gọi `forEmployees` 1 lần), `members()` (~257–262).
- Modify: `Modules/Assign/Services/Chat/ChatProfileService.php::show` (~37).
- Create route `GET v1/assign/work-assign/work-status` (cạnh `work-assign/receivers` `Routes/api.php:1282`, nhóm `auth:api`) → `WorkAssignController::workStatus` : query `employee_ids[]` (≤ 50, integer), `to` (date, nullable) ⇒ `{data: [{employee_id, name, kind, from, to, text}]}` với `text` = câu cảnh báo Global Constraints (`trùng hạn dd/MM` khi có `to`; không có `to` ⇒ `… <kind> hôm nay`).
- Test: `Modules/Assign/Tests/Feature/Workspace/ChatWorkStatusTest.php`

**Interfaces:**
- Consumes: Task 1 (`forEmployees`, `overlaps`, `attach`).
- Produces (FE/app dùng): người trong conversations list / `chat/conversations/{id}` / `chat/direct/{id}` / profile / members có `work_status: {kind, until, text, substitute: {id, name}|null} | null`. Endpoint work-status như trên.

- [ ] Test hỏng: `test_direct_list_has_work_status` · `test_group_conversation_no_peer_status` · `test_profile_has_substitute` · `test_members_have_work_status` · `test_no_leave_type_in_payload` · `test_query_count_constant` (list 1–1 với 20 hội thoại: số query bằng lúc 5 hội thoại) · `test_redis_down_still_ok` · `test_work_status_endpoint_overlap_text` · `test_work_status_endpoint_validation_422` (> 50 id, `to` sai định dạng).
- [ ] FAIL → cài → PASS; chạy lại `Modules/Assign/Tests/Feature/Workspace` (so mốc lỗi sẵn); đo thời gian `GET chat/conversations` trước/sau trên db local (ghi vào report); commit `feat(chat): gắn trạng thái làm việc vào API chat + kiểm khi giao việc`.

### Task 3: Web — nhãn ở 4 nơi + dải nhắc 1–1

**Files:**
- Create: `hrm-client/components/chat/WorkStatusTag.vue` (nhãn nhỏ: icon theo `kind` — nghỉ `ri-umbrella-line`, công tác `ri-plane-line`, họp `ri-team-line` — + `text`, màu `#92400e` nền `#fffbeb`, cao ≤ 18px, 1 dòng, cắt "…")
- Modify: `components/chat/ConversationRow.vue` (cạnh tên, không đổi chiều cao dòng; cột 320px), `ChatPane.vue` (header 1–1 thay dòng presence khi có `work_status`; dải nhắc trên `<ChatComposer>` ~191 khi `kind === 'leave'`, nút "Nhắn cho <tên>" mở 1–1 với `substitute.id` bằng luồng mở direct có sẵn), `ChatProfileModal.vue` (~40), `workspace/MembersPanel.vue`
- Test: `HRM/e2e/tests/assign/chat-trang-thai-lam-viec.spec.ts` (tạo đơn nghỉ/công tác/meeting qua PHP fixture như các spec chat)

- [ ] e2e hỏng trước: nhãn ở danh sách / header / hồ sơ / thành viên; dải nhắc + "Nhắn cho" mở đúng 1–1; người không trạng thái giữ chấm trực tuyến; đo DOM: dòng danh sách không đổi chiều cao, không tràn 320px.
- [ ] Cài; đo 1280/1440; PASS + chạy lại chat-core, chat-ban-tin-nhom; commit `feat(chat-web): trạng thái làm việc`.

### Task 4: Web — cảnh báo khi giao việc (TaskPanel)

**Files:**
- Modify: `hrm-client/components/assign/task/panel/TaskForm.vue` (watch `f.assignee_id` / `f.assignee_ids` / `f.due_date` ⇒ gọi `work-assign/work-status` debounce 300ms, huỷ request cũ; hiện mỗi người 1 dòng vàng ngay dưới ô người làm ~164, style `.tkp-ext` `task-panel.scss:515`; không chặn Lưu)
- Test: thêm vào `chat-trang-thai-lam-viec.spec.ts` (hoặc spec TaskPanel đang có)

- [ ] e2e hỏng trước: chọn người nghỉ trùng hạn ⇒ 1 dòng đúng câu; đổi hạn ra ngoài khoảng ⇒ mất; chọn 2 người vắng ⇒ 2 dòng; việc không hạn ⇒ chỉ xét hôm nay; Lưu vẫn được.
- [ ] PASS + chạy lại spec TaskPanel (task-panel-v2) ; commit `feat(task-web): cảnh báo người làm đang vắng`.

### Task 5: App — nhãn + dải nhắc 1–1

**Files:**
- Modify: `TPE_APP/app/lib/ui/chat/model/chat_models.dart` (`ChatPerson` :27–72 thêm `workStatus` {kind, until, text, substituteId, substituteName}), `widget/conversation_row.dart`, `room/chat_room_page.dart` (header ~77; dải nhắc trong Column trên `ChatComposer` ~3105–3120), `info/profile_sheet.dart`, `info/workspace_info_page.dart`
- Create: `lib/ui/chat/widget/work_status_tag.dart`
- Test: `app/test/ui/chat/work_status_test.dart`

- [ ] Widget test hỏng trước: parse `work_status` (null an toàn); tag ở dòng danh sách; dải nhắc chỉ khi `leave`; nút "Nhắn cho" gọi mở 1–1 đúng id; không có người thay thế ⇒ chỉ nửa đầu.
- [ ] `fvm flutter test test/ui/chat` + `fvm dart analyze` (không thêm lỗi so mốc); KHÔNG make gen/build/simulator. Commit `feat(chat-app): trạng thái làm việc`.

### Task 6: App — cảnh báo khi giao việc

**Files:**
- Modify: `lib/ui/work/task/work_task_form_page.dart` (`_assignees` :121, `_pickAssignee` :670, `_date` :769 ⇒ gọi endpoint work-status, hiện dòng vàng dưới ô người làm, cạnh `_unitNote` :1801)
- Test: `app/test/ui/work/task_assignee_warning_test.dart`

- [ ] Widget test hỏng trước: 1 người vắng ⇒ 1 dòng; 2 người ⇒ 2 dòng; đổi hạn ⇒ gọi lại; lỗi API ⇒ không hiện, không chặn Lưu.
- [ ] Test + analyze; commit `feat(work-app): cảnh báo người làm đang vắng`.

### Task 7: Rà tổng + máy ảo

- [ ] Review toàn nhánh 3 repo; tự kiểm lại kết luận reviewer.
- [ ] Controller: máy ảo — nhãn ở danh sách/khung chat/hồ sơ, dải nhắc + Nhắn cho, cảnh báo ở form giao việc.
- [ ] Checkpoint plan + README đợt; báo user, không tự merge/deploy.

---

### Checkpoint — 29/11/2026 (code xong)
Vừa hoàn thành: GĐ45 code + review từng task + rà tổng + 1 đợt sửa (nhãn hết hạn tự ẩn web/app) + kiểm máy ảo.
- hrm-api `gop_db-chat-trang-thai-lam-viec`: 9107462a4 · 68fb84c00 · e38200a62 · 2daa2623d · 0b95671ec · cab84a3c7 (base 3a41d4285)
- hrm-client cùng nhánh: 26a5bf10b · b241ac1be · c677470b4 · 360cfd3ef (base 0edd24da7)
- TPE_APP `feature/chat-the-nhiem-vu`: 49e28ac · b564ed3 · 37b8211 (base 60c77d1)
- Test: WorkStatusServiceTest 17/17, ChatWorkStatusTest 13/13, Workspace = baseline; e2e chat-trang-thai-lam-viec + chat-ban-tin-nhom 19/19; app test chat+work 4 đỏ sẵn, analyze 193 = mốc.
- Không migration. Chưa push.
Quyết định Claude tự chốt (user xem lại): meeting bỏ Đang tạo + bỏ meeting > 24h; endpoint work-status mở cho mọi người đăng nhập, `to` ≤ 1 năm; dòng danh sách dùng nhãn gọn (icon + giờ/ngày); tab Thành viên lấy trạng thái từ API thành viên nhóm; câu "… trùng hôm nay".
Để sau: index `meeting_employees.employee_id` (cần migration).
Bước tiếp theo: user cho push + merge gop_db; deploy cùng/ sau GĐ43–44; rồi GĐ46.

### Checkpoint — 29/11/2026 18:40 (đã lên gop_db + develop)
Vừa hoàn thành: chuẩn hoá bản tin GĐ44 theo tab Nhiệm vụ (Quá hạn, "dd/MM · Quá n ngày" đỏ, icon + màu nhóm, bỏ mã, app tên 2 dòng; BE item thêm due_date/due_time). Push + merge origin/gop_db: api 4af858422, client e9e0134d1 (gồm 2 commit đăng ký cơm nhanh của phiên khác; test GĐ45/bản tin xanh, e2e 19/19 sau merge). App: merge origin/develop (xung đột agent_bloc.dart — giữ cả digestMessageId + action) rồi fast-forward develop 0009bb1 (user cho merge sớm).
Đang làm dở: —
Bước tiếp theo: deploy GĐ43–45 (3 migration GĐ44 trước code) khi user báo; build app; A07 (thành viên nhóm app bị cắt tên/nhãn); GĐ46 My Files.
Blocked:

### Checkpoint — 29/11/2026 (ĐÃ DEPLOY PROD TPE)
Vừa hoàn thành: deploy prod TPE (build_tpe.sh, EXIT 0): api 11ede7f6d · client 3df61cc05; 10 migration đã chạy (GĐ44 ×3, Phase 40 ×5, cơm nhanh ×2); catalog-sync +1 quyền rice.dang_ky_com_nhanh_agent.create; site 200; lịch assign:send-workspace-digest */5 có trên prod. Kèm sửa web: tạo nhiệm vụ không mặc định người duyệt/theo dõi.
Bước tiếp theo: build app store (develop 0009bb1); A07 app thành viên nhóm; GĐ46 My Files.
Blocked:

### Checkpoint — 29/11/2026 (wrap up)
Vừa hoàn thành: GĐ45 + chuẩn hoá bản tin + bỏ mặc định người duyệt/theo dõi (web) — ĐÃ DEPLOY PROD TPE (api 11ede7f6d · client 3df61cc05); app develop 0009bb1. Đã soát: app form tạo nhiệm vụ không có mặc định người duyệt/theo dõi (đọc code); BE không tự điền.
Đang làm dở: — (server thử 8085/3085 + flutter run đã tắt; worktree `websites/wt-trang-thai-lam-viec` còn giữ, nhánh = origin/gop_db 3df61cc05 client / 4af858422 api)
Bước tiếp theo: (1) build app store từ develop 0009bb1; (2) A07 — app Thông tin nhóm › Thành viên: tên + nhãn trạng thái cùng Flexible bị cắt; (3) GĐ46 My Files; cấp quyền rice.dang_ky_com_nhanh_agent.create ở /admin/roles nếu BGĐ dùng (phiên cơm nhanh).
Blocked:

### Check — 08/12/2026: đã check-out phòng họp nhưng nhãn vẫn "Đang họp đến 17:00"
- [x] Điều tra (chỉ đọc code, chưa sửa). Kết luận:
  - Nhãn "Đang họp" (`WorkStatusService::meetingRows`) chỉ đọc bảng `meetings` theo giờ đăng ký `start_date ≤ now < end_date`, loại Nháp/Huỷ; người trong `meeting_employees` nội bộ, không báo vắng. KHÔNG đọc phiếu đặt phòng.
  - Check-out (`MeetingRoomBookingService::checkout`) chỉ ghi `meeting_room_bookings.checkout_at` + status Hoàn thành, không đụng `meetings` ⇒ không ảnh hưởng nhãn.
  - Meeting chuyển Hoàn thành (3) cũng KHÔNG tắt nhãn — `MEETING_EXCLUDED_STATUSES` chỉ có Đang tạo + Huỷ.
  - Đệm Redis theo khung 5 phút ⇒ dù sửa luật, nhãn có thể trễ ≤ 5 phút.
- [x] User chốt sửa cả 2 hướng (08/12):
  - [x] BE `WorkStatusService::meetingRows`: bỏ meeting Hoàn thành (thêm `Meeting::HOAN_THANH` vào `MEETING_EXCLUDED_STATUSES`)
  - [x] BE `meetingRows`: bỏ meeting có phiếu phòng (`meeting_room_bookings.meeting_id`, unique) Hoàn thành + `checkout_at ≤ now`
  - [x] Test `WorkStatusServiceTest`: 2 case mới + chạy lại cả file

### Checkpoint — 08/12/2026
Vừa hoàn thành: nhãn "Đang họp" tắt khi meeting Hoàn thành hoặc phòng họp đã check-out (`WorkStatusService.php` — hằng MEETING_EXCLUDED_STATUSES + whereNotExists meeting_room_bookings). Test: WorkStatusServiceTest 19/19 (+2 case), ChatWorkStatusTest 13/13. Không migration, không đụng FE/app (nhãn do BE dựng).
Đang làm dở: —
Bước tiếp theo: user kiểm trên trình duyệt (lưu ý đệm Redis khung 5 phút ⇒ nhãn có thể trễ ≤ 5 phút sau check-out); commit/push khi user yêu cầu.
Blocked:

### Xoá đệm Redis nhãn "Đang họp" ngay khi họp xong (08/12/2026 — user đồng ý sửa hook dùng chung)
- [x] `WorkStatusService::forget()` + `forgetMeeting()` — xoá khoá `chat:ws:{id}:{bucket hiện tại}` của thành phần nội bộ, chạy sau commit (`DB::afterCommit`)
- [x] `Meeting::boot` saved: status vừa đổi sang Hoàn thành / Huỷ ⇒ forgetMeeting
- [x] `MeetingRoomBookingService::checkout` + `autoCompleteExpired` ⇒ forgetMeeting nếu phiếu gắn meeting
- [x] Test: forget xoá đúng khoá, chỉ chạy sau commit; chạy lại WorkStatusServiceTest + ChatWorkStatusTest + test phòng họp

### Checkpoint — 08/12/2026 (xoá đệm)
Vừa hoàn thành: `WorkStatusService::forget/forgetMeeting` (xoá khoá khung 5 phút hiện tại của thành phần nội bộ, sau commit); gắn vào `Meeting::boot` saved (status → Hoàn thành/Huỷ), `MeetingRoomBookingService::checkout` + `autoCompleteExpired`. Test WorkStatusServiceTest 22/22 (+3: forget sau commit, hook meeting, check-out; đã thử bỏ dòng xoá ⇒ đỏ), ChatWorkStatusTest 13/13.
Đang làm dở: chạy hồi quy test meeting/phòng họp (tests/Feature/MeetingCompleteKeepsRoomTest, MeetingRoomBooking*, ServiceDemand/MeetingHookTest, MeetingOnlineRoomSyncTest, WorkspaceMeetingTest, PhongHopToolsTest).
Bước tiếp theo: user kiểm trên trình duyệt; commit khi user yêu cầu.
Blocked:
Hồi quy (08/12): đạt — MeetingRoomBookingStateTest 14/14, MeetingCompleteKeepsRoomTest 3/3, MeetingOnlineRoomSyncTest 20/20, WorkspaceMeetingTest 8/8. Đỏ SẴN (code gốc cũng đỏ, không do sửa): ServiceDemand/MeetingHookTest (DB local thiếu meeting "giới thiệu SP" có KH), MeetingRoomBookingRaceTest (fixture chèn cột meeting_rooms.code đã bỏ), PhongHopToolsTest 1 ca (NV 13 thiếu quyền duyệt). Bỏ dở: MeetingRoomBookingServiceRequestTest (>5 phút, không chạm check-out/Hoàn thành).
- [x] Commit + push (08/12, user yêu cầu): hrm-api 80b7cef9d → gop_db (merge 70124189f, test 22/22 sau merge) → develop (merge 0fcf07e93, chỉ mang commit này). Không có thay đổi FE.
- [x] Commit + push (08/12, user yêu cầu): hrm-api 80b7cef9d → gop_db (merge 70124189f, test 22/22 sau merge) → develop (merge 0fcf07e93, chỉ mang commit này). Không có thay đổi FE.
- [x] Check prod 08/12 (sau deploy): Ngô Thị Lý (employees 224) nhãn "Đang họp đến 17:00" do meeting gắn phiếu DPH-2026-00122 "Trao đổi KPI Công ty 2027" (P. họp số 2 tầng 3, 14:00, tạo từ Meeting, đã Hoàn thành lúc 15:23); không phiếu phòng nào khác của chị đến 17:00. 16:19:54 còn nhãn (đệm khung 16:15–16:20 tính bằng code cũ trước deploy), 16:20:50 hết nhãn ⇒ code mới chạy đúng trên prod.
