# Task 3 report — tự gửi thẻ khi nhiệm vụ có người làm mới

Status: DONE_WITH_CONCERNS (concerns are small judgement calls, listed at the end)
Commit (hrm-api, gop_db-chat-the-nhiem-vu): `713c28d2a feat(chat): tự gửi thẻ nhiệm vụ cho người làm`

## Implemented
- `Modules/Assign/Services/Chat/TaskCardPoster.php` (new)
  - `changed(Task $task): void`: called from the model events. Returns early when the task has no `assignee_id`.
    It fires only for a "new assignee": the task was just created (`wasRecentlyCreated && !wasChanged()`, which is
    only true inside the `created` event), OR `wasChanged('assignee_id')`, OR the status left Nháp / Chờ phân công
    (`wasChanged('status')` with original in `UNSENT_STATUSES`).
    Stores the actor `self::$pending[task_id] = auth()->id() ?: null` and registers `DB::afterCommit(flush)` on every
    change. `flush` is idempotent (it returns when the task is no longer pending), so several saves in one transaction
    give 1 card. Unlike TaskChatSync, there is no "already scheduled" flag: a rolled-back transaction drops its
    callbacks, and the flag would otherwise stay set in a long-running worker.
  - `flush(int $taskId)`: re-reads the task after commit. The actor falls back to `created_by`. Skips when there is
    no assignee, assignee = actor, or status is in `SKIP_STATUSES` (DRAFT, AWAITING_ASSIGN, DONE, CANCELLED).
    Inside its own `DB::transaction`:
    - Finds the target conversation.
    - Dedupe: the target already has a non-recalled `card` message with `attachable_type=task` and this task id ⇒ skip.
    - Creates `ChatMessage{type=card, sender_id=actor, body=null, attachable_type=task, attachable_id, meta.no_push=true}`
      with no reply_to.
    - Calls `MessageService::touchConversation` (sender marked read, conversation moves to top).
    - Calls `MessageService::dispatch('message.created')`.
    Errors are only logged as `Log::warning`, so a failed card never breaks the task operation.
  - Target: the task has `workspace_id` and that workspace's space conversation has BOTH actor and assignee as active
    members (`left_at` null) ⇒ group. Otherwise ⇒ `ConversationService::getOrCreateDirect(actor, assignee)`.
- `Task::booted()`: `updated` now calls `TaskCardPoster::changed` after TaskChatSync. A new `created` hook calls
  `TaskCardPoster::changed`.
- `ChatMessage`: adds `META_NO_PUSH = 'no_push'` and `isNoPush()`.
- `PublishChatActivity`: does not schedule `PushChatMessage` when the message has `meta.no_push` (it reads `meta` of
  the message; the presenter does not expose meta for cards).
- `PushChatMessage::pushes()`:
  - A `no_push` message itself ⇒ `[]`.
  - The "latest message" check now loads the newer non-system messages (`id, meta`) and suppresses the push only if
    one of them is NOT `no_push`. A text followed by an auto card is therefore still pushed.
  - The unread count in the push text is unchanged (it only counts ids ≤ the pushed message).
- Unread: `ConversationService::unreadCounts` is untouched, so auto cards are counted.

## Tests
New file `Modules/Assign/Tests/Feature/Workspace/TaskCardAutoPostTest.php` (9 tests, 62 assertions). It uses
`Bus::fake([SendNotification, PushChatMessage])` and `Redis::shouldReceive('publish')`, and runs afterCommit
callbacks by hand via `app('db.transactions')->commit(...)` (same pattern as TaskChatRealtimeTest):
- `test_new_task_in_workspace_posts_card_to_group`: no card before commit; after commit 1 card. Checks sender ME,
  no reply_to, `meta.no_push`, it is the conversation's last message, and no card in 1–1.
- `test_task_without_workspace_posts_card_to_direct`: card in the 1–1 ME↔MEMBER, and the assignee sees it with
  `moved:false` (T2 path).
- `test_assignee_outside_group_gets_direct_card`
- `test_self_assigned_no_card`: also covers DRAFT, DONE and CANCELLED; then DRAFT→TODO ⇒ card.
- `test_reassign_posts_card_for_new_assignee`: also checks that changing the title posts nothing more.
- `test_no_duplicate_card_same_conversation`: 2 saves ⇒ 1 card; reassign within the same group ⇒ no new card;
  after the old card is recalled ⇒ a new card.
- `test_batch_from_message_each_assignee_has_card`: batch [MEMBER, other, ME] from a message:
  - first task: only the reply card "và 2 người khác";
  - second task: its own group card (no reply_to);
  - self-assigned task: no card.
- `test_auto_card_no_push_but_unread`: chat_push on ⇒ `PushChatMessage` not dispatched, and `pushes()` of the card
  is `[]`. Unread via `unreadCounts` (reflection): assignee ≥1, sender 0.
- `test_text_before_auto_card_still_pushed`

### TDD evidence
- RED: `php -d memory_limit=2G vendor/bin/phpunit Modules/Assign/Tests/Feature/Workspace/TaskCardAutoPostTest.php`
  ⇒ `Tests: 9, Assertions: 36, Failures: 9.` (no cards created, text push suppressed).
- GREEN: same command ⇒ `OK (9 tests, 62 assertions)`.

### Broader suites (summary lines read)
- `Modules/Assign/Tests/Feature/Workspace/` ⇒ `Tests: 503, Assertions: 4685, Failures: 7.`
  These are exactly the 7 baseline failures: ChatCallQueryTest ×2, ChatCallStartTest ×4,
  WorkspaceTaskListTest::test_start_approval_matches_detail_when_assignee_company_inactive.
  The suite now includes ChatTaskCardTest, ChatTaskCardActionsTest, TaskChatRealtimeTest and
  TaskStatusWorkspaceMessageTest, all passing.
- `Modules/Assign/Tests/Feature/Task/` ⇒ `OK (107 tests, 967 assertions)`.
- No existing test needed changes. Most tests never run afterCommit callbacks; those that do (e.g.
  TaskChatRealtimeTest) build tasks with `DB::table()->insert`, so no `created` event fires.

## Files changed
- Modules/Assign/Services/Chat/TaskCardPoster.php (new)
- Modules/Assign/Entities/Task/Task.php
- Modules/Assign/Entities/Chat/ChatMessage.php
- Modules/Assign/Listeners/Chat/PublishChatActivity.php
- Modules/Assign/Jobs/Chat/PushChatMessage.php
- Modules/Assign/Tests/Feature/Workspace/TaskCardAutoPostTest.php (new)

## Self-review / concerns
1. **Group target also requires the ACTOR to be an active member.** The brief only states the assignee condition.
   I added the actor because design §3.6 says a giver outside the group must not post into it without loosening the
   group's send rights. In that case the card goes to the 1–1 instead. Easy to drop if not wanted.
2. **Extra trigger: status leaving Nháp / Chờ phân công while an assignee is already set** (e.g. a draft that is sent,
   or a recalled task re-sent). §3.5 treats this as the moment the task really gets assigned. Dedupe prevents repeats.
3. **Task created with status Chờ phê duyệt triển khai (PENDING_APPROVAL)** is not in the skip list, so it gets a
   card. This follows the brief verbatim.
4. **`PushChatMessage::pushes()` now loads all newer non-system messages (`id, meta`)** instead of one `max(id)`. The
   job runs immediately (or after 5s for web-online users), so the set is tiny in practice. A pure-SQL JSON filter
   was avoided for portability.
5. **Realtime for the new card is the normal `message.created`.** Updating cards in direct conversations when the
   task later changes is left for Task 4.
6. **No new notifications were added.**
