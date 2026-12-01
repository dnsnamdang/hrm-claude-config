# GĐ43 bổ sung — 3 chỉnh sửa user chốt 28/11 (design.md §11 binding)

Common rules (dirs, tests, git, project rules) — same as before, file saved at:
/Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/agent-chat/chat/gd43-chat-giao-viec/gd43-the-nhiem-vu/sdd-ledger/ (task reports describe the existing code). Key commands:
- API tests: cd /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-the-nhiem-vu/hrm-api && /opt/homebrew/opt/php@8.1/bin/php -d memory_limit=2G vendor/bin/phpunit <path>. Baseline: Feature/Task all green; Feature/Workspace only 7 known failures (ChatCallQueryTest x2, ChatCallStartTest x4, WorkspaceTaskListTest::test_start_approval_matches_detail_when_assignee_company_inactive).
- App: cd /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-tpe-app-the-nhiem-vu/app && fvm flutter test test/ui/chat ; fvm dart analyze lib/ui/chat test/ui/chat. Baseline: 4 known failures (chat_list_tabs_test 1, workspace_info_test 3). NO make gen/build/simulator; no dart format on existing files; no edits in lib/common_view, custom_view, base, utils.
- E2E: cd /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/e2e && BASE_URL=http://127.0.0.1:3085 API_BASE=http://127.0.0.1:8085 WT_API_DIR=/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-the-nhiem-vu/hrm-api PHP_BIN=/opt/homebrew/opt/php@8.1/bin/php PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH" npx playwright test tests/assign/chat-task-card-actions.spec.ts (servers :8085 API and :3085 client are running; wait for client compile in /private/tmp/claude-501/-Users-dnsnamdang-Documents-DNSMEDIA-websites-ERP-HRM/68ba9967-71ef-4983-8b32-f7829a9ee519/scratchpad/client3085.log).
- Git: commit on existing branches (hrm-api/hrm-client gop_db-chat-the-nhiem-vu, TPE_APP feature/chat-the-nhiem-vu), trailers:
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_014wktSarUsKdF251RxM9zNA
  No push/merge/stash. No migrations/seeders. Do not commit .env.
- FE rules: V2Base*, button-convention (labels/variants/confirm 6c), red text only for validation; app rules: app-ui-convention (§1c, §2), app-components.

## C1. Card shows "Gửi" and "Thu hồi"
- BE `Modules/Assign/Services/Chat/TaskCardActions.php`: stop excluding nextActions `send` and `recall`; emit keys `send` and `recall` with `to_status` from the step, `requires` null, label from Task::ACTION_LABELS. Keep the existing permission source (nextActions()).
- Web TaskCard.vue + app task_card_actions.dart: `send` / `recall` call existing PUT /api/v1/assign/tasks/{id} with body {action:'send'|'recall'} (check TaskUpdateRequest actionRules / TaskService::applyAction for exact body; no status mapping in FE). `recall` asks confirmation first (button-convention / app skill §2: code + title + consequence "trả về Nháp"); style: recall = secondary/warning per skill, send = primary.
- Tests: PHPUnit (ChatTaskCardActionsTest) creator of a draft unit task sees `send`; creator of TODO/AWAITING_ASSIGN sees `recall`; others don't. Web e2e: a case for recall (confirm ⇒ status Nháp). App widget test for both keys.

## C2. App shows buttons inline like web
- Today app shows [Khác | primary] when ≥3 buttons (incl. Xem chi tiết). Make it match web: show up to 3 main buttons inline (web TaskCard.vue logic: primary → secondary → danger order, max 3 + "⋯"/Khác only for the rest; check web for the exact rule and mirror it), e.g. approver sees [Duyệt kết quả | Trả lại] (+ Xem chi tiết reachable). Measure in widget tests at 360 and 402 widths: no overflow, buttons fit (wrap to 2 rows if needed rather than overflow).

## C3. % cannot be lower than the previous report (total progress semantics kept, 0–100)
- BE TaskService::saveDailyReport: reject when today's progress_pct < the latest progress_pct of a PREVIOUS day (report_date < today) with an error in the existing errors array (use the same Vietnamese wording as TaskPanel's check — find it in TaskUpdateRequest::validateProgressLogsOrder ~436 / TaskResultTab.vue ~106/379 and reuse its message). Same-day re-save lower than an earlier same-day value: allowed only if still ≥ previous day's value.
- The I1 auto-upsert to 100 on result is unaffected.
- Web daily-report.vue: add the same check client-side (show under the field, like TaskResultTab), keep 0–100 check. Web card "Cập nhật %" and app percent sheet: show BE error under the field (already handled for success:0) and add the client-side check if the previous % is available on the card (progress_pct) — card shows current total; entering less than card.progress_pct ⇒ error under field.
- Update tests that asserted "can decrease" (DailyReportProgressTest::test_percent_can_decrease ⇒ now rejected; e2e daily-report case that saved 80→50 must change to an increase and add a decrease-rejected assertion).

## Done criteria
API Feature/Task + Feature/Workspace (only the 7 baseline failures), app test/ui/chat (only 4 baseline) + analyze no new issues, e2e chat-task-card-actions all passed (read the summary line). Commit per repo: `feat(chat): thẻ có Gửi/Thu hồi, app hiện thẳng nút, % không thấp hơn lần trước` (adapt per repo).
Report: /private/tmp/claude-501/-Users-dnsnamdang-Documents-DNSMEDIA-websites-ERP-HRM/68ba9967-71ef-4983-8b32-f7829a9ee519/scratchpad/gd43b/report.md (per item: changes, files, tests, commands, summary lines). Reply ≤15 lines: status, commits per repo, test summary, concerns, report path. Never dispatch subagents.
