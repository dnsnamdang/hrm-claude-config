# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/hrm-claude-config/hrm/.plans/meeting-online/bang-trang/plan.md
Spec: /Users/dnsnamdang/Documents/DNSMEDIA/websites/hrm-claude-config/hrm/.plans/meeting-online/bang-trang/design.md
Scope: GĐ5a Tasks 1–9. api worktree wt-hop-truc-tuyen/hrm-api (BASE f3f32adc1), client wt-hop-truc-tuyen/hrm-client (BASE b6e04b822). Branch gop_db-hop-truc-tuyen. User approved coding 06/12 ("1" = subagent-driven, scope as listed). Push needs asking.

## Pre-flight
| Rows | Finding |
|---|---|
| T1 → T2..T5 (models, columns) | consistent names; T5 adds finalize + log; ok |
| T2 → T3 (service results → HTTP codes) | mapping given in T3; ok |
| T4 → T5 (render signature) | ok |
| T3 → T6/T7 (state shape open/opened_by/items/banned) | ok |
| T6 → T7/T8 (model API) | ok |
| T1 self | Step 4 runs migration on local DB (db_gop_6_11, shared) — needs user OK |
| T7 self | Playwright 2 browsers needs local servers; reuse existing :8090/:3090 per memory |
| T8/T9 e2e spec path HRM/e2e/tests — check exists |
Ruling: T1 implementer writes migration but does NOT run migrate; controller shows --pretend to user, runs only after OK — CLAUDE.md rule — cost: one pause.
Ruling: Tests run against local DB db_gop_6_11 with DatabaseTransactions (existing pattern) — no sqlite.

## Progress
Task 1: dispatched impl (BASE api f3f32adc1)
Task 1: migration run on local db_gop_6_11 after user OK (06/12); test 2/2 green; review dispatched
Task 1: complete (commits f3f32ad..f0c2e7f, review clean; minors carried)
Carried to T2/T5: (a) unique keys with session_started_at NULL don't dedupe in MySQL ⇒ bans/snapshot writes must use lock + firstOrCreate; (b) items extend BaseModel (spatie LogsActivity logFillable) ⇒ each stroke may write activity_log row with full data — T2 decide disable logging for Item; (c) redundant room_id index — ignore.
Task 2: dispatched impl opus (BASE f0c2e7f8f)
Task 2: impl DONE_WITH_CONCERNS 48275ec48 (16 tests; folder 323 green). Item $recordEvents=[] (activity log off for strokes).
Ruling: addItem unlocked ⇒ ≤ few strokes past 5000 / a stroke racing a ban by ms may pass — accepted (design failure is about persistent bypass; cost: negligible).
Ruling (revised): security review flagged addItem TOCTOU (count/ratelimit/ban not atomic). Fix cheaply in T2 fix round: lock room row in addItem txn, check ban+count inside lock, RateLimiter hit-then-check. Supersedes earlier 'accepted' ruling.
Task 2: review Approved (0 Critical/Important). Security review (automated) TOCTOU on addItem ⇒ treated as Important, enters fix loop.
Ruling: fold reviewer minors #1 (json_encode false ⇒ invalid) and #2 (dup client_uid only same identity, report deleted) into the same round — cheap, same function. Minor #4 (clear when closed emits; setBan any identity; open by banned) deferred to final review.
Ruling: client_uid dedupe moves BEFORE too_many/rate checks (idempotent retry must return stored stroke) — deviates from brief order; spec silent; cost if wrong: none.
Task 2: fix round 1/5 (4 addressed, 0 open; commits 48275ec..96eba0e)
Task 2: minor (deferred): addItem uses caller $r (not locked row) for session/ban/count — stale room object ⇒ old session; final review.
Task 2: minor (deferred): clear() emits when closed/empty; setBan accepts identity not in room; open() not refused for banned.
Task 2: complete (commits f0c2e7f..96eba0e, review clean)
Task 3: dispatched impl sonnet (BASE 96eba0eca)
Task 3: impl DONE_WITH_CONCERNS c52afe72e (14 tests; folder 341 green). Concern: guest throttle meeting_guest 60/min shared ⇒ guest drawing hits 429 — likely needs own limiter (pending review).
Task 3: review Approved-conditional; Important plan-mandated: guest throttle meeting_guest (60/min shared) blocks drawing.
Ruling: guest whiteboard routes get a dedicated per-guest limiter `meeting_guest_wb` (keyed like meeting_guest, 600/min) instead of meeting_guest; service 10/s still the real cap — spec says guests draw ("thất bại nếu nét hiện chậm") — cost if wrong: looser guest flood bound (still capped by service).
Task 3: minor (deferred): fail() made public + controller instantiation (prefer trait); test gaps guest 409 closed/too_many; extra query per state poll.
Task 3: fix round 1/5 (2 addressed, 0 open; commits c52afe7..252ceb3)
Task 3: complete (commits 96eba0e..252ceb3, review clean)
Task 4: dispatched impl sonnet (BASE 252ceb39f)
Task 3: security review (automated) — GET /whiteboard + open on 600/min limiter ⇒ heavy GET (≤5000 strokes) floodable. Ruling: move guest GET + open back to throttle:meeting_guest; only items POST/DELETE keep meeting_guest_wb. Queue as Task 3 fix round 2 after Task 4 commits (avoid concurrent commits).
Task 4: impl DONE_WITH_CONCERNS 24437a329 (6 unit; folder 342 green). No RED evidence kept.
CONTRACT for T7 (web canvas must match SVG): text (x,y)=top-left; first baseline y+fontSize; next lines +1.2×fontSize; arrow head filled triangle length 4×width, ±30°; zero-length arrow no head; invalid width ⇒ stroke skipped; unknown color ⇒ #212529.
Task 4: review Needs fixes — Important: XML-illegal control chars / invalid UTF-8 in text ⇒ unparseable SVG (whole image breaks). Queue fix round 1 after T3 fix2 commits. Fold minor #2 (clamp coords abs>1e6 ⇒ skip) + tests for arrow head/zero-length/multiline.
Task 3: fix round 2/5 (1 addressed, 0 open; commit 3ea7caf) — still complete
Task 4: fix round 1/5 (3 addressed, 0 open; commit 45637bc)
Task 4: minor (deferred): text of only forbidden chars ⇒ empty invisible <text> line.
Task 4: complete (commits 252ceb3..45637bc excluding 3ea7caf, review clean)
Task 5: dispatched impl opus (BASE 45637bc88)
Task 5: impl DONE_WITH_CONCERNS 93fa35249 (13 tests; folder 356 green). Concerns: S3 write inside room-lock txn; disk error ⇒ rollback keeps strokes/open.
Task 5: review Needs fixes — Important: (1) S3 put under room row lock, no timeout; (2) failed save rolls back board close ⇒ whiteboard_open leaks into next session.
Ruling: fix (1) by put outside txn (lock-free pre-check, render+put, then lock/recheck/insert/cleanup); do NOT change RecordingDisk timeouts (GĐ3 shared, deferred to final review). Fix (2): failure branch still cleans+closes when room still on $session? — no: keep strokes for retry but set whiteboard_open=false; AND reset whiteboard_open=false when a new session starts (idle→live). Fold minors #2 (real put-false test) #3 (count deleted_by=system =2).
Task 5: minor (deferred): item_count counts skipped rows; exists()+get() 2 round trips; TTL constant coupling; RecordingDisk no HTTP timeout.
Task 5: fix round 1/5 (4 addressed, 0 open; commit e211b54)
Task 5: minor (deferred): put ok but room row gone ⇒ orphan file; failed-save strokes never retried unless finalize re-called.
Task 5: complete (commits 45637bc..e211b54, review clean). BE done: api HEAD e211b54b3.
Task 6: dispatched impl sonnet (client BASE b6e04b822)
Task 6: impl DONE 8fdeab6ca (10 tests; no RED kept)
Task 6: review Approved; Important: stale queued toggle events replayed over snapshot.
Ruling: load() replays only item.added/removed; if any opened/closed/cleared/ban.changed was queued, load() returns {reload:true} (and keeps queueing) so the caller re-GETs once — no BE seq needed. Fold minors: abortLoad(), public dropLiveOf(identity) + load drops live of banned, applyLive validates whitelist color/width/kind and ≤2000 points (else ignore), tests for these.
Task 6: fix round 1/5 (5 addressed, 0 open; commit 6a083f0)
Task 6: complete (client b6e04b8..6a083f0, review clean)
Ruling: e2e spec path = HRM/e2e/tests/assign/meeting-online-whiteboard.spec.ts (actual layout; plan said tests/ root). e2e outside git.
Task 7: dispatched impl opus (client BASE 6a083f080)
Task 7: impl DONE_WITH_CONCERNS 92e77a1ce (e2e 8 passed; room spec 23 passed). Konva 9.3.22.
Ruling: release→B saved stroke 1–2 s locally is php -S single-thread queueing (baseline authed request 0.27 s, LiveKit twirp 23 ms measured by controller) — not a code defect; e2e asserts FE part only; re-measure on dev/prod (php-fpm). Cost if wrong: slow commit on prod — final review + deploy check.
Task 7: review Needs fixes — Important: (1) focus stays on toolbar/chat ⇒ Space-pan & Ctrl+Z broken, Space activates focused button; (2) every wb.live redraws whole item layer (spec §7); (3) long pen stroke exceeds 2000 pts/15KB ⇒ lost at save.
Ruling: fold minors: undo in-flight set; ignore 2nd pointerdown while dragging; separate remove-error msg; e2e cases (chat-typing Ctrl+Z, Space pan, 429/409 ⇒ dropLocal+toast via page.route); DB password from env. Defer: textarea baseline offset, Space on links, closed-room message.
Task 7: fix round 1/5 (7 addressed, 0 open; client 92e77a1..18041c6)
Task 7: minor (deferred): stuck dragging if pointerup lost (call stopDrag on blur); Space on in-board button no longer activates it (a11y); 1-point dot after split release; W4b comment inaccurate; POST latency 1–2 s locally (measure on dev).
Task 7: complete (client 6a083f0..18041c6, review clean)
Task 8: dispatched impl opus (client BASE 18041c64d)
Task 8: impl DONE_WITH_CONCERNS 54eea41de (whiteboard spec 16 passed in 1 run, W4b flaky; room 24; guest 30).
Task 7: REOPENED — bug found by T8: Ctrl+Z while own newest strokes still pending POST deletes an OLDER confirmed stroke. Ruling: undo targets newest own stroke incl. pending; if pending ⇒ mark "undo on confirm" (DELETE right after confirm, or drop if POST fails); never jump to older stroke while newer pending exist. Fix round 2 to T7 implementer.
Task 8 ruling (concern 2): load whiteboard state (incl. banned) at join even when board closed, so ban labels are right.
Task 8: review Needs fixes — Important: (1) ban list only loaded when board open ⇒ wrong label/badge; (2) optimistic ban event queued during load ⇒ lag. Queue fix round 1 after T7 fix2 commits. Ruling: GET state at join even when closed (staff + guest); optimistic local ban via wb.ban.changed applied even during load (model: ban.changed applied immediately AND queued is fine since reload path). Minor fold: dedicated badge class.
Task 7: fix round 2 impl f54555716 (whiteboard spec 17 passed ×3)
Task 7: fix round 2/5 (1 addressed, 0 open; client 54eea41..f545557) — complete again.
Task 7: minor (deferred): undone-pending stroke whose POST errors after wb.item.added stays hidden locally forever; removing['p'+uid] not cleaned on POST fail.
Task 8: fix round 1 impl 2eaa04dea (whiteboard 18 passed ×2, room 24, guest 30)
Task 9: dispatched impl sonnet (client BASE 2eaa04dea); T8 fix re-review in parallel
Task 8: fix round 1/5 (4 addressed, 0 open; client f545557..2eaa04d)
Task 8: minor (deferred): extra GET of board (≤5000 strokes) on every join; guest join-time ban load no e2e; eslint/prettier/nuxt build not run (final).
Task 8: complete (client 18041c6..2eaa04d excluding f545557, review clean)
Task 9: impl DONE_WITH_CONCERNS 0d6064ed6 (whiteboard 21 passed; phieu 16; PHPUnit 360; room 1 failed P2b under load, guest unfinished) — controller to rerun room+guest alone
Task 9: review Needs fixes — Important: 2nd image error leaves broken <img>, no message. Fold minor: canvas cap ~16 MP with scale. Deferred: prod CORS for fetch of signed URL path (check route under api/*), cards not keyboard-focusable.
Guest e2e (T9 run, under load): G8 failed — guest page stayed "waiting" after admit (20 s) + an API POST timeout 15 s ⇒ suspect overload; controller reruns room + guest alone after T9 fix commits.
Task 9: fix round 1 impl 31889b2a8 — e2e not verifiable: machine load 34–63 (my Android emulator 100% CPU + another session's e2e on :8061)
Task 9: fix round 1/5 (2 addressed, 0 open; client 0d6064e..31889b2) — complete by code review; e2e rerun pending (machine load).
PENDING before final review: rerun alone whiteboard / room / guest e2e when load drops; then whole-branch final review (api f3f32ad..e211b54, client b6e04b8..31889b2).
FINAL REVIEW: not mergeable. I-1 late joiner GET /whiteboard 403 before webhook sets joined_at (controller verified gate: canChat→connectedOpen requires joined_at; join creates joined_at=null) ⇒ abortLoad overrides whiteboard_open ⇒ board not shown, ban list missing. I-2 snapshot key ignores recording S3 prefix (bucket shared dev/prod ⇒ overwrite). I-3 S3 put synchronous in end-meeting request, no timeout. I-4 e2e reruns + nuxt build/eslint pending.
Ruling (fix wave): I-1 BE: whiteboard GET allowed for the caller's open row incl. pending (token issued, joined_at null) — read-only; staff + guest; FE: never override whiteboard_open from join with model.open when load failed; retry load once LiveKit connected. I-2: prefix key with meeting_online.recording.s3.prefix like recordings. I-3: synchronous part only closes board (DB); render+put+snapshot+cleanup moved to a queued job on the same queue/connection as FinalizeMeetingRecording (idempotent, retries). Fold minors: confirmLocal ghost after cleared/removed; stuck drag on window blur. Run nuxt build after.
Env: Mac IP changed 192.168.2.4→192.168.1.58 ⇒ LiveKit node_ip stale ⇒ phase out. Controller fixed node_ip + restarted LiveKit (new PID 54672). Whiteboard e2e after: 3 passed, W4 failed (B stroke reached A >3 s; local POST latency) — timing, not logic.
FIX WAVE: api 5adae7e90, client 2e620482d (PHPUnit 366 OK; unit 38; e2e whiteboard 22, room 24, phieu 16 alone, guest 30 on quiet machine; nuxt build OK). Concerns: meeting_ai queue shared with long transcription; stream no key-prefix check.
FIX WAVE re-review: I-1,I-2,I-3,M-1,M-2,M-3 ADDRESSED. New Important: FinalizeMeetingWhiteboard retryUntil = 90 min ⇒ job behind long meeting_ai transcription fails unrun (Laravel marks failed when retryUntil passed).
Ruling: load-bearing + one-line ⇒ apply a tiny scoped fix (retryUntil window = same as FinalizeMeetingRecording ~25 h; failed() logs error) via the fix agent, PHPUnit only — cost if wrong: none (parity with existing job). Minors left: timed-out put not retried; lock-busy release counts attempts; double load failure shows board without history (only reconnect recovers).
FINAL: tiny fix 15b6edfb8 (retryUntil 25h + failed log; 367 PHPUnit OK). GĐ5a DONE. api f3f32adc1..15b6edfb8, client b6e04b822..2e620482d. Not pushed.
