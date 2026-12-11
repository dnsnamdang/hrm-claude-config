# Chat: Giải tán nhóm — xoá hẳn khi chưa có nhiệm vụ / vấn đề / cuộc họp (HRM issue #185 · ISS-202612-0083) — @cuong61n

Nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=185 — Đào Thị Thúy tạo 07/12 13:40, giao @cuong61n, hạn 08/12.
Nhánh: hrm-api / hrm-client `gop_db` (worktrees/gop_db-api, gop_db-client — chung đợt chưa commit với #134) · TPE_APP worktree `app-119`.

## Phase 0 — Chốt (11/12)
- [x] 11/12 User: "chỉ cho giải tán khi chưa có task, issue, meeting, tức những cái khoá ngoại đi kèm nhóm"
- [x] 11/12 Rà DB `local_hrm_erp`: bảng có `workspace_id` = tasks, issues, meetings (CHẶN) · chat_bug_report_settings (CHẶN thêm: nhóm đang nhận báo lỗi) · chat_conversations, workspace_members / leave_requests / member_requests / digest_logs (XOÁ). Không có khoá ngoại thật (information_schema rỗng). Chặn thêm nhóm gắn Dự án KH (`source_type`)
- [x] 11/12 Quyết định mặc định (đã báo user): chỉ Quản lý nhóm, nhóm mở hay đã đóng đều được; nhiệm vụ / vấn đề / cuộc họp đếm cả bản đã huỷ / đóng; không gửi chuông (nhóm đã mất, deep-link chết) — chỉ socket gỡ hội thoại + Log::info `[workspace.disband]`

## Phase 1 — BE (hrm-api)
- [x] 11/12 `WorkspaceDisbandService` (blockers + disband trong 1 transaction, khoá dòng nhóm, kiểm lại blockers): xoá tin + reactions / mentions / files(table=chat_messages) / terms / hides / links / pins / notes / polls (+options, votes) / reminders (+responses) / calls (+participants) / thành viên hội thoại / hội thoại / bảng workspace_* / nhóm; sau đó `ChatActivity conversation.updated removed_ids = mọi thành viên` (web store + app ChatRoomBloc đã có sẵn đường gỡ)
- [x] 11/12 Route `DELETE v1/assign/workspaces/{id}` middleware `manager`; `WorkspaceController::disband` (422 kèm lý do); `present()` trả `abilities.can_disband` + `disband_blockers` (chỉ Quản lý)
- [x] 11/12 Test `WorkspaceDisbandTest` 7/7 QUA (giải tán xoá sạch + socket · thành viên 403 · chặn 5 trường hợp: nhiệm vụ, vấn đề, cuộc họp, dự án KH, nhận báo lỗi)

## Phase 2 — FE web (hrm-client)
- [x] 11/12 `SettingsPanel.vue` khối "Giải tán nhóm" dưới "Đóng nhóm": được ⇒ nút đỏ + `$confirm` danger; bị chặn ⇒ ẩn nút, ghi lý do; không phải Quản lý ⇒ không có khối. `workspaceLeave.js` thêm `disbandWorkspace` (tách `spaceConversationId` / `dropWorkspace` dùng chung với Rời nhóm)
- [x] 11/12 E2E `e2e/tests/chat/disband-185.spec.ts` trên 3002/8003 QUA: nhóm 71 (12 nhiệm vụ, 12 vấn đề) chỉ hiện lý do · tạo nhóm [TEST-185] → thành viên Nguyễn Thị Cần không có khối + DELETE 403 · Quản lý giải tán → về /assign/messages, toast, GET nhóm 403/404 · thành viên tải lại không còn nhóm

## Phase 3 — App (TPE_APP)
- [x] 11/12 `ChatWorkspace.canDisband / disbandBlockers`, `ChatApiService.disbandWorkspace`, màn Cài đặt nhóm khối GIẢI TÁN NHÓM (DangerButton + showAppConfirm danger), `workspace_info_page` thoát nhóm như Rời nhóm khi đã giải tán; analyze sạch, `group_settings_test` 14/14 QUA (thêm 3 test #185), hot reload
- [x] 11/12 User báo màn đỏ "type 'Null' is not a subtype of type 'bool'" ở Cài đặt nhóm: do hot reload sau khi thêm trường `canDisband` (object nhóm cũ trong bộ nhớ không có trường mới) — không phải lỗi code; hot restart xong app chạy lại bình thường, log không còn lỗi
- [x] 11/12 Bấm thật trên simulator iPhone 15 (TK Trần Ngọc Duy, Quản lý nhóm thử `[TEST-APP] Thử 134-185-187` id 11325): Cài đặt nhóm thấy khối GIẢI TÁN NHÓM → hộp xác nhận → Hủy ⇒ không gọi API, nhóm còn · làm lại → Giải tán nhóm ⇒ `DELETE workspaces/11325` 200, về danh sách chat, nhóm biến mất; DB workspace / hội thoại / tin / link = 0. Không lỗi Flutter
- [ ] Chưa bấm trường hợp bị chặn trên app (đã thêm Duy làm Quản lý nhóm 71 để thử thì simulator bị đổi màn ngoài thao tác ⇒ dừng); đã có widget test + e2e web cho trường hợp này

## Còn lại
- [ ] Chờ user cho commit/push (BE + web `gop_db`, app `develop`)
- [ ] Deploy PROD bằng `~/build_tpe.sh` (route mới ⇒ script đã route:cache)
