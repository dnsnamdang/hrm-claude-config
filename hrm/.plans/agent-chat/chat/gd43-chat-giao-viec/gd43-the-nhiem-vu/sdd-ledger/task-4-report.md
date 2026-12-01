# Task 4 report
- TaskChatSync: schedule() chung; touch(Task) mới; flush() không còn return khi việc không thuộc nhóm; flushDirect() truy vấn 1 lần hội thoại direct có thẻ (chat_messages task/card/chưa thu hồi) + 1 lần thành viên (left_at null), phát task.updated với thẻ trung lập.
- ChatPresenter::taskCardForDirect(Task, ChatConversation) mới, dùng directCardVisible(viewer 0) ⇒ cả hai người còn vai mới là thẻ, ngược lại moved. Payload actions/pending_extension = null.
- TaskExtensionService::request / reject gọi TaskChatSync::touch.
- Test: +4 ca trong TaskChatRealtimeTest (direct, moved, extension request+reject, payload no actions). Cả 4 file ca chạy xanh; Feature/Workspace 507 tests 7 failures (baseline); Feature/Task 107 OK.
- Ghi chú: viết code trước test nên không có bước RED chạy thật (thử RED bằng sed bị lỗi BSD sed, code giữ nguyên).

## Fix round 1 (commit fix(chat): realtime thẻ 1–1 dựng hồ sơ một lần)
- ChatPresenter: taskCardForDirect thay bằng taskCardsForDirect(Task, Collection $convs): [convId => card]; EmployeeProfiles::of + Carbon::now dựng 1 lần, mỗi hội thoại chỉ khác directCardVisible(viewer 0).
- TaskChatSync::flush: flushDirect nằm trong try/catch riêng (nhánh nhóm lỗi không chặn 1–1); flushDirect gọi taskCardsForDirect 1 lần.
- Tests mới (TaskChatRealtimeTest, 10 ca): test_direct_broadcast_query_count_does_not_grow_with_conversations (1 vs 5 hội thoại, có warm-up), test_recalled_card_message_is_not_broadcast.
- RED (code cũ, test mới): "Số truy vấn không được tăng theo số hội thoại 1–1 (5 vs 9)", Failures: 1. GREEN: OK (10 tests, 43 assertions).
- Lệnh: phpunit TaskChatRealtimeTest / ChatTaskCardActionsTest (14 OK) / TaskCardAutoPostTest (9 OK) / ChatRealtimeTest (4 OK).
- Cả Feature/Workspace: 509 tests, 7 failures, đúng 7 tên baseline (ChatCallQueryTest x2, ChatCallStartTest x4, WorkspaceTaskListTest::test_start_approval_matches_detail_when_assignee_company_inactive). Log đầy đủ: .superpowers/sdd/plan-gd43-the-nhiem-vu/task-4-workspace-suite.txt
