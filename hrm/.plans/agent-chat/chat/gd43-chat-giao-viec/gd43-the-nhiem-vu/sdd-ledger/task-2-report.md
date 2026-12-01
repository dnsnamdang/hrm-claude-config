# Task 2 report — thẻ nhiệm vụ trả nút theo người xem

## Implemented
- `Modules/Assign/Services/Chat/TaskCardActions.php` (new)
  - `for(Task $task): array` — viewer = `auth()->id()`. Translates existing helpers only:
    - `quickAction()`: `approve` ⇒ `approve_result` (to DONE, requires null) + `reject_result` (to REJECTED=7, requires `reason`);
      `result` ⇒ `result` requires `note`, to_status = quickAction()['to'] (REVIEW when approver, else DONE);
      `start` / `resume` / `approve_start` keep key, requires null, to_status from quickAction.
    - `progress` (label "Cập nhật %", requires `percent`) only when status IN_PROGRESS and viewer = assignee.
    - `nextActions()`: `refuse` ⇒ requires `reason`; `transfer` / `assign` / `reassign` ⇒ requires `panel`; all with to_status.
      `send` / `recall` skipped (TaskPanel only).
    - `canRequestExtension()` ⇒ `extend` (requires `extension`); `canDecideExtension()` ⇒ `extension_approve` (null) +
      `extension_reject` (`reason`), both with `extension_id`.
    - Closed non-KH workspace ⇒ `[]` (same rule as `TaskAccess::assertWritable`, whose APIs would answer 423).
  - `pendingExtension(Task)`: `{id, new_due_date, reason}` only for decider (canDecideExtension) or assignee; else null.
  - Labels: Bắt đầu / Làm tiếp / Báo kết quả / Duyệt triển khai (from quickAction), Duyệt kết quả, Trả lại, Cập nhật %,
    Xin gia hạn, Duyệt gia hạn, Từ chối gia hạn; nextActions labels from `Task::ACTION_LABELS`.
- `ChatPresenter`
  - Card payload adds `status` (int; null for deleted/moved), `actions`, `pending_extension`.
  - `actions`/`pending_extension` are computed only when `$viewerId > 0 && $viewerId === auth()->id()` ("forViewer").
    Neutral packages (socket viewer 0 in `PublishChatActivity`, realtime `taskCardFor` in `TaskChatSync`) get
    `actions: null` and `pending_extension: null` — so the sender's/actor's buttons never leak into broadcasts.
    `[]` means "viewer has no step" (FE shows only Xem chi tiết); `null` means "not computed — re-fetch via endpoint".
  - Eager loading for a page of cards (`loadForActions`): `pendingExtension`, `workspace:id,status,source_type,source_id`,
    `loadCount(progressLogs, resultAttachments)` (hasAnyResult for refuse), and `assignee.info` only for PENDING_APPROVAL
    tasks (assigneeDepartmentId for approve_start). Card task query now selects `CARD_TASK_COLUMNS` (adds approver_id,
    handling_department_id, handling_part_id, result_text, actual_hours).
  - Direct (1–1) conversations: card is valid when the task exists (`moved:false`), via a separate `$cardVisible`
    closure. `created_tasks` filter still uses the old `$inGroup` (unchanged behaviour for labels).
  - `cardCodes`: direct conversation ⇒ code shown when task exists; groups unchanged.
  - New `taskCardForViewer(int $taskId)` for the endpoint.
- Route `GET v1/assign/chat/task-cards/{task}` (auth:api) → `ChatController::taskCard`: `TaskAccess::assertView`
  (404 no task, 403 cannot view) then `{code, message, data: {card}}`.
- `MessageService::resolveTaskCard` NOT changed — manual card send into 1–1 still 422.

## Tests
New `Modules/Assign/Tests/Feature/Workspace/ChatTaskCardActionsTest.php` (10 tests):
test_assignee_sees_start_on_todo · test_assignee_result_requires_note_and_goes_to_review_when_approver ·
test_approver_sees_approve_and_reject_on_review · test_creator_sees_extension_decision · test_outsider_sees_no_actions ·
test_progress_only_in_progress_for_assignee · test_actions_do_not_add_queries_per_card ·
test_card_in_direct_conversation_not_moved (also cardCodes) · test_task_card_endpoint_returns_card_for_viewer ·
test_task_card_endpoint_forbidden_without_access (403 Draft of other person, 404 missing).

### TDD evidence
- RED: `phpunit Modules/Assign/Tests/Feature/Workspace/ChatTaskCardActionsTest.php` ⇒ `Tests: 9, Assertions: 33, Errors: 6,
  Failures: 3` (Undefined array key "actions"; direct card moved=true; endpoint 404).
- GREEN: same ⇒ `OK (10 tests, 118 assertions)`.
- N+1 test verified to bite: with `loadForActions` disabled ⇒ `Failed asserting that 37 is identical to 24`.
- ChatTaskCardTest: OK (16 tests, 288 assertions). TaskChatRealtimeTest: OK (4 tests, 20 assertions).
- Feature/Workspace whole suite: `Tests: 490, Assertions: 4583, Failures: 7` — exactly the 7 baseline failures (ChatCallQueryTest x2, ChatCallStartTest x4, WorkspaceTaskListTest::test_start_approval_matches_detail_when_assignee_company_inactive); 490 = 480 + 10 new.

## Files changed
- Modules/Assign/Services/Chat/TaskCardActions.php (new)
- Modules/Assign/Services/Chat/ChatPresenter.php
- Modules/Assign/Http/Controllers/Api/V1/Chat/ChatController.php
- Modules/Assign/Routes/Chat/api.php
- Modules/Assign/Tests/Feature/Workspace/ChatTaskCardActionsTest.php (new)

## Self-review / concerns
1. `actions: null` for neutral packages (viewer 0 socket new-message and `task.updated`) — Task 4/5/6 FE must treat
   null as "re-fetch `GET chat/task-cards/{id}`" (or render no buttons). Brief only spoke of `[]`; null was chosen so the
   message-sender's buttons are never broadcast to other members.
2. Design §4 mentions a `style` field on actions; brief interface does not ⇒ not added. FE decides style by key.
3. Direct-conversation cards show task data to both parties whenever the task exists (no per-viewer TaskAccess check
   on the message list). OK for Task 3 (creator ↔ assignee), but after reassignment the old assignee still sees live
   title/status on the old 1–1 card. Endpoint is protected by TaskAccess.
4. Endpoint card does not apply `moved` (no conversation context) — by design.
5. `taskCardFor` (realtime) payload now also carries `status`, `actions: null`, `pending_extension: null`.

---

## Fix round 1 — thẻ 1–1 chỉ hiện cho người còn vai trên nhiệm vụ

### Finding addressed
In a direct conversation, the card showed live task data whenever the task existed, without checking that the viewer still had a role on it.

### What changed
- `ChatPresenter::directCardVisible(?Task, ChatConversation, int $viewerId)` (new, private):
  - roles = {created_by, assignee_id, approver_id}.
  - Viewer present ($viewerId > 0): visible only if the viewer has one of those roles.
  - Neutral ($viewerId ≤ 0, e.g. the PublishChatActivity socket with viewer 0): visible only if BOTH members, read from `direct_key`, have a role. No extra query: `direct_key` is now selected in the existing conversations query.
  - Otherwise the existing `moved: true` stub is returned (no data; actions `[]` for a viewer, null when neutral).
- `messages()`: the direct-conversation closure now uses `directCardVisible`. Space conversations are unchanged (`$inGroup`).
- `cardCodes(Collection $messages, int $viewerId = 0)`: direct conversations follow the same rule. Its tasks query now also selects created_by, assignee_id and approver_id, and its conversations query selects direct_key. `ConversationService::listMine` passes `$me`. `PushChatMessage` stays neutral (default 0 ⇒ both members must have a role).
- Files: Modules/Assign/Services/Chat/ChatPresenter.php, Modules/Assign/Services/Chat/ConversationService.php, Modules/Assign/Tests/Feature/Workspace/ChatTaskCardActionsTest.php.

### Tests added (ChatTaskCardActionsTest)
- `test_direct_card_hidden_from_former_assignee_after_reassign`: after reassigning to VIEWER, the former assignee gets the moved stub (code/title/status null, actions [], pending_extension null) and cardCodes returns null for them. The creator still sees the full card and code. An approver-only role (MEMBER as approver_id) sees the card.
- `test_direct_card_current_assignee_and_creator_see_card`.
- `test_direct_card_neutral_payload_requires_both_members_hold_a_role`: `ChatPresenter::messages($msgs, 0, false)` gives a card with actions null and pending_extension null, and the neutral cardCodes include the code. After MEMBER loses their role: moved stub, actions null, neutral cardCodes null.
- `test_task_card_for_realtime_is_neutral`: `taskCardFor` gives actions null and pending_extension null.

### Commands / output
- RED (new tests against the HEAD ChatPresenter): `Tests: 14, Assertions: 143, Failures: 2` — former_assignee and neutral_payload failed (`Failed asserting that false is true`, i.e. moved was false).
- GREEN `phpunit .../ChatTaskCardActionsTest.php`: `OK (14 tests, 158 assertions)`.
- `ChatTaskCardTest.php`: `OK (16 tests, 288 assertions)`. `TaskChatRealtimeTest.php`: `OK (4 tests, 20 assertions)`.
- `phpunit Modules/Assign/Tests/Feature/Workspace`: `Tests: 494, Assertions: 4623, Failures: 7`. These are exactly the 7 baseline failures (ChatCallQueryTest x2, ChatCallStartTest x4, WorkspaceTaskListTest::test_start_approval_matches_detail_when_assignee_company_inactive).
