# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/agent-chat/chat/gd43-chat-giao-viec/gd43-the-nhiem-vu/plan.md

Spec: .../gd43-the-nhiem-vu/design.md (đọc §9–10)
Worktrees: API /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-the-nhiem-vu/hrm-api (gop_db-chat-the-nhiem-vu, base 52b14a5f7)
           Client /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-the-nhiem-vu/hrm-client (gop_db-chat-the-nhiem-vu, base 8db056ee5)
           App /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-tpe-app-the-nhiem-vu (feature/chat-the-nhiem-vu, base 0fecd05; flutter app in app/)
PHP: /opt/homebrew/opt/php@8.1/bin/php -d memory_limit=2G vendor/bin/phpunit <path>
DB local db_gop_6_11: user cho phép chạy migration 2026_11_30_000001_add_body_text_to_chat_messages_table (đã chạy 28/11). Không chạy migration khác.

## Baseline (trước khi sửa)
- Feature/Task: OK 102/102
- Feature/Workspace: 480 tests, 7 failures sẵn có: ChatCallQueryTest x2, ChatCallStartTest x4, WorkspaceTaskListTest::test_start_approval_matches_detail_when_assignee_company_inactive
- ChatTaskCardTest: OK 16/16 (sau migration body_text)

## Pre-flight scan
| Cặp/Task | Sản xuất ↔ Tiêu thụ | Kết quả |
|---|---|---|
| T1→T5/T6 | saveDailyReport giữ hours/note khi vắng ↔ nút Cập nhật % gửi chỉ progress_pct | khớp |
| T2→T4 | payload thẻ có actions ↔ gói realtime KHÔNG có actions, FE gọi GET chat/task-cards/{task} | khớp |
| T2→T5/T6 | actions{key,label,requires,to_status,extension_id} ↔ FE/app gọi API sẵn có theo to_status | khớp (T5 câu "bổ sung ở Task 2 nếu thiếu" đã thừa vì T2 Interfaces có to_status) |
| T3↔T4 | T3 sửa Task::booted (created + assignee changed); T4 sửa TaskChatSync::flush + touch() | không trùng file; cả hai afterCommit |
| T3 | thẻ từ tin (postTaskCard) tạo trong transaction trước commit ↔ poster afterCommit chống trùng | khớp: lúc callback chạy thẻ nguồn đã có ⇒ bỏ qua task đầu |
| T2 | test "direct không moved" ↔ test cũ test_card_in_direct_conversation_rejected (gửi TAY) | không mâu thuẫn: gửi tay vào 1–1 vẫn chặn |
| T5 | e2e cần server; ↔ hạn chế mở cổng | Ruling dưới |

Ruling: T2 `cardCodes` (~443) cũng nới cho hội thoại direct như $inGroup — design §9 nói thẻ 1–1 phải hiện mã — nếu sai chỉ thừa mã trên tin trả lời.
Ruling: `reject_result` to_status = REJECTED (7), `result` to_status = quickAction()['to'] — theo luồng TaskResultTab hiện có — sai thì nút trả lại đi sai trạng thái, test bắt.
Ruling: e2e (T5) chạy trên server worktree cổng riêng :8085/:3085 + socket :8897, tắt sau khi xong — máy chậm, chỉ mở khi tới T5.

## Tasks
- T1 dispatched: implementer ad415eb45f889ae57 (sonnet). BASE api 52b14a5f7, client 8db056ee5
Ruling: kiểm Playwright màn daily-report của T1 dời sang lúc dựng server ở T5 — máy chậm, gom 1 lần mở cổng — nếu sai chỉ chậm phát hiện lỗi FE T1.
Task 1: complete (api 52b14a5..19daaa8, client 8db056e..5bcb670, review clean; 3 minor ghi nhận)
  Minor để T5: dòng hôm nay mới tạo không gửi hours ⇒ hours NULL (trước là 0) — kiểm khi ghi % từ thẻ.
  Minor: chưa test biên 100 / -1 — để final review.
  Còn nợ: Playwright màn daily-report (làm lúc dựng server T5).
- T2 dispatched: implementer a29d515323b206992 (opus). BASE api 19daaa87f
Ruling: map quickAction approve ⇒ approve_result(DONE)+reject_result(REJECTED, reason); send/recall không hiện trên thẻ — design §4 chỉ liệt kê nút thẻ — sai thì thiếu nút, thêm được sau.
Ruling: pending_extension chỉ trả cho người quyết định gia hạn hoặc người làm — tránh lộ lý do cho người ngoài — sai thì thiếu thông tin hiển thị.
T2 report DONE_WITH_CONCERNS (96e037a2b). Interface cho T4–T6: card.actions === null ⇒ FE phải gọi GET chat/task-cards/{id}; [] ⇒ không có nút. pending_extension null tương tự.
Ruling: bỏ field `style` của action (brief không có) — FE tự chọn kiểu theo key — sai chỉ là kiểu nút.
T2 review: Approved + 1 Important (plan-mandated): thẻ 1–1 hiện dữ liệu sống không kiểm người xem.
Ruling: SỬA — thẻ trong hội thoại direct chỉ hợp lệ khi người xem là created_by/assignee_id/approver_id của việc, ngược lại stub moved:true; gói trung lập (viewer 0) trong direct hợp lệ chỉ khi CẢ 2 thành viên thuộc 3 vai đó — spec: không lệch quyền, quy tắc fail-closed — sai thì người giao cũ (không còn vai) mất dữ liệu thẻ cũ, chấp nhận.
Task 2: minor (deferred): stub deleted/moved chép lặp — gom hàm.
Task 2: minor (deferred): test_assignee_sees_start_on_todo comment nói có transfer nhưng không assert.
Task 2: minor (deferred): ChatController::taskCard đọc Task 2 lần.
Note T4: broadcast vào direct phải áp cùng luật (lọc người nhận hoặc gói trung lập như trên).
Task 2: fix round 1/5 (1 addressed, 0 open — thẻ 1–1 lọc theo vai; commits 96e037a..09fc5cb)
Task 2: complete (api 19daaa8..09fc5cb, review clean)
- T3 dispatched: implementer a341c229f5feabf1a (opus). BASE api 09fc5cbb0
T3 report DONE_WITH_CONCERNS (713c28d2a). Ruling: nhóm chỉ khi CẢ người giao và người làm là thành viên còn hoạt động — design §3.6 [B] không nới quyền gửi nhóm — sai thì một số thẻ đi 1–1 thay vì nhóm.
Ruling: chấp nhận gửi thẻ khi việc rời Nháp/Chờ phân công mà đã có người làm (có dedupe) — design §3.5 "khi có người làm mới" hiểu rộng — sai thì thừa 1 thẻ.
Task 3: complete (api 09fc5cb..713c28d, review clean)
Task 3: minor (deferred): PushChatMessage truy vấn "tin mới hơn" không limit — nên dừng ở tin đầu tiên không no_push.
Task 3: minor (deferred): PublishChatActivity find() thừa để đọc meta.
Task 3: minor (deferred): thiếu test người giao ngoài nhóm + người làm trong nhóm ⇒ 1–1.
Task 3: minor (deferred): chống trùng không khoá dòng (2 request đồng thời).
Task 3: minor (deferred): Bus::assertDispatched trong test tin chữ không chứng minh gì.
HỎI USER cuối GĐ: (a) việc con: cha N con cùng nhóm ⇒ N thẻ liên tiếp; (b) bàn giao nhận việc không sinh thẻ (người nhận tự thao tác).
- T4 dispatched: implementer a646677795b8c10d4 (sonnet). BASE api 713c28d2a
T4 review: spec ✅, test fail trên base (đọc code), 1 Important: EmployeeProfiles::of dựng lại theo từng hội thoại direct (N+1). Gửi fix round 1 (kèm minor rẻ: try/catch riêng flushDirect, test thẻ thu hồi).
Task 4: minor (deferred): dùng FQCN TaskChatSync trong TaskExtensionService (phong cách).
Task 4: fix round 1/5 (1 addressed, 0 open — dựng hồ sơ 1 lần; commits 52fcfc6..8928c2e)
Task 4: complete (api 713c28d..8928c2e, review clean)
Servers T5: API worktree php8.1 -S 127.0.0.1:8085 (pid 13695), client Nuxt DEV_SERVER_PORT=3085 (worktree .env BASE_API_URL=http://127.0.0.1:8085, chưa commit, .env không track). Log ở scratchpad api8085.log / client3085.log. Tắt khi xong T5.
- T5 dispatched: implementer a96aba5d56a3417da (opus). BASE client 5bcb67033
T5 report DONE_WITH_CONCERNS (client 14abcc36b, e2e spec ngoài git 8 passed). Servers giờ: client :3085 pid 18384 (NODE_OPTIONS 8192), API :8085 PHP_CLI_SERVER_WORKERS=4 (pid mới).
Ruling: nút Duyệt KQ/triển khai/gia hạn có hộp xác nhận theo button-convention 6c — HRM CLAUDE.md "skill thắng spec về hình thức UI" — sai thì thêm 1 bước bấm.
Ruling: GET task-cards dùng TaskAccess (không luật 3 vai 1–1) chấp nhận — người xem đã có quyền xem việc, không lộ — sai chỉ là thẻ hiện lại dữ liệu cho người có quyền.
Ngoài luồng (báo user): BE cho DONE → REJECTED (trả lại sau khi đã duyệt) — có sẵn từ trước, chưa kiểm cố ý hay không.
Bộ e2e cũ đỏ sẵn trên base: chat-core/chat-task-status/chat-drawer/workspace-tasks mỗi bộ 1 ca (realtime không socket; ô soạn rich text "Not an input element").
T5 review: Needs fixes — 2 Important (socket message.updated đóng form + nút chớp; e2e afterAll khôi phục rule thật dễ bỏ qua). Gửi fix round 1.
Task 5: minor (deferred): max-inline của V2BaseRowActions khó hiểu; panelTaskId không xoá khi tạo mới; thiếu e2e refuse + nhóm panel; e2e để lại notifications cho NV 24/13.
Final-review chú ý: e2e chat-drawer / workspace-tasks phần lớn "did not run" cả trên base (spec cũ coi ô soạn là textarea) ⇒ ngăn trượt + tab Nhiệm vụ nhóm chưa có hồi quy thật.
Task 5: fix round 1/5 (2 addressed, 0 open — giữ form khi socket cập nhật; e2e khôi phục rule; commits 14abcc3..9457f80)
Task 5: complete (client 5bcb670..9457f80, review clean)
Task 5: minor (deferred): restorePausedRules không kiểm đầu ra OK.
Ruling T6: không sửa appButtonIcon() (custom_view dùng chung, TPE_APP CLAUDE.md bắt hỏi) — truyền icon: tường minh cho chữ mới — sai thì sau phải dời vào bảng.
Ruling T6: agent nền chỉ code + fvm dart analyze + flutter test unit/widget; KHÔNG make gen/build/simulator (TPE_APP quy tắc cứng) — controller tự chạy máy ảo sau.
- T6 dispatched: implementer a88b57f25c6b0864d (opus). BASE app 0fecd05
T6 report DONE_WITH_CONCERNS (app 2fc6ef7). Concerns: sheet dùng lại showWorkEditSheet [Mở đầy đủ|Gửi|Đóng] lệch app-ui-convention 1c; ≥3 nút ⇒ [Khác | nút chính]; hàng 3 nút sheet tràn 6.8px ở 402 (font test) ⇒ đo trên máy ảo; Mở đầy đủ ⇒ WorkTaskResultPage.
T6 review: Needs fixes — Important: footer sheet tràn màn hẹp (test nới 600 che lỗi). Gửi fix round 1.
Ruling: sheet theo app-ui-convention 1c [Hủy | Gửi], "Mở đầy đủ" chuyển vào thân sheet — skill thắng; brief controller "Huỷ last" sai cho sheet (đúng cho dialog) — sai thì đổi lại thứ tự.
Task 6: minor (deferred): người duyệt thấy [Khác | Duyệt kết quả] (Trả lại trong menu) — web hiện thẳng 3 nút; báo user.
Task 6: minor (deferred): 2 lượt tải lại thẻ có thể về sai thứ tự; bấm Mở đầy đủ lúc đang gửi.
Ngoài luồng: app test chat có 4 ca đỏ sẵn (chat_list_tabs_test 1, workspace_info_test 3) + 11 cảnh báo analyze sẵn có.
Task 6: fix round 1/5 (1+extras addressed, 0 open — sheet [Hủy|Gửi], test màn hẹp; commits 2fc6ef7..ccc5fb2)
Task 6: code complete (app 0fecd05..ccc5fb2, review clean); CÒN: controller thử máy ảo (mục 6 báo cáo T6) — đang dựng app tpeLocal trỏ :8085.
Task 6: minor (deferred): câu xác nhận gia hạn viết hoa "Nhiệm" giữa câu.
T6 máy ảo (controller, iPhone 18 Pro, tpeLocal→:8085, namdangit): thẻ tự gửi 1–1 (unread, không push) ✅; [Khác|Bắt đầu] ✅; bấm 2 lần ⇒ 1 lịch sử đổi trạng thái ✅; Khác ⇒ menu Cập nhật %/Xin gia hạn/Xem chi tiết ✅; sheet % [Hủy|Lưu], 120 báo đỏ giữ số, 75 ⇒ thẻ 75% ✅; bàn phím ảo không che nút ✅; Báo KQ trống ⇒ "Bắt buộc phải nhập", có chữ ⇒ "Hoàn thành - Chờ duyệt" + chỉ Xem chi tiết ✅. Chưa thử vai người duyệt trên app (không có mật khẩu NV24) — vai này đã phủ ở e2e web.
Phát hiện (final review): sau Báo KQ nhanh thẻ vẫn 75% (displayProgressPct ưu tiên progress_pct log; result nhanh chỉ gửi progress_percent=100). Web TaskResultTab gửi kèm progress_logs 100 khi có lịch báo cáo.
Task 1: nợ Playwright daily-report ĐÃ TRẢ ở T5 (2 việc: 80→50, 30→95 lưu được, không "vượt 100%", DB 50/95) — xem task-5-report.md. Đo thẻ trong ngăn trượt + màn Tin nhắn cũng ở T5.
FINAL REVIEW: merge được sau khi sửa I1–I3.
Ruling: I1 sửa ở BE (TaskService::update: is_import_result sang REVIEW/DONE với progress_percent=100, không có progress_logs, việc đã có log ⇒ upsert dòng hôm nay 100% giữ hours/note, đồng bộ progress_pct) + saveDailyReport ghi progress_percent + thêm progress_percent vào TaskChatSync::FIELDS — sửa FE sẽ xoá giờ (saveRelatedData) — sai thì % hiển thị lệch như trước.
Ruling: I2 chọn phương án 2 — gói trung lập trong 1–1 khi chỉ 1 thành viên còn vai ⇒ thẻ "chờ tải" (moved:false, actions:null, không kèm dữ liệu việc), client tự gọi GET task-cards (TaskAccess) — giữ đúng design §3.5 người giao = người thao tác, phủ cả Chuyển người — sai thì thẻ trống ~250ms trước khi tải.
Ruling: I3 không thêm index (cần migration, ngoài phạm vi được phép) — flushDirect chỉ tìm trong hội thoại direct có thành viên ∈ {created_by, assignee hiện tại, assignee cũ getOriginal, approver, assigned_by} qua index chat_conv_members_emp_left_index — sai thì sót broadcast tới 1–1 của người ngoài các vai (đúng ra họ cũng không được xem).
Ruling: gộp minor rẻ vào fix wave: cancel gia hạn gọi touch; test giver ngoài nhóm ⇒ 1–1; comment test transfer; test biên 100/-1; app chữ "Nhiệm" thường.
Final fix wave: api 8928c2e..7b10c56, client 9457f80..88aa2bc, app ccc5fb2..7d46bda (agent DONE_WITH_CONCERNS; test DB có sẵn direct 13_50 làm test cũ đỏ ⇒ test chịu dữ liệu sẵn)
Final fix wave re-review: all addressed, 0 Critical/Important. Minor: lịch sử thêm dòng Tiến độ (%) khi lưu báo cáo ngày; người có TaskAccess không vai thấy thẻ đầy đủ realtime nhưng moved khi mở lại. GĐ43 DONE.
