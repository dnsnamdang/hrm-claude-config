# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/hrm-claude-config/hrm/.plans/gop-db/phan-he-cong-viec/giao-nhiem-vu-theo-don-vi/plan.md

Spec: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/docs/superpowers/specs/gop-db/2026-11-22-giao-nhiem-vu-theo-don-vi-design.md
Worktrees: api /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-giao-nhiem-vu-don-vi/hrm-api · client .../wt-giao-nhiem-vu-don-vi/hrm-client (branch gop_db-giao-nhiem-vu-theo-don-vi from c89002ba6 / 91c9a8a7c) · app /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-tpe-app-giao-nhiem-vu-don-vi (feature/task-giao-viec-don-vi from 05130bc)
User permission (22/11 "Làm 1"): subagent-driven; 3 worktrees; 2 migrations 2026_11_28_000001/000002 into db_gop_6_11 run singly --path; local commits only, no push; reuse :8075/:3075 switched to new worktree; app simulator by main session.
.env api: QUEUE_CONNECTION=database (copied; avoids real push).

## Pre-flight scan
| Rows | Produces → consumes | Finding |
|---|---|---|
| T1→T2,T3,T7 | Task::AWAITING_ASSIGN, isUnitTask, Workspace::allowsOutsideAssignee | consistent |
| T2↔T7 | T2 owns "unit target in group needs toggle" for TASK; T7 owns same for ISSUE + member checks | consistent (split by entity) |
| T3→T5 | T5 adds notifications at T3 transition points | consistent; T3 must not send new notifications itself |
| T3→T9,T12,T13 | next_actions shape {action,to_status,requires,label}; GET assignable-employees?action= | consistent |
| T3↔T6 | status 11 consumers | consistent |
| T7 ↔ T2 | both touch TaskService (store vs checkWorkspaceOnUpdate) | sequential, ok |
| T8–T11 | need :3075/:8075 on new worktree | controller switches servers before T8 |
| T12–T14 | app: subagent no make gen/build/simulator | constraint copied into briefs |
| T1 self | step 2 says "Hỏi user" | Ruling: user already permitted exactly these 2 files on db_gop_6_11 (22/11) — run singly with --path after --pretend — cost if wrong: none (scope matches) |
| T15 self | needs DB chosen by user | Ruling: done at end as a question to user, not blocking |

## Tasks
Task 1: dispatched (BASE c89002ba6, implementer a37e7de358804fb33, sonnet)
Task 1: implementer DONE_WITH_CONCERNS 6943ce4e2. Migrations ran (batch 525/526, db_gop_6_11 local 127.0.0.1) with --force (APP_ENV=production in worktree .env).
Ruling: migration file name is 2026_11_28_000001_add_unit_assign_columns_to_tasks_table (plan said add_unit_assign_to_tasks_table) — same content/date, accept — cost if wrong: none; tell user the exact name.
Ruling: --force accepted — DB_HOST=127.0.0.1 verified by controller — cost if wrong: none.
Task 1 review: spec ✅ quality Approved (2 Minor: status consumers → T6; isUnitTask !== null fine). ⚠️ migrations-ran verified by controller via migrate:status (Yes, batch 525/526).
Task 1: complete (commits c89002b..6943ce4, review clean)
Task 2: dispatched (BASE 6943ce4e2, implementer ae70179904a003f0a, opus). Rulings in dispatch: Gửi=status 11; unit mode only DRAFT/11; approver_id kept; unit change only DRAFT/11; group toggle off ⇒ 422 workspace_id; org unit row employee_id NULL.
Task 2: implementer DONE a12534795. Pre-existing red: WorkspaceTaskListTest::test_start_approval_matches_detail_when_assignee_company_inactive (red at 6943ce4 too — recall step 18/11 not in test). Leftovers for T3: PATCH/PUT assignee_id on unit task; history row for unit change.
Task 2 review: spec ✅; quality Changes requested — 1 Important (I1: updateField handling_unit clears assignee regardless of status, TaskService.php:997-1007).
Task 2: minor (deferred): M2 is_import_result=true skips handling_* validation but unitAfterSave still reads request handling_* (TaskUpdateRequest.php:93,172-176)
Task 2: minor (deferred): M3 required message concatenates raw key handling_department_id (ValidatesTaskHandlingUnit.php:204)
Task 2: minor (deferred): M4 PATCH handling_unit has no history row (snapshot lacks Đối tượng xử lý) — consider in T3
Task 2: fix round 1/5 (1 addressed, 0 open — I1 handling_unit clears assignee only in DRAFT/11; commits a125347..0ea382b)
Task 2: complete (commits 6943ce4..0ea382b, review clean after fix)
Task 3: dispatched (BASE 0ea382b84, implementer af724aa4d011c741e, opus). Rulings: next_actions new field, allowed_next_statuses old shape; direct assignee PATCH/PUT on unit task ⇒ 422; refuse from 3/4/5 w/o result ⇒ 11 assignee NULL; recall clears assignee on unit tasks; transfer only TODO, all tasks; no notifications in T3.
Task 3: implementer DONE 46e33272d (34 tests). Concerns: C1 legacy PUT status 11 + is_import_result skips receivers check; C2 next_actions extra queries per row in MyJob/Solution resources; C3 reassign doesn't cancel pending extension; C4 children spawned on send inherit status 11.
Task 3 review: spec ✅ mostly; Changes requested — I1 is_import_result path skips validateUnitAssigneeUnchanged (direct assignee change on unit task → 200); I2 children spawned with parent status 11 get stuck. Gap: B4 refuse offered to Giao+assignee.
Ruling: B4 — remove `refuse` when caller is Giao (spec B4 "chỉ Đổi người"; Giao can reassign instead) — cost if wrong: one extra click for a lead who wants to bounce back to pool.
Ruling: I2 in this round — children of a unit parent sent to 11 spawn as TODO(3) (spec §5.4 "việc con sinh như cũ", children are đích danh) — cost if wrong: small.
Ruling: ⚠️ action=send must also run group-switch check (validateWorkspaceAllowsUnit) + receivers check — include in round 1 (fail-closed T5/T6).
Ruling: assignable-employees returns {id,name} like Issue — accept; T9/T12 consume {id,name}.
Ruling (for T9/T13): FE/app use next_actions ONLY for send/assign/reassign/transfer/recall/refuse on unit tasks + transfer on đích danh; everything else keeps allowed_next_statuses (M2).
Task 3: minor (deferred): M1 reassign/transfer don't cancel old assignee's pending extension request (Issue uses cancelPending)
Task 3: minor (deferred): M3 extra queries per row in MyJob/Solution for unit rows (same cost class as getAllowedNextStatuses)
Task 3: minor (deferred): M4 refuse from 4/5 doesn't reset start timestamps / progress_percent
Task 3: fix round 1 implementer 91a9ce63b; controller ran Workspace suite 322/1 fail (pre-existing only).
Task 3: fix round 1/5 (4 addressed, 0 open — I1 is_import_result gate, I2 children TODO, G1 B4 no refuse, G2 send checks group switch; commits 46e3327..91a9ce6)
Task 3: minor (deferred): M5 validateSendUnit on is_import_result path reads due_date/estimated_hours from DB not payload
Task 3: minor (deferred): M6 check nothing re-syncs child status from parent (could pull child back to 11)
Task 3: complete (commits 0ea382b..91a9ce6, review clean after fix)
Task 4: dispatched (BASE 91a9ce63b, implementer a8514475c37377e19, sonnet)
Task 4: implementer DONE ffaeb5498 (Task 76/76, TaskAccessTest 8/8). NOTE: implementer used git stash briefly (popped) — forbid stash in all later briefs (shared stash across worktrees).
Task 4 review: spec ✅ quality Approved. ⚠️ write paths without watcher not tested — Ruling: Task 5 tests use receivers WITHOUT watcher workaround for the actions they trigger (covers PUT path).
Task 4: complete (commits 91a9ce6..ffaeb54, review clean)
Task 5: dispatched (BASE ffaeb5498)
Task 5: implementer DONE e7ffd2d27 (Task dir 83/83). Concerns: legacy PUT recall on unit task clears assignee before notify; PUT form assignee change now notifies new assignee (new behavior).
Task 5 review: Changes requested — I1 duplicate notifications (reassign/transfer new assignee also in second group; assign when new==creator); G1 legacy PUT recall of unit task (status→DRAFT, old app 113 can send it) notifies nobody correctly.
Ruling: G1 in loop — app store 113 offers DRAFT via allowed_next_statuses to creator, so the PUT path is live — capture old assignee before clearing and notify per §5.9.
Task 5: minor (deferred): M1 notifyAssigneeChanged on PUT Nháp→Todo + assignee change notifies the never-notified draft assignee (gate on oldStatus Nháp)
Task 5: minor (deferred): M2 notifyUnitSend names created_by as "Người giao" even if sender differs
Task 5: fix round 1/5 (2 addressed, 0 open — I1 dedupe, G1 legacy PUT recall notify; commits e7ffd2d..0d7cf6a)
Task 5: minor (deferred): M3 notifyReassigned no array_unique (old == giver in transfer); legacy DRAFT handleStatusNotification may double-send with new recall block — final review check
Task 5: complete (commits ffaeb54..0d7cf6a, review clean after fix)
Task 6: dispatched (BASE 0d7cf6a4e)
Task 6: implementer DONE df9a047a1. Pre-existing reds: 4 UuTien1ToolsTest, WorkItemPeriodTest::test_meeting_va_personal, 16 tests/Feature/EmployeeWorkPerformance (roles FK fixture), WorkspaceTaskListTest start_approval (recall step).
Out-of-band bug (note for user, not fixed): getTaskUpcomingSchedule compares due_date (date) with now() (datetime) ⇒ empty when task_due_days=0.
Open notes: role label "Được giao" for 11 rows; only overdue reminder covers 11 (not upcoming / morning digest); listInProgress now includes 11.
Task 6 review: spec ✅; 2 Important for user-decision: (1) Task::listInProgress() changed although user decided 15/09/2026 NOT to change this shared constant (SolutionMemberWorkloadService.php:29-31); (2) role label "Được giao" for 11 rows.
Ruling: (1) honour the 15/09 decision — revert listInProgress(), add 11 locally only at SolutionService:968 and SolutionModuleService:378 upcoming lists — fix round 1. Cost if wrong: none.
Ruling: (2) keep label for now; ask user at end (needs FE + app) — parked as user question.
Task 6: minor (deferred): reminders only cover overdue (not upcoming/morning digest/Monday) — ask user at end
Task 6: minor (deferred): Việc của tôi uses CurrentCompany managedUnits vs reminders use unit's company receivers — multi-company drift
Task 6: fix round 1 implementer 6b89e7299 (controller verified listInProgress identical to pre-branch). Task 7: dispatched (BASE 6b89e7299) in parallel with T6 re-review (read-only).
Task 6: fix round 1/5 (1 addressed, 0 open — listInProgress reverted, 11 local in 2 upcoming lists; commits df9a047..6b89e72). Implementer reported the module-upcoming test GREEN (covers route).
Task 6: complete (commits 0d7cf6a..6b89e72, review clean after fix)
Env: :8075 (pid 45541) + :3075 (pid 45542) restarted on wt-giao-nhiem-vu-don-vi (old wt-giao-viec-don-vi servers killed by PID 65241/60285). Logs /private/tmp/claude-501/api8075.log, client3075.log.
Task 7: implementer DONE 368f2de84 (Workspace 332/1 pre-existing, Issue 111, Task 91). Changed WorkspaceIssueListTest::test_tao_tu_nhom_luu_workspace_id_va_giao_nguoi_ngoai_nhom (T6). Open items: (1) HandoverService issue assignee change ignores switch; (2) Issue assignable-employees not filtered by members when switch off; (3) unit TASK in group after switch OFF: assign within unit still member-checked; (4) PENDING_APPROVAL→assigned no main-assignee re-check; (5) no chat system message on toggle.
Ruling (3): apply decision B to Tasks too — unit tasks never member-checked (spec T5 "việc cũ giữ nguyên"; consistent with Issues) — goes to fix round with review findings.
Ruling (2): Issue + Task assignable-employees must return only members when the group switch is OFF and the target is đích danh — otherwise UI offers people BE rejects — goes to fix round.
Ruling (4): accept — assignee set while switch state allowed it; T5 keeps old work.
Ruling (5): spec §5.8 said "nếu đang có" for enabled_tabs messages — check in review; defer if enabled_tabs has none.
Task 7 review: spec ❌ 2 gaps (B not applied to unit tasks: TaskService.php:1071 validateWorkspaceAssignee; assignable-employees not filtered by members — IssueController.php:115, TaskController.php:191). Fix round 1.
Ruling: Handover (HandoverService.php:979-984,1043) changing Issue assignee ignores switch — accept as exception (handover of a leaving employee must not be blocked; Task side auto-adds member) — note to user at end. Cost if wrong: outsider holds group issue after handover.
Task 7: minor (deferred): WorkspaceMemberService.php:395 use allowsOutsideAssignee() directly
Task 7: fix round 1/5 (2 addressed, 0 open — B for unit tasks, assignable-employees member filter; commits 368f2de..281d069)
Task 7: complete (commits 6b89e72..281d069, review clean after fix)
BE done: api HEAD 281d0695d. Task 8: dispatched (client BASE 91c9a8a7c)
Env: :3075 restarted (OOM) pid 60649 with NODE_OPTIONS=--max-old-space-size=8192
Task 8: implementer DONE e526e7edf (8 Playwright cases DOM-measured on :3075). Note: draft in unit mode without department saves as đích danh draft with no assignee.
Task 8 review: spec ✅; Changes requested — I1 receivers logic duplicated verbatim from IssueForm (CLAUDE.md: reuse ⇒ shared piece). Fix round 1: extract mixin used by both forms.
Task 8: minor (deferred): switching between two ON groups resets unit (loadWorkspaceFlag sets null before load)
Task 8: minor (deferred): unitErrors swallows any `status` error when no department chosen
Task 8: minor (deferred): TYPE_SPECIFIC / STATUS_AWAITING_ASSIGN hard-coded in TaskForm
Task 8: fix round 1/5 (1 addressed, 0 open — shared unitReceiversMixin; commits e526e7e..dca73b1)
Task 8: minor (deferred): IssueDetailTab.vue (563, 706-759) has a 3rd copy of receivers logic → fold into mixin
Task 8: minor (deferred): utils mixin imports from components/ (layering)
Task 8: complete (commits 91c9a8a..dca73b1, review clean after fix)
Task 9: dispatched (client BASE dca73b145)
Task 9: implementer DONE f98a1f9ce (DOM per role = next_actions; real flow assign/transfer x2/recall/send/assign from group row). Notes: Việc của tôi rows lack next_actions (panel still has them); e2e task-panel-v2 not re-run (T11); data-test act-assign renamed act-giao-viec for draft 'Giao việc'.
Task 9 review: spec ✅ (gap: Việc của tôi rows no next_actions); Changes requested — I1 TaskResource.next_actions not gated by closed group (Detail/WorkspaceItem return []), main list shows buttons panel hides; I2 no e2e.
Ruling: I1 fix in round 1 (BE TaskResource gate, api repo in user scope) — writes already blocked by TaskAccess::assertWritable on update (controller grep) so it's UI mismatch only.
Ruling: I2 e2e belongs to Task 11 per plan — not in this loop.
Ruling: Việc của tôi rows without assign buttons — accept (receivers open panel which has next_actions); mention to user.
Task 9: minor (deferred): onStepDone closes panel silently on any reload error (should only on 403/404)
Task 9: minor (deferred): barActions no longer caps at 4; TaskStepModal near-copy of IssueStepModal; send/recall don't lock busy; stray blank line in tasks/index.vue components
Task 9: fix round 1 implementer api 57a1061a0 (client unchanged). Pre-existing (out-of-band, note user): TaskResource can_edit/can_delete/can_import_result/can_approve not gated by closed group → row shows Sửa, click 423.
Task 9: fix round 1/5 (1 addressed, 0 open — closed-group gate in TaskResource; api 281d069..57a1061)
Task 9: minor (deferred): Solution lists using TaskResource without workspace eager-load may still show next_actions for closed (non-KH) groups — low risk
Task 9: complete (client dca73b1..f98a1f9 + api 281d069..57a1061, review clean after fix)
Task 10: dispatched (client BASE f98a1f9ce)
Task 10: implementer DONE 7f250d9b6. Notes: TaskForm keeps inline flag logic (helper workspaceAssignScope.js only used by IssueForm); create-group submit not exercised on UI.
Task 10 review: spec ✅; Changes requested — I1 helper workspaceAssignScope.js duplicated inline in TaskForm (~879) and TaskPanel (~422). ⚠️ create-group submit with flag not exercised → include in fix round as browser check.
Task 10: minor (deferred): IssueForm redundant inner v-if; watcher showTarget may clear assignee chosen while flag loading; WorkspaceView $set on prop; panel cache ws-allow not refreshed after toggle
Task 10: fix round 1/5 (1 addressed, 0 open — helper shared by TaskForm/TaskPanel/IssueForm; create payload verified in browser; commits 7f250d9..e833202)
Task 10: complete (commits f98a1f9..e833202, review clean after fix)
Task 11: dispatched (client BASE e83320286; e2e dir not in git)
Task 11: implementer DONE (e2e not in git). Suites: task-unit-assign 10/10, task-panel-v2 8/8, workspace-tasks 12/12, issue-unit-assign 10/10, issue-panel-v2 11/11, workspace-issues 11/12 (6a needs socket — not runnable on :3075). Notes: non-viewer PUT action ⇒ 422 not 403 (fail-closed); task-panel-v2/workspace-tasks don't clean jobs/notifications (agent cleaned its run).
Task 11 review: coverage ✅ (small gap: non-assignee calling transfer/refuse); Changes requested — I1 case 3 panelSteps==[] can pass vacuously (no wait for action-bar); I2 beforeAll deletes employee_manage_departments by condition (NV 24, dept 50, part 3) — could delete a pre-existing real row.
Ruling: include Minor line 616 `.catch(() => [])` in round 1 (same vacuous-pass class as I1). Minors otherwise deferred: hard-coded names, child-table list.
Ruling: T12 (app repo) dispatched in parallel with T11 fix round (e2e folder) — disjoint files/repos, no conflict.
Task 11: fix round 1/5 (3 addressed, 0 open — waitActionBar + positive control, explicit 403s, no conditional DELETE, non-assignee transfer/refuse 422). Rerun task-unit-assign 10 passed (3.6m).
Task 11: minor (deferred): leftover manage row from a crashed run is reused and never cleaned; fixed 800ms wait
Task 11: complete (e2e folder, review clean after fix)
Task 12: implementer DONE a5659e9 (analyze clean, no make gen). API name getTaskAssignableEmployees(taskId, action).
Ruling: app "group ON ⇒ Người thực hiện = whole company" (spec §5.4) moved into Task 14 (group-related) — cost: none.
Task 12 review: spec ✅ quality Approved.
Task 12: minor (deferred): editing unit draft doesn't trigger receivers check on load (same as issue form); ~120 lines receivers logic duplicated with work_issue_form_page.dart; _recvFuture not reset; locked target bar shown on đích danh edit; receivers error blocks Lưu nháp too (compare web)
Task 12: complete (app 05130bc..a5659e9, review clean). Simulator check by main session pending (after T14).
Task 13: dispatched (app BASE a5659e9)
Task 13: implementer DONE 4ea3d5b (analyze clean, no gen). Notes: refuse only in status pill (web has it on action bar); reason max 500 vs BE 1000; group_work_page / Việc của tôi no step buttons; list row round button Gửi/Phân công added.
Task 13 review: spec ✅ quality Approved. ⚠️ banner at status 2: controller checked — nextActions at PENDING_APPROVAL only recall(→1) for creator; no to_status 3 ⇒ banner unaffected.
Task 13: minor (deferred): detail closes after transfer/refuse on any reload error (only 403/404 should); _stepConfirm builds AppDialog (~20 dup lines); refuse only in pill when footer has main button — check on simulator
Task 13: complete (app a5659e9..4ea3d5b, review clean)
Task 14: dispatched (app BASE 4ea3d5b) incl. moved item: group ON ⇒ task form Người thực hiện = whole company
Task 14: implementer DONE d139967 (analyze clean, no gen). Concern: OFF filter = company-employees ∩ members drops cross-company members.
Task 14 review: spec ❌ Important — OFF list = company-employees ∩ members drops cross-company members (work_group_scope.dart:656-661, :688); controller verified assignableIds = workspace_members by role, no company filter. Fix round 1: OFF uses members API (?assignable=1) directly like web.
Task 14: minor (deferred): group load failure ⇒ people list unfiltered (BE 422 guards), same as web
Task 14: fix round 1 implementer 48ef633 (members API ?assignable=1 for OFF).
Task 14: fix round 1/5 (1 addressed, 0 open; d139967..48ef633). Task 14: complete (app 4ea3d5b..48ef633). Simulator verification (T12–14) in progress by main session; temp role SIM-TMP id 1000004889 on NV 13, test task 53901 (by 243) — CLEAN UP after.
Out-of-band (note user): app task form 'Người thực hiện (nhiều)' row RIGHT OVERFLOWED 28px for Nhiệm vụ chung — pre-existing (label unchanged since base).
Simulator T12–T14 verified by main session (unit assigner assign; B4 reassign only; assignee transfer+refuse; refuse ⇒ 11; form target/receivers red error; Nhiệm vụ chung hides; group switch ON company list / OFF members only, switch persisted). Cleanup done (tasks 53901/53902, role, ws17769=0).
FINAL REVIEW: With fixes. Important: I1a remove unit from assigned task not locked; I1b is_import_result applies handling_* unchecked; I2 extension request not cancelled on reassign/transfer/refuse/recall; I3 draft assignee wrongly notified "bị thay"; I4 old app 113 not run on simulator. Minor: M-a no chat system msg on toggle; M-b Issue unit change in group OFF unchecked + assertNoOpenTasks counts unit tasks; M-c unit mode accepts parent_id; M-d concurrent assign no lock; M-e role label (user Q); M-f app reason 500 vs 1000.
Ruling: M-b — Issue PATCH/PUT changing to a unit inside a group with switch OFF ⇒ 422 workspace_id (same as Task; spec "NEW unit target in group OFF ⇒ 422"); assertNoOpenTasks excludes unit tasks (decision B: unit items not tied to membership). Cost if wrong: small rule tweak.
Ruling: fix wave includes I1, I2, I3, M-a, M-b, M-c, M-d, M-f; M-e → user question; I4 → main session runs old app build on simulator after fixes.
Final fix wave: dispatched (api BASE 57a1061a0, app BASE 48ef633)
I4 done by main session: app build 113 (0759e85) on simulator vs :8075 — status-11 task list/detail OK (BE status name), Thu hồi OK, direct assignee change ⇒ BE message toast (no crash). Limitation: after recall, old app cannot send a unit draft (edit form lacks unit field; BE 422 on status + handling_department_id shown only as "Còn 2 ô"). Note to user (B3: deploy app together). Test task 53903 to clean.
Final fix wave: api 19ae41737, app a00b34f. Leftovers: bulk member removal ignores switch (pre-existing); lock only on action steps; auto-cancelled extension no history row (same as Issue).
Final fix wave re-review: 9/9 ADDRESSED, no new Critical/Important.
Final: parked — M-c residual: PUT keeping same unit + parent_id can turn a unit task into a child (direct API only) — Ruling: real but nothing builds on it; fix in next round — cost: an API-only odd record.
