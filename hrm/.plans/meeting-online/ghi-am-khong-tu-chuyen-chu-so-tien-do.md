# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/hrm-claude-config/hrm/.plans/meeting-online/ghi-am-khong-tu-chuyen-chu-plan.md
Spec: /Users/dnsnamdang/Documents/DNSMEDIA/websites/hrm-claude-config/hrm/.plans/meeting-online/ghi-am-khong-tu-chuyen-chu.md
Scope: Tasks 1-5. api BASE 15b6edfb8, client BASE 2e620482d. User approved coding 06/12 ("1").
Ruling: T1 migration not run by implementer; controller shows --pretend to user first.
## Progress
Task 1: impl 060ac4bec; awaiting user OK for migration
Task 1: migration run local after user OK; schema test green
Task 1: complete (15b6edf..060ac4b, review clean; minors deferred: index not asserted, room() extra, path 255)
Task 2: impl 02c83cc77 (folder 372 green). Creator class deleted.
Task 2: complete (060ac4b..02c83cc, review clean). Minors deferred: late segment after file ⇒ re-downloaded each dispatch (consider marking error); no whereNull(merged_at) guard; stale test comment. Note: phiếu log shows "Chờ nối file" until Task 3/4 — don't deploy between.
Task 3: impl 7fd1f98a7 (12 new; MeetingOnline 384, MeetingAi 49, Unit MeetingAi 30). Deviations: transcribe dispatched after transaction (not afterCommit); locks meetings row; download_url signed.
Task 3: complete (02c83cc..7fd1f98, review clean; upload path verified identical line-by-line, lock order no inversion).
Task 3: minor (deferred → should add before merge): test for upload losing race (BUSY ⇒ file deleted + 409) — prod path; created_by test uses same user; redundant minutes lock comment.
Task 4: impl 5ecc2cc61 (recfile spec 9, phieu 16; whiteboard spec blocked by stale LiveKit IP — controller fixed node_ip 192.168.2.4, LiveKit PID 11901). Success path stubbed (no Whisper locally).
Task 4: complete (client 2e62048..5ecc2cc, review clean; canSendAi == server canEdit verified). Pending: rerun whiteboard spec after LiveKit IP fix.
Task 5: impl a1f08031d (recfile spec 14, phieu 16; meeting-complete-after-minutes 1 failed — unverified if pre-existing)
Task 5: complete (client 5ecc2cc..a1f0803, review clean). Minor to fix in final wave: 409 in picker should load(true).
Whiteboard e2e rerun (controller, after LiveKit IP fix): 22 passed.
FINAL REVIEW: ready with fixes. Ruling (one fix wave): RoomShell recording texts → "lưu trên phiếu, ai cần thì Gửi chuyển chữ + AI"; picker @busy ⇒ load(true)+loadRecFiles; PHPUnit for upload race (BUSY ⇒ stored file deleted + 409); phiếu note for failed/never-merged segments ("Không lưu được file ghi âm của buổi họp, liên hệ quản trị"); stale comments; investigate meeting-complete-after-minutes failure (pre-existing?). TPE_APP wording: grep only, report (app repo outside approved scope).
User 'sửa luôn' ⇒ controller fixed TPE_APP texts directly (3 strings + comment + test name), analyze clean, 150 tests pass, commit d8a21a87 on feature/hop-truc-tuyen (not pushed).
FIX WAVE: api d9cc71458, client a5e417a51 (PHPUnit 385/49/30; e2e recfile 16, phieu 16, room 24). meeting-complete-after-minutes = env (auth state for :3091).
Re-review fix wave: 5/5 ADDRESSED. DONE.
