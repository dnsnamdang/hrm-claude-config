# GĐ44 — Bản tin tiến độ nhóm — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
> ⚠️ CHƯA được phép code. Trước khi chạy phải hỏi user "làm" riêng: repo · nhánh · file · **2 migration** (Task 1) · DB chạy migration.

**Goal:** Mỗi nhóm trao đổi (bật tính năng) nhận bản tin sáng + tổng kết thứ 6 dạng tin hệ thống không push, không chưa đọc; nút "Agent phân tích" mở Agent riêng cho người bấm với ngữ cảnh bản tin.

**Architecture:** Cấu hình nằm ở 3 cột mới của `workspaces`; chống gửi lặp bằng bảng log có khoá duy nhất (mẫu `work_reminder_logs`). `WorkspaceDigestService` dựng số liệu bằng chính phạm vi + luật quá hạn của tab Nhiệm vụ/Vấn đề; command chạy 5 phút/lần đăng tin qua `MessageService::digest()` (không đẩy hội thoại lên đầu). Agent nhận `digest_message_id`, BE tự lấy `meta` làm ngữ cảnh.

**Tech Stack:** Laravel 8 (hrm-api Modules/Assign + Modules/Agent) · Nuxt 2 V2Base (hrm-client) · Flutter (TPE_APP) · PHPUnit · Playwright.

**Spec:** `HRM/.plans/agent-chat/chat/gd43-chat-giao-viec/gd44-ban-tin-nhom/design.md` (§4–§9 bind).

## Global Constraints

- Nhánh: hrm-api + hrm-client `gop_db-chat-ban-tin-nhom` tách từ `origin/gop_db` (đã có GĐ43). TPE_APP tiếp tục trên `feature/chat-the-nhiem-vu` (hoặc nhánh con), merge develop chỉ khi xong toàn đợt GĐ43–46.
- Mặc định **tắt**; chỉ nhóm `status = ACTIVE`, đã bật tab `tasks`. Chỉ Quản lý nhóm bật/sửa (route `wsManagerOpen`).
- Bản tin sáng: giờ mặc định **07:45**, **thứ 2 – thứ 7**, chỉ gửi khi có ≥ 1 dòng. Tổng kết tuần: **thứ 6 17:00**, tắt riêng được. Timezone `Asia/Ho_Chi_Minh`.
- Nhóm số liệu: **Trễ hạn · Đến hạn hôm nay · Chờ duyệt** (+ Vấn đề quá hạn nếu nhóm bật tab `issues`); **tối đa 5 dòng/nhóm**, còn lại "và n việc khác". Việc vừa trễ vừa chờ duyệt chỉ nằm ở Trễ hạn. Luật quá hạn = `TaskDeadline::overdueSql` (nộp trước hạn không tính quá hạn); bỏ hẳn Nháp.
- % đúng hạn tuần = trong việc **có hạn** xong (DONE) trong tuần, tỷ lệ `submitted_at ≤ hạn`.
- Tin bản tin: `type = system`, `meta.kind = 'digest'` (daily) / `'digest_weekly'`, số liệu chụp vào `meta`. Không push (system đã bị loại), **không tính chưa đọc**, **không đổi `last_message_at`**.
- Agent: trả lời riêng người bấm, tính hạn mức người bấm, chỉ tra việc người bấm có quyền xem (công cụ Agent hiện có).
- FE V2Base*; app theo app-ui-convention; không sửa widget dùng chung app.

## Review Focus

1. Command chạy 2 lần cùng phút (cron chồng / 2 máy) ⇒ chỉ 1 tin — test Task 3 (`insertOrIgnore` log trước khi gửi).
2. Nhóm có 600 thành viên ⇒ không phát push, không tăng badge — test Task 3 (unread + PushChatMessage).
3. Nhóm KH/GP (phạm vi khác `workspace_id`) ⇒ số liệu khớp tab — test Task 2 dùng `scopeTasks`.
4. Người ngoài nhóm gọi Agent với `digest_message_id` của nhóm khác ⇒ 403 — test Task 4.
5. Đổi giờ bản tin sang giờ đã qua trong ngày ⇒ không gửi bù cùng ngày nếu đã gửi; nếu chưa gửi thì gửi ở lượt kế — test Task 3.

---

### Task 1: Cấu hình bản tin của nhóm (BE)

**Files:**
- Create: `hrm-api/Modules/Assign/Database/Migrations/2026_11_29_000002_add_digest_settings_to_workspaces_table.php` (`digest_enabled` bool default 0, `digest_time` char(5) default '07:45', `digest_weekly_enabled` bool default 1; guard `hasColumn` như `2026_11_29_000001_add_image_to_workspaces_table.php`)
- Create: `.../2026_11_29_000003_create_workspace_digest_logs_table.php` (`id`, `workspace_id`, `kind` varchar(20), `digest_date` date, `message_id` nullable, timestamps; unique `(workspace_id, kind, digest_date)`)
- Create: `hrm-api/Modules/Assign/Entities/Workspace/WorkspaceDigestLog.php` (extends BaseModel)
- Modify: `Entities/Workspace/Workspace.php` (fillable + casts bool), `Http/Requests/Workspace/UpdateWorkspaceRequest.php` (`digest_enabled` sometimes|boolean, `digest_time` sometimes|date_format:H:i, `digest_weekly_enabled` sometimes|boolean), `Services/Workspace/WorkspaceService.php::update` (~191: nhận 3 key), resource trả nhóm (3 trường), `Listeners/Chat/SyncWorkspaceChat::text` (câu hệ thống cho 3 key)
- Test: `Modules/Assign/Tests/Feature/Workspace/WorkspaceDigestSettingsTest.php`

- [ ] Test hỏng: `test_default_disabled_0745_weekly_on` · `test_manager_updates_digest_settings` · `test_member_cannot_update_403` · `test_closed_workspace_cannot_update` · `test_invalid_time_422` · `test_change_posts_system_message`.
- [ ] Chạy ⇒ FAIL → cài đặt → PASS; chạy lại Feature/Workspace (mốc lỗi sẵn ghi trong ledger).
- [ ] Commit `feat(chat): cấu hình bản tin tiến độ nhóm`.

### Task 2: Dựng số liệu bản tin (BE)

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Workspace/WorkspaceDigestService.php`
- Test: `Modules/Assign/Tests/Feature/Workspace/WorkspaceDigestServiceTest.php` (helper theo `WorkspaceTaskListTest` `makeWorkspace/makeTask`)

**Interfaces:**
- Produces: `WorkspaceDigestService::daily(Workspace $ws, Carbon $now): ?array` — `null` khi không có dòng nào; ngược lại `['date' => 'Y-m-d', 'groups' => [['key' => 'overdue'|'due_today'|'waiting'|'issues_overdue', 'total' => int, 'items' => [['type' => 'task'|'issue', 'id', 'code', 'title', 'assignee_name', 'days_late'?]] (≤ 5)]]]` (nhóm rỗng bị bỏ).
- Produces: `WorkspaceDigestService::weekly(Workspace $ws, Carbon $now): ?array` — `['week_start', 'week_end', 'done' => int, 'on_time_pct' => ?int (null khi không có việc có hạn xong), 'overdue' => int]`; `null` khi cả 3 số = 0.
- Consumes: `WorkspaceTaskListService::scopeTasks` (~318), `TaskDeadline::overdueSql` / `NOT_APPLICABLE`, `WorkspaceIssueListService::scopeIssues` (~193) + luật quá hạn vấn đề (~266), `TaskExtensionRequest::STATUS_PENDING`.
- "Đến hạn hôm nay" = `due_date = today`, status ∉ NOT_APPLICABLE, chưa quá hạn. "Chờ duyệt" = REVIEW + PENDING_APPROVAL + việc có gia hạn PENDING, không trùng việc đã ở Trễ hạn. Thứ tự dòng: trễ nhiều ngày trước / hạn sớm trước.

- [ ] Test hỏng: `test_overdue_matches_workspace_tab` (so với API tab Nhiệm vụ nhóm cùng dữ liệu) · `test_review_submitted_before_due_not_overdue` · `test_overdue_and_review_only_in_overdue` · `test_draft_excluded` · `test_max_five_items_total_kept` · `test_issues_group_only_when_tab_enabled` · `test_kh_project_scope` · `test_empty_returns_null` · `test_weekly_on_time_pct` (3 việc có hạn xong trong tuần, 2 nộp đúng hạn ⇒ 67) · `test_weekly_without_due_tasks_pct_null`.
- [ ] FAIL → cài → PASS; commit `feat(chat): số liệu bản tin tiến độ nhóm`.

### Task 3: Gửi bản tin — command + tin hệ thống không đẩy, không chưa đọc (BE)

**Files:**
- Create: `hrm-api/app/Console/Commands/Assign/SendWorkspaceDigestCommand.php` (`assign:send-workspace-digest {--at=}`, mẫu `SendWorkDigestCommand`)
- Modify: `app/Console/Kernel.php` (everyFiveMinutes, timezone, withoutOverlapping — cạnh `send-work-digest` ~143)
- Modify: `Services/Chat/MessageService.php` — thêm `digest(ChatConversation $c, string $text, array $meta): ChatMessage` (tạo tin system, **không** gọi `touchConversation`, vẫn `dispatch('message.created')`)
- Modify: `Services/Chat/ConversationService.php::unreadCounts` (~477: loại `type='system' AND meta.kind IN ('digest','digest_weekly')`)
- Test: `Modules/Assign/Tests/Feature/Workspace/WorkspaceDigestSendTest.php`

**Interfaces:**
- Consumes: Task 1 (cột + `WorkspaceDigestLog`), Task 2 (`daily/weekly`).
- Logic: lấy nhóm `digest_enabled=1, status ACTIVE, enabled_tabs chứa tasks`; daily khi thứ 2–7 và `now ≥ digest_time` và chưa có log (workspace, 'daily', hôm nay); weekly khi thứ 6, `now ≥ 17:00`, `digest_weekly_enabled`, chưa có log 'weekly'. `insertOrIgnore` log TRƯỚC khi gửi; lỗi ⇒ xoá log để lượt sau thử lại (mẫu `WorkReminderService` ~286–313). Không có dữ liệu ⇒ vẫn ghi log (không thử lại cả ngày) nhưng không đăng tin. Câu `text` = dòng tóm tắt ("Tiến độ nhóm — Thứ 3, 01/12: 3 trễ hạn · 5 đến hạn · 2 chờ duyệt") để bản app cũ hiện được.
- [ ] Test hỏng: `test_sends_daily_once_per_day` (chạy 2 lần) · `test_not_before_digest_time` · `test_sunday_no_daily` · `test_weekly_friday_17` · `test_weekly_disabled` · `test_disabled_or_closed_or_no_tasks_tab_skips` · `test_no_content_no_message` · `test_digest_not_unread_not_bump_last_message_at` · `test_digest_not_pushed` (Bus::fake PushChatMessage) · `test_send_failure_retries_next_run`.
- [ ] FAIL → cài → PASS; chạy lại Feature/Workspace + Feature/Task; commit `feat(chat): gửi bản tin tiến độ nhóm theo lịch`.

### Task 4: Agent phân tích bản tin (BE)

**Files:**
- Modify: `hrm-api/Modules/Agent/Http/Requests/AskRequest.php` (+ `digest_message_id` nullable|integer)
- Modify: `Modules/Agent/Http/Controllers/AgentController.php::ask` (~80) — có `digest_message_id` ⇒ tin phải là `system` + `meta.kind ∈ {digest, digest_weekly}` và người hỏi là thành viên còn hoạt động của hội thoại (ConversationAccess) — sai ⇒ 403; ghép `meta` (đã chụp) vào ngữ cảnh câu hỏi (khối "Số liệu bản tin …"), câu hỏi gốc giữ ≤ 1000 ký tự. Hạn mức qua `AgentQuotaService::reserveTurn` như cũ.
- Test: `Modules/Agent/Tests/Feature/AgentDigestAskTest.php` (giả lập LLM theo cách các test Agent hiện có làm)

- [ ] Test hỏng: `test_member_ask_with_digest_includes_context` · `test_non_member_403` · `test_non_digest_message_403` · `test_quota_exhausted_same_as_normal`.
- [ ] FAIL → cài → PASS; chạy `Modules/Agent/Tests`; commit `feat(agent): phân tích bản tin tiến độ nhóm`.

### Task 5: Web — cấu hình, hiển thị bản tin, nút Agent

**Files:**
- Modify: `hrm-client/components/chat/workspace/SettingsPanel.vue` (công tắc "Bản tin tiến độ" + giờ gửi + công tắc "Tổng kết tuần"; lưu ngay từng trường như `saveTab` ~561; chỉ `editable`)
- Create: `hrm-client/components/chat/DigestMessage.vue` (khối bản tin theo mockup design §5: tiêu đề + 3–4 nhóm, mỗi dòng bấm ⇒ emit `open-task`/`open-issue`; nút "Xem tab Nhiệm vụ" + "Agent phân tích")
- Modify: `components/chat/ChatMessageItem.vue` (~12: `meta.kind` digest ⇒ `DigestMessage` trước các nhánh system khác)
- Modify: `components/agent/AgentWorkspace.vue` (~196: prop/query `digest` ⇒ mounted gọi `ask('Phân tích bản tin tiến độ nhóm', { digest_message_id })`), mở qua `?agent=1&digest=<msgId>` như `ChatShell.vue:49`
- Test: `HRM/e2e/tests/assign/chat-ban-tin-nhom.spec.ts` (tạo dữ liệu + chạy command `--at` qua PHP_BIN như các spec chat)

- [ ] e2e hỏng trước: quản lý bật được, thành viên không thấy công tắc; bản tin hiện đúng 3 nhóm, ≤ 5 dòng + "và n việc khác"; bấm dòng mở TaskPanel; badge chưa đọc không tăng; Agent phân tích mở khung Agent với câu hỏi + ngữ cảnh (chặn API LLM trả câu giả nếu cần).
- [ ] Cài theo skill button-convention / modal-popup; đo DOM khối bản tin trong màn Tin nhắn + ngăn trượt (không tràn, 1280/1440).
- [ ] PASS + chạy lại chat-core, chat-task-card-actions; commit `feat(chat-web): bản tin tiến độ nhóm`.

### Task 6: App — hiển thị bản tin, nút Agent, cấu hình nhóm

**Files:**
- Modify: `TPE_APP/app/lib/ui/chat/model/chat_models.dart` (đọc `meta.kind`), `lib/ui/chat/widget/system_pill.dart` hoặc Create `lib/ui/chat/widget/digest_card.dart` (khối bản tin), `lib/ui/chat/room/chat_room_page.dart` (~2929: digest ⇒ `DigestCard`), `lib/ui/agent/agent_page.dart` (~35: tham số `initialQuestion` + `digestMessageId`, gửi ngay khi mở), màn cấu hình nhóm của app (tìm màn đang sửa `enabled_tabs`; thêm 3 trường)
- Test: `app/test/ui/chat/digest_card_test.dart`, cập nhật test cấu hình nhóm

- [ ] Widget test hỏng trước: digest hiện 3 nhóm + "và n việc khác"; bấm dòng gọi mở chi tiết; nút Agent gọi route với `digestMessageId`; bản tin không làm tăng mốc chưa đọc (bloc).
- [ ] Cài; `fvm flutter test test/ui/chat` + `fvm dart analyze` (không thêm lỗi so mốc); KHÔNG make gen/build/simulator (controller chạy máy ảo).
- [ ] Commit `feat(chat-app): bản tin tiến độ nhóm`.

### Task 7: Rà tổng + máy ảo

- [ ] Review toàn nhánh (3 repo) — tự kiểm lại kết luận reviewer.
- [ ] Controller chạy máy ảo: bật bản tin cho 1 nhóm, `--at` giả lập 07:45 ⇒ tin hiện, không badge, Agent phân tích.
- [ ] Checkpoint plan + README agent-chat; báo user, không tự merge/deploy.

---

### Checkpoint — 28/11/2026
Vừa hoàn thành: viết plan GĐ44.
Bước tiếp theo: user duyệt plan + cho phép "làm" (gồm 2 migration Task 1 chạy vào DB local db_gop_6_11 = bản prod import 28/11).
Blocked: chờ user.

### Checkpoint — 29/11/2026
Vừa hoàn thành: GĐ44 code xong Task 1–7 theo SDD (review từng task + rà tổng ĐẠT). Nhánh `gop_db-chat-ban-tin-nhom`: hrm-api `5ca8c16a4`, hrm-client `ad73d94f2`; TPE_APP `feature/chat-the-nhiem-vu` `60c77d1`. Chưa push, chưa merge, chưa deploy.
User chốt trong lúc làm: A=1 (hạn hôm nay + chờ duyệt chỉ ở Chờ duyệt) · B=2 (bị từ chối sau lần nộp ⇒ mốc nộp = ngày hoàn thành) · cho thêm migration Agent `2026_11_29_000001_add_context_to_agent_turns_table` (cột agent_turns.context) · app bỏ mã việc trên dòng bản tin.
Migration (đã chạy local db_gop_6_11): Assign `2026_11_29_000002_add_digest_settings_to_workspaces_table`, `2026_11_29_000003_create_workspace_digest_logs_table`; Agent `2026_11_29_000001_add_context_to_agent_turns_table`.
⚠️ Deploy: chạy 3 migration TRƯỚC khi code lên (AgentRunner đọc cột context ở MỌI câu hỏi Agent; command chạy 5 phút/lần cần bảng log). App 2.4.0 đang chạy prod nhận bản tin qua socket sẽ tạm +1 chưa đọc tới lần nạp lại (ghi chú phát hành).
Kiểm: PHPUnit các bộ bản tin xanh (Workspace/Task/Agent chỉ còn đỏ sẵn có do dữ liệu prod); e2e web chat-ban-tin-nhom 8/8, chat-task-card-actions 11/11; app widget test xanh (4 đỏ sẵn GĐ43); máy ảo iPhone 18 Pro đã thử cấu hình, bản tin, bấm dòng, Agent (LLM local không có key).
Ledger: wt-ban-tin-nhom/hrm-api/.superpowers/sdd/plan-gd44-ban-tin-nhom/ (progress.md, task-N-*, final-review.md).
Bước tiếp theo: user quyết push/merge gop_db + deploy; sau đó GĐ45 (cần viết plan).
