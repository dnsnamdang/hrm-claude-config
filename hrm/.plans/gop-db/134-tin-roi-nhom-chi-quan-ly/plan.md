# Cài đặt nhóm: Thông báo thành viên rời nhóm chỉ Quản lý thấy (HRM issue #134 · ISS-202612-0032) — @cuong61n

Nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=134 — Đào Thị Thúy tạo 03/12 13:15, giao @cuong61n, hạn 04/12.
Nhánh: hrm-api / hrm-client `gop_db` (worktrees/gop_db-api, gop_db-client) · TPE_APP worktree `app-119` (tách từ develop).

## Phase 0 — Điều tra (11/12)
- [x] 11/12 PROD (chỉ đọc): 6 tin "X đã rời nhóm" gần nhất (08–10/12, nhóm 15 và 405 người) đều 0 dòng ẩn ⇒ cả nhóm thấy; chỉ "X xin rời nhóm" (#107) và "đề xuất thêm / xin vào bằng link" (#127) là chỉ Quản lý thấy
- [x] 11/12 Chốt (user chưa trả lời 2 câu ⇒ chọn mặc định, đã báo): áp cho MỌI tin rời nhóm (tự rời, được duyệt rời, nghỉ việc tự ra, bị mời ra 1 người / hàng loạt); công tắc mặc định TẮT (nhóm cũ không đổi); chỉ áp cho tin sinh ra sau khi bật

## Phase 1 — BE (hrm-api)
- [x] 11/12 Migration `2026_12_11_100001` thêm `workspaces.leave_notice_manager_only` (boolean, mặc định 0); đã chạy local
- [x] 11/12 `Workspace::SETTING_LABELS` + fillable/casts, `UpdateWorkspaceRequest`, `WorkspaceResource` ⇒ PUT lưu được, tin hệ thống "X đã bật/tắt “…”" tự sinh như các cài đặt #127
- [x] 11/12 `ManagerOnlyChatLine` (mới): ghi dòng không đổi tin cuối, ẩn với người không phải Quản lý (`chat_message_hides`), socket chỉ tới Quản lý; gom 2 bản chép giống hệt ở `WorkspaceLeaveRequestService` / `WorkspaceMemberRequestService` về đây
- [x] 11/12 `SyncWorkspaceChat`: nhóm bật cờ + action `member_removed` / `members_bulk op=remove` ⇒ dòng `meta.kind = member_left` (thêm vào `SILENT_KINDS`); đổi thành viên / vai trò ⇒ `syncLeaveNotices` ẩn dòng cũ với người mới vào / vừa thôi Quản lý
- [x] 11/12 Test `WorkspaceLeaveNoticeTest` 5/5 QUA (tắt = như cũ · bật tự rời · mời ra 1 người + hàng loạt · người vào sau không thấy · bật/tắt + thành viên 403); chạy lại WorkspaceLeaveTest 8/8, WorkspaceLeaveRequestTest 16/16, WorkspaceGroupSettingsTest 14/14 QUA

## Phase 2 — FE web (hrm-client)
- [x] 11/12 `SettingsPanel.vue` mục Hiển thị thêm dòng "Thông báo thành viên rời nhóm chỉ Quản lý thấy"; `WorkspaceView.vue` nhận cờ sau khi gạt
- [x] 11/12 E2E `e2e/tests/chat/leave-notice-134.spec.ts` trên 3002/8003 QUA: tạo nhóm [TEST-134] → bật công tắc (PUT 200, "Đang bật") → mời Chu Khương Duy ra → Quản lý thấy dòng, Nguyễn Thị Cần (API + khung chat) không thấy, tin cuối hội thoại vẫn là dòng "đã bật"

## Phase 3 — App (TPE_APP)
- [x] 11/12 `ChatGroupSettings` + màn Cài đặt nhóm mục HIỂN THỊ thêm "Tin rời nhóm chỉ Quản lý thấy"; analyze sạch, `group_settings_test` 11/11 QUA, hot reload
- [x] 11/12 Bấm thật trên simulator (TK Trần Ngọc Duy, Quản lý nhóm thử 11325): bật công tắc ⇒ `PUT workspaces/11325` 200, DB `leave_notice_manager_only=1`, vào lại vẫn bật; admin mời Nguyễn Thị Cần ra ⇒ tin `member_left`, thêm Bùi Hữu Hanh (28, thành viên) + Cần lại rồi mời Cần ra lần 2 ⇒ tin mới ẩn với 28, tin cũ tự ẩn với 25 + 28 (`chat_message_hides`); Duy (Quản lý) mở nhóm thấy đủ 2 tin "đã mời … ra khỏi nhóm", dòng xem trước danh sách không đổi sang tin rời nhóm (tin im lặng). Local không có socket đẩy về app ⇒ phải mở lại nhóm mới thấy tin mới
- [x] 11/12 Màn đỏ trùng khoá `chat_day_20261211` khi test: do em tự lùi `created_at` 1 tin về 01/12 nằm giữa các tin hôm nay (dữ liệu thử sai thứ tự, thực tế không xảy ra) — trả lại ngày, hot restart, hết lỗi

## Còn lại
- [ ] Chờ user cho commit/push (BE + web lên `gop_db`, app lên `develop` — tách commit khỏi #119)
- [ ] Deploy PROD: `~/build_tpe.sh` (có migration)
- Local còn 5 nhóm `[TEST-134] Rời nhóm chỉ QL …` do e2e tạo
