# GĐ43 — Thẻ nhiệm vụ có nút thao tác trong Chat — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> ⚠️ CHƯA được phép code. Trước khi chạy plan phải hỏi user "làm" riêng (CLAUDE.md root): repo · nhánh · file · migration.

**Goal:** Mỗi người làm có thẻ nhiệm vụ trong Chat (nhóm hoặc 1–1) với nút thao tác theo người xem; sửa luôn nghĩa % của báo cáo ngày (tiến độ tổng).

**Architecture:** BE tính danh sách nút theo người xem (`TaskCardActions`) và gắn vào dữ liệu thẻ; FE/app chỉ vẽ nút và gọi **API nhiệm vụ sẵn có** (PUT `tasks/{id}`, gia hạn, `daily-report/save`) — không thêm đường tắt quyền. Thẻ tự gửi khi nhiệm vụ có người làm mới (`TaskCardPoster`, móc vào model event của `Task`). Realtime giữ gói `task.updated` chung, FE gọi 1 API mỏng lấy lại nút của mình.

**Tech Stack:** Laravel 8 (hrm-api, Modules/Assign) · Nuxt 2 + V2Base (hrm-client) · Flutter (TPE_APP) · PHPUnit · Playwright.

**Spec:** `HRM/.plans/agent-chat/chat/gd43-chat-giao-viec/gd43-the-nhiem-vu/design.md` (đọc kèm mục 9–10)

## Global Constraints

- Nhánh: hrm-api + hrm-client `gop_db-chat-the-nhiem-vu` tách từ `origin/gop_db`; TPE_APP `feature/chat-the-nhiem-vu` từ `origin/develop`. Không tự merge.
- Không migration (dự kiến). Nếu phát sinh ⇒ dừng, hỏi user.
- Mọi kiểm quyền ở BE; nút không dùng được thì **ẩn**, không disable. Super admin không bypass.
- FE: `V2Base*`, `button-convention`, `modal-popup`; badge/chữ/màu trạng thái do BE trả.
- App: theo `app-ui-convention`, `app-components`; build store gom sau GĐ45/46 (không build trong GĐ này).
- % tiến độ = **tiến độ tổng** (0–100), cho phép giảm; ghi từ thẻ **giữ nguyên `hours` + `note`** của dòng hôm nay.
- Thẻ tự gửi: không push chat, vẫn tính chưa đọc + đẩy hội thoại lên đầu.
- Chạy test PHPUnit theo đường dẫn: `vendor/bin/phpunit Modules/Assign/Tests/Feature/...` (php 8.1 như worktree chat).

## Review Focus

1. Người không có quyền gọi thẳng API khi nút bị ẩn ⇒ BE vẫn chặn (403/422) — ca test ở Task 2 và Task 6.
2. Hai người cùng bấm (người A đổi trạng thái trước) ⇒ thẻ của B nhận lỗi BE + tự tải lại nút, không kẹt — Task 6 (e2e).
3. Đổi người làm nhiều lần ⇒ người làm mới có thẻ, không gửi trùng thẻ vào cùng hội thoại — Task 3.
4. App 2.4.0 cũ nhận thẻ 1–1 không có nút ⇒ vẫn hiện thẻ đọc được (không `moved`, không bong bóng trống) — Task 4.
5. Tin chữ gửi ngay trước một thẻ tự gửi vẫn được push (push chỉ xét tin mới nhất) — Task 3.

---

### Task 1: Báo cáo ngày — % là tiến độ tổng

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/TaskService.php` (`saveDailyReport` ~2018–2080, `formatDailyReportTask` ~2154)
- Modify: `hrm-client/pages/assign/tasks/daily-report.vue` (~284–306)
- Test: `hrm-api/Modules/Assign/Tests/Feature/Task/DailyReportProgressTest.php` (mới — hiện chưa có test nào)

**Interfaces:**
- Produces: `saveDailyReport` chấp nhận `progress_logs[].hours` vắng mặt ⇒ giữ `hours`/`note` cũ của dòng hôm nay (Task 5 dùng để ghi % từ thẻ).

- [ ] **Step 1: Test hỏng trước**
  - `test_each_day_percent_is_total_not_increment`: hôm qua 60, hôm nay lưu 70 ⇒ 200 OK, `tasks.progress_pct = 70` (code cũ báo "Tổng tiến độ vượt 100%").
  - `test_percent_can_decrease`: hôm qua 60, hôm nay 50 ⇒ OK, `progress_pct = 50`.
  - `test_percent_over_100_rejected`: 101 ⇒ lỗi.
  - `test_missing_hours_keeps_existing_hours_and_note`: dòng hôm nay có `hours=3, note='x'`, lưu lại chỉ `progress_pct=80` ⇒ `hours=3, note='x'`.
  - `test_total_progress_pct_is_latest_log`: log 30, 60 ⇒ `total_progress_pct = 60`.
- [ ] **Step 2:** chạy `vendor/bin/phpunit Modules/Assign/Tests/Feature/Task/DailyReportProgressTest.php` ⇒ FAIL.
- [ ] **Step 3:** bỏ kiểm `sum ≤ 100` (thay bằng 0–100 mỗi lần); `hours`/`note` không gửi ⇒ không ghi đè; `total_progress_pct` = `progress_pct` của log `report_date` lớn nhất.
- [ ] **Step 4:** FE `daily-report.vue`: bỏ kiểm cộng dồn + câu "Tổng tiến độ vượt 100%…" + toast tương ứng; giữ kiểm 0–100.
- [ ] **Step 5:** test PASS; chạy thêm `Modules/Assign/Tests/Feature/Task/TaskV2ApiTest.php` (không đỏ thêm). Kiểm Playwright màn `/assign/tasks/daily-report`: nhập 60 rồi 70 hai ngày không báo lỗi (đo DOM: không còn `.invalid-feedback` chứa "vượt 100%").
- [ ] **Step 6: Commit** `fix(assign): báo cáo ngày coi % là tiến độ tổng`

### Task 2: Danh sách nút theo người xem trên thẻ

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Chat/TaskCardActions.php`
- Modify: `hrm-api/Modules/Assign/Services/Chat/ChatPresenter.php` (`taskCard()` ~309–351, `$inGroup` ~136, `cardCodes` ~443)
- Create route + method: `GET v1/assign/chat/task-cards/{task}` trong `Modules/Assign/Routes/Chat/api.php` → `ChatController::taskCard`
- Test: `hrm-api/Modules/Assign/Tests/Feature/Workspace/ChatTaskCardActionsTest.php` (mới)

**Interfaces:**
- Produces: `TaskCardActions::for(Task $task): array` — người xem = `auth()->id()`; trả mảng `[{key, label, requires, to_status?, extension_id?}]` (`to_status` = trạng thái đích cho các nút đổi trạng thái, lấy từ `quickAction()['to']` / `nextActions()`; `TaskAccess` = `Modules/Assign/Services/Task/TaskAccess.php`), `requires ∈ null|'note'|'reason'|'percent'|'extension'|'panel'`.
  Key cố định: `start` · `resume` · `result` (requires `note`) · `approve_result` · `reject_result` (`reason`) · `approve_start` · `refuse` (`reason`) · `transfer` / `assign` / `reassign` (`panel`) · `progress` (`percent`, chỉ người làm + IN_PROGRESS) · `extend` (`extension`, `canRequestExtension`) · `extension_approve` · `extension_reject` (`reason`) (theo `canDecideExtension`, kèm `extension_id`).
  Nguồn: `quickAction()`, `nextActions()`, `canRequestExtension()`, `canDecideExtension()` — KHÔNG tự suy quyền mới.
- Produces: payload thẻ thêm `status` (số), `actions`, `pending_extension` (`{id, new_due_date, reason}` | null).
- Produces: `GET chat/task-cards/{task}` ⇒ `{card}` (cùng hình dạng) cho người được xem nhiệm vụ (`TaskAccess` sẵn có), 403 nếu không.

- [ ] **Step 1: Test hỏng trước** (`DatabaseTransactions`, mẫu `ChatTaskCardTest`):
  - `test_assignee_sees_start_on_todo` · `test_approver_sees_approve_and_reject_on_review` · `test_creator_sees_extension_decision` · `test_outsider_sees_no_actions` (chỉ được `[]`) · `test_progress_only_in_progress_for_assignee`.
  - `test_card_in_direct_conversation_not_moved`: thẻ trong 1–1 ⇒ `moved=false`, có `code/title`.
  - `test_task_card_endpoint_forbidden_without_access` ⇒ 403.
- [ ] **Step 2:** chạy ⇒ FAIL.
- [ ] **Step 3:** cài `TaskCardActions`; `ChatPresenter` gắn `actions` (nạp sẵn quan hệ để không N+1: `pendingExtension`, workspace); `$inGroup` cho phép hội thoại `direct` (thẻ hợp lệ khi task tồn tại); endpoint mới.
- [ ] **Step 4:** PASS + chạy lại `ChatTaskCardTest.php`, `TaskChatRealtimeTest.php` (đổi ca `test_card_in_direct_conversation_rejected` chỉ nếu hành vi gửi tay đổi — **không đổi**: gửi tay thẻ vào 1–1 vẫn chặn ở `resolveTaskCard`).
- [ ] **Step 5: Commit** `feat(chat): thẻ nhiệm vụ trả nút theo người xem`

### Task 3: Tự gửi thẻ khi nhiệm vụ có người làm mới

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Chat/TaskCardPoster.php`
- Modify: `hrm-api/Modules/Assign/Entities/Task/Task.php` (`booted()` ~168: thêm `created` + nhánh `wasChanged('assignee_id')` trong `updated`)
- Modify: `hrm-api/Modules/Assign/Listeners/Chat/PublishChatActivity.php` (~49) và `hrm-api/Modules/Assign/Jobs/Chat/PushChatMessage.php` (`pushes()` ~140–155)
- Test: `hrm-api/Modules/Assign/Tests/Feature/Workspace/TaskCardAutoPostTest.php` (mới)

**Interfaces:**
- Consumes: `ConversationService::getOrCreateDirect(int $me, int $other)`, `MessageService::touchConversation/dispatch`.
- Produces: `TaskCardPoster::changed(Task $task): void` (gom theo task, chạy `DB::afterCommit` như `TaskChatSync`), người giao = `auth()->id()` (không có ⇒ `created_by`).
  Quy tắc (design §3 + §10.A): bỏ qua khi `assignee_id` rỗng / = người giao / trạng thái Nháp, Chờ phân công, Xong, Huỷ.
  Đích: `workspace_id` có + người làm là thành viên còn hoạt động của hội thoại nhóm ⇒ hội thoại nhóm; ngược lại ⇒ 1–1 người giao ↔ người làm.
  Chống trùng: đích đã có tin thẻ (chưa thu hồi) của task này ⇒ không gửi (thẻ "và n người khác" từ tin vẫn tính cho task đầu).
  Tin tạo: `type=card`, `attachable_type=task`, `sender_id`=người giao, `meta.no_push=true`.
- Produces: tin có `meta.no_push` không đặt job push; `PushChatMessage::pushes()` xét "tin mới nhất" **bỏ qua tin `no_push`** (Review Focus 5).

- [ ] **Step 1: Test hỏng trước:**
  - `test_new_task_in_workspace_posts_card_to_group` · `test_task_without_workspace_posts_card_to_direct` · `test_assignee_outside_group_gets_direct_card` · `test_self_assigned_no_card` · `test_reassign_posts_card_for_new_assignee` · `test_no_duplicate_card_same_conversation` · `test_batch_from_message_each_assignee_has_card` · `test_auto_card_no_push_but_unread` (`Bus::fake`, đếm unread qua `ConversationService::unreadCounts`) · `test_text_before_auto_card_still_pushed`.
- [ ] **Step 2:** chạy ⇒ FAIL.
- [ ] **Step 3:** cài `TaskCardPoster` + móc model event + sửa push.
- [ ] **Step 4:** PASS + chạy lại toàn bộ `Modules/Assign/Tests/Feature/Workspace/` và `Modules/Assign/Tests/Feature/Task/` (đọc dòng tổng kết).
- [ ] **Step 5: Commit** `feat(chat): tự gửi thẻ nhiệm vụ cho người làm`

### Task 4: Realtime thẻ ở cả chat 1–1 + gia hạn

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/Chat/TaskChatSync.php` (`flush()` ~48–65)
- Modify: `hrm-api/Modules/Assign/Services/TaskExtensionService.php` (`request` ~56, `reject` ~105: gọi `TaskChatSync::touch($task)`)
- Test: `hrm-api/Modules/Assign/Tests/Feature/Workspace/TaskChatRealtimeTest.php` (thêm ca)

**Interfaces:**
- Produces: `TaskChatSync::touch(Task $task): void` — phát `task.updated` dù không đổi cột (dùng cho gia hạn).
- `flush()` phát thêm vào mọi hội thoại `direct` có tin thẻ của task (truy vấn `chat_messages` theo `attachable_type=task, attachable_id`), gói `{task_id, card}` **không có `actions`** (FE tự gọi Task 2 endpoint).

- [ ] **Step 1:** ca hỏng: `test_task_update_broadcasts_to_direct_card_conversation` · `test_extension_request_broadcasts` · `test_broadcast_payload_has_no_actions`.
- [ ] **Step 2–4:** FAIL → sửa → PASS + chạy lại `TaskChatRealtimeTest.php`, `ChatRealtimeTest.php`.
- [ ] **Step 5: Commit** `feat(chat): realtime thẻ nhiệm vụ trong chat 1–1`

### Task 5: Web — nút trên thẻ

**Files:**
- Modify: `hrm-client/components/chat/TaskCard.vue` (props `card`; thêm vùng nút + ô nhập gọn)
- Create: `hrm-client/components/chat/TaskCardActionForm.vue` (ô ghi chú KQ / lý do / chọn % / ngày + lý do gia hạn)
- Modify: `hrm-client/components/chat/ChatMessageItem.vue` (~177–181: truyền sự kiện), `hrm-client/components/chat/ChatPane.vue` (`onTaskUpdated` ~1026: gọi `GET chat/task-cards/{id}` có debounce rồi thay `card`)
- Test: `HRM/e2e/tests/assign/chat-task-card-actions.spec.ts` (mới)

**Interfaces:**
- Consumes: `card.actions` (Task 2). Gọi API sẵn có:
  - `start/resume/approve_result/approve_start`: `PUT /api/v1/assign/tasks/{id}` `{status: <đích theo quickAction>, is_import_result: true}`.
  - `result`: `PUT …/tasks/{id}` `{is_import_result:true, status:<REVIEW nếu có người duyệt, không thì DONE — lấy từ action.to_status>, result_text, progress_percent:100}`; lỗi 422 ⇒ hiện lỗi + nút "Mở đầy đủ".
  - `reject_result`: `{status: REJECTED, is_import_result: true, reject_reason}`.
  - `refuse`: `{action:'refuse', status_note}`. `transfer/assign/reassign` ⇒ `$emit('open-task', id)`.
  - `progress`: `POST …/tasks/daily-report/save` `{tasks:[{task_id, progress_logs:[{report_date: hôm nay, progress_pct}]}]}`.
  - `extend`: `POST …/tasks/{id}/extension-requests` `{new_due_date, new_due_time?, reason}`; `extension_approve/reject`: `POST …/extension-requests/{id}/approve|reject` (`reject_reason`).
  - Để BE trả `to_status` trong action (bổ sung ở Task 2 nếu thiếu) — FE không tự map trạng thái.
- [ ] **Step 1:** e2e hỏng trước (tài khoản namdangit + 1 tài khoản không quyền, theo memory "Always test permission cases"): người làm thấy Bắt đầu → bấm → badge "Đang thực hiện"; Báo kết quả có ghi chú → "Chờ duyệt"; Cập nhật % 70 → thanh 70%; Xin gia hạn → người tạo thấy Duyệt gia hạn; người ngoài chỉ thấy "Xem chi tiết"; hai tab cùng bấm ⇒ tab chậm nhận lỗi và tự tải lại nút.
- [ ] **Step 2:** chạy `npx playwright test tests/assign/chat-task-card-actions.spec.ts` ⇒ FAIL.
- [ ] **Step 3:** cài UI theo skill `button-convention` (≤ 3 nút chính + "⋯"), ô nhập `V2Base*`; đo DOM: thẻ không tràn cột hội thoại (ngăn trượt + màn Tin nhắn), nút cách 12px.
- [ ] **Step 4:** PASS + chạy lại TOÀN BỘ `chat-core`, `chat-task-status`, `chat-drawer`, `workspace-tasks`, `task-panel-v2`, `/assign/tasks/daily-report` liên quan (đọc dòng tổng kết, không nhầm "did not run").
- [ ] **Step 5: Commit** `feat(chat-web): nút thao tác trên thẻ nhiệm vụ`

### Task 6: App TPE — nút trên thẻ

**Files:**
- Modify: `TPE_APP/app/lib/ui/chat/model/chat_models.dart` (`ChatCard` ~378–456: parse `status`, `actions`, `pendingExtension`)
- Modify: `TPE_APP/app/lib/ui/chat/widget/task_card.dart` (nút + bottom sheet nhập), `lib/ui/chat/room/bloc/chat_room_bloc.dart` (`_updateCard` ~1704: gọi endpoint Task 2)
- Test: `TPE_APP/app/test/ui/chat/task_card_actions_test.dart` (mới)
- [ ] **Step 1:** widget test hỏng trước: thẻ có `actions` ⇒ hiện đúng nút; không có `actions` (BE cũ) ⇒ chỉ hiện thẻ như hiện tại.
- [ ] **Step 2–3:** cài theo `app-components` / `app-form` (bottom sheet, nút trong tầm ngón cái, Huỷ cuối); gọi đúng API như Task 5 qua `ApiService`.
- [ ] **Step 4:** `fvm flutter analyze` + test PASS; chạy máy ảo flavor `tpeLocal` theo `app-simulator-test` (bấm 2 lần, mất mạng, đổi tab rồi quay lại).
- [ ] **Step 5: Commit** `feat(chat-app): nút thao tác trên thẻ nhiệm vụ`

### Task 7: Rà tổng + bàn giao

- [ ] Chạy lại toàn bộ PHPUnit `Modules/Assign/Tests/Feature/Workspace` + `Task`; e2e chat + task; ghi kết quả.
- [ ] Review toàn nhánh (reviewer mới) — tự kiểm lại mọi kết luận của reviewer trong code.
- [ ] Ghi checkpoint vào plan này + README `agent-chat` §trạng thái; báo user, **không tự merge / deploy**.

---

### Checkpoint — 28/11/2026
Vừa hoàn thành: viết plan GĐ43.
Đang làm dở: —
Bước tiếp theo: user duyệt plan + chọn cách chạy + cho phép "làm" (phạm vi: hrm-api, hrm-client, TPE_APP; không migration).
Blocked: chờ user.

### Checkpoint — 28/11/2026 (GĐ43 CODE XONG)
Vừa hoàn thành: Task 1–7 (SDD, mỗi task review + rà tổng 3 repo + đợt sửa I1–I3, review lại sạch).
Commit (chưa push, chưa merge): hrm-api `gop_db-chat-the-nhiem-vu` 52b14a5f7..7b10c5648 (8 commit) · hrm-client `gop_db-chat-the-nhiem-vu` 8db056ee5..88aa2bc36 (4 commit) · TPE_APP `feature/chat-the-nhiem-vu` 0fecd05..7d46bda (3 commit).
Worktree: websites/wt-the-nhiem-vu/{hrm-api,hrm-client}, websites/wt-tpe-app-the-nhiem-vu. e2e spec (ngoài git): HRM/e2e/tests/assign/chat-task-card-actions.spec.ts (10 passed).
DB local db_gop_6_11: đã chạy migration 2026_11_30_000001_add_body_text_to_chat_messages_table (user cho phép).
Sổ SDD + báo cáo từng task: sdd-ledger/.
Bước tiếp theo: user xem + chốt các câu tồn; merge/deploy khi user báo; sau đó GĐ44.
Blocked: —

### Checkpoint — 28/11/2026 (GĐ43 bổ sung §11 XONG)
Vừa hoàn thành: Gửi/Thu hồi trên thẻ · app hiện thẳng nút · % không thấp hơn lần trước (BE + daily-report + thẻ web/app). Review: merge được, 0 Critical/Important.
Commit (chưa push/merge): hrm-api b6973cb5d · hrm-client a09943f2d · TPE_APP 6330d33. e2e chat-task-card-actions 11 passed; API Task 114 OK, Workspace 7 lỗi nền; app 4 lỗi nền.
Còn hỏi user: (1) app khổ 402 người làm Đang thực hiện 3 hàng nút; (2) mốc chặn % trên thẻ (so % hiện tại) vs BE (so ngày trước); (3) daily-report bấm Lưu khi không việc nào có % vẫn báo thành công (lỗi nhỏ, sửa được ngay).
Bước tiếp theo: user chốt 3 câu ⇒ sửa nếu cần; merge/deploy khi user báo; sau đó GĐ44.

### Checkpoint — 28/11/2026 (GĐ43 đợt c XONG — hàng nút phẳng)
Vừa hoàn thành: hàng nút phẳng trên thẻ (web + app, ≤2 nút + ⋯), mốc % thẻ = ngày trước (previous_progress_pct), Báo cáo ngày không báo thành công khi không lưu gì. Review: merge được, 0 Critical/Important.
Commit (chưa push/merge): hrm-api cd97cc10c · hrm-client 15d18bf01 · TPE_APP e0755d3. e2e 11 passed (spec HRM/e2e ngoài git).
Minor còn: web bỏ nút khi mất quyền chưa xoá previous_progress_pct (ChatPane ~1109); nền hover ô góc đáy có thể thò khỏi bo 8px (TaskCard.vue ~479); previousDayPct kéo cả lịch sử log; menu ⋯ không quay vòng.
Sự cố: agent lỡ chạy bộ phpunit gốc trên db_gop_6_11 (dừng ~385/1158), chưa quét kỹ rác.
Đang: máy ảo + server :8085/:3085 bật cho user xem.

### Checkpoint — 28/11/2026 tối (GĐ43 giao diện CHỐT + commit)
Vừa hoàn thành: thẻ dạng chip (cụm nút liền nhau dạt phải; web hiện thẳng mọi nút vừa chỗ, app ≤2 + ⋯), thẻ rộng hơn (web ≤520, app gần hết màn), màu nhận diện Nhiệm vụ #2563EB / Vấn đề #DC2626 (dùng chung với tab nhóm), nhãn thẻ "Tiến độ" / "Kết quả" (TaskPanel giữ "Báo kết quả").
Commit (chưa push/merge): hrm-api 7daccbb6d · hrm-client 11d74df29 · TPE_APP 06aeca7. e2e spec cập nhật (HRM/e2e ngoài git): lượt 21:14 11 passed.
CHƯA chạy lại (DB db_gop_6_11 bị user xoá nhầm 21:20): PHPUnit Feature/Workspace, e2e chat-task-card-actions đủ lượt (C8/C9), chat-core, chat-task-status, task-panel-v2.
Sau khi user khôi phục DB: chạy lại migration 2026_11_30_000001 nếu thiếu (hỏi trước), rồi chạy các bộ trên.
Nhỏ: ChatMessageItem.vue — comment "Thẻ cuộc gọi…" nằm trên isWideCard thay vì callCard.
Bước tiếp theo: user báo merge/deploy; GĐ44.

### Checkpoint — 28/11/2026 23:30 (GĐ43 KIỂM XONG trên DB prod import)
db_gop_6_11 = bản prod import 28/11 22:57 (hrm_erp_gop.sql.gz, tắt binlog); không thiếu migration.
e2e chat-task-card-actions 11 passed; task-panel-v2 8 passed; chat-core / chat-task-status chỉ đỏ ca Realtime (không socket local, đỏ sẵn).
PHPUnit đỏ do DỮ LIỆU prod (tiền đề fixture), đỏ y hệt trên checkout gop_db gốc: TaskUnitAssignTest 63, WorkspaceOutsideAssigneeTest 5, ChatCallQueryTest 3 (+ 4 ChatCallStart, 1 WorkspaceTaskList như mốc cũ). Không có ca đỏ do GĐ43.
Bước tiếp theo: user báo push/merge/deploy; GĐ44.

### Checkpoint — 28/11/2026 (GĐ43 ĐÃ PUSH + MERGE gop_db)
origin/gop_db: hrm-api 52b14a5f7..7daccbb6d · hrm-client 8db056ee5..11d74df29 (fast-forward). Nhánh riêng đã push. TPE_APP origin/feature/chat-the-nhiem-vu = 06aeca7 (chưa merge develop).
Chưa deploy (không migration). Bước tiếp: deploy TPE khi user báo; app merge develop + build khi user báo; GĐ44.
