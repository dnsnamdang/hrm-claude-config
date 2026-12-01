# GĐ38 — Chức danh trong chat (web + app) + bấm đầu hội thoại 1–1 mở hồ sơ

User yêu cầu 21/11/2026. **ĐÃ PUSH 21/11** (user thử web + iPhone OK): api origin/gop_db `68dd7d619` · client
origin/gop_db `30497ca79` · app origin/develop `5418ee5`. **ĐÃ DEPLOY TPE 21/11** (build_tpe EXIT 0, prod api `68dd7d619` · client `30497ca79`, không migration chờ, site 200; kéo theo
api `6ff3be35c` YCCH của người khác, user đồng ý). App: develop `5418ee5` + GĐ37 `6f881ea`, chưa vào tpe / build store.

- api + client: worktree `wt-nhom-trao-doi`, nhánh `gop_db-chat-chuc-danh` (tách origin/gop_db: api 6ff3be35c · client 4261eba7a)
- app: worktree `websites/wt-tpe-app-chuc-danh`, nhánh `feature/chat-chuc-danh` (tách origin/develop 1bfd5c1) — tách hẳn
  nhánh `fix/chat-ban-phim-giat` (GĐ37)
- Không migration, không ghi DB (trừ dữ liệu e2e tự dọn).

## Chốt với user

- Danh sách liên hệ, hội thoại 1–1: họ tên + dòng riêng **"Chức danh (Mã phòng)"** dưới họ tên. Bản đầu ghép cùng dòng
  "Tên - Chức danh (Mã phòng)" thì bị cột hẹp cắt mất, nên user bảo đẩy xuống dưới.
- Nhóm chat: tên người gửi đầu cụm **"Tên - Chức danh (Mã phòng)"**, giữ nhãn Quản lý. **Tin của chính mình không hiện**
  vì tin mình không có tên, trước đó còn trơ " - Nhân viên phần mềm (CTV_NV)". Khoảng trắng 2 bên dấu "-" phải đều: trong
  flex, dấu cách đầu bị nuốt nên dùng `white-space: pre`.
- Chức danh = `titles` qua `employee_infos.employee_role_id`, theo quy ước HRM. Mọi chỗ "Chức vụ" trong chat (popup hồ sơ,
  Danh bạ, gợi ý @, sheet hồ sơ app) đổi sang chức danh. Khoá API cũ `work_position_name` giữ lại, trả cùng giá trị
  chức danh, để app đã cài hiện đúng mà không cần cập nhật.
- Web: bấm ảnh / tên đầu hội thoại 1–1 thì mở popup thông tin cá nhân (GĐ14). App vốn đã mở được trang thông tin.
- Giữ nguyên: cột "Chức vụ ở màn manager" (MembersPanel, nhóm dự án KH) là **vai trò dự án**, không phải chức vụ nhân sự.
  Hạn mức Agent theo chức vụ không phải chỗ hiển thị.

## Task

- [x] API: `EmployeeProfiles` join `titles as emp_title` → `title_name`; `ChatPresenter::person` trả `title_name`;
      `ChatProfileService` + `DirectoryService` bỏ `working_positions`, `work_position_name` = chức danh
- [x] PHPUnit: sửa ChatProfileTest + ChatApiTest (danh bạ), thêm `test_nguoi_1_1_va_nguoi_gui_kem_chuc_danh`
- [x] Web: `personTitleSuffix` / `personTitleLine` (utils/chat/chatFormat.js); ConversationRow dòng `.cr__role`;
      ChatMessageItem `.cm__name-sub` (bỏ với tin mình); ChatPane bấm ảnh / tên → `openChatProfile`; ChatProfileModal chức danh
- [x] App: `ChatPerson.titleName` / `titleSuffix` / `titleLine`; conversation_row dòng riêng; message_bubble tên người gửi;
      mention_suggest, directory_page, profile_sheet dùng chức danh; test `chat_title_suffix_test.dart` (10 ca)
- [x] e2e `HRM/e2e/tests/assign/chat-chuc-danh.spec.ts` CD1–CD5 (đo DOM: dòng riêng, màu xám 12.5px, khoảng trắng 2 bên
      "-", tin mình không có chức danh, popup) — 5/5
- [x] Chạy đủ bộ e2e chat `tests/assign/chat-*` với socket :8895 (21/11): 69 đạt · 4 bỏ qua (thiếu env riêng) · 1 đỏ N7
      `chat-drawer` (BE đã đọc mà trang không gọi /read — lúc đó có client NV 13 khác nối socket); chạy lại riêng
      `chat-drawer` 10/10 đạt. Socket đã tắt.
- [x] App: thử trên iPhone thật (bản release tpeLocal → API LAN :8080) — user OK 21/11
- [x] Commit + push fast-forward lên gop_db (api, client) / develop (app) — 21/11

## Ngoài luồng (có sẵn trước đợt này, CHƯA sửa)

- PHPUnit `WorkspaceTaskListTest::test_start_approval_matches_detail_when_assignee_company_inactive` đỏ trên origin/gop_db
  6ff3be35c (danh sách bước chuyển có thêm trạng thái 1). Đã chạy đối chiếu ở worktree tạm.
- ~~e2e `chat-giao-dien.spec.ts` G1 đỏ~~ — KHÔNG phải lỗi: G1 cần socket :8895. Bật socket thì đạt (21/11). Lúc tắt socket,
  client gốc 4261eba7a cũng đỏ y hệt.

### Checkpoint — 21/11/2026
Vừa hoàn thành: 2 góp ý (dòng riêng dưới tên; tin mình không có chức danh) + khoảng trắng dấu "-"; PHPUnit Workspace
322 (1 đỏ có sẵn), app 705/705, e2e chức danh 5/5.
Đang làm dở: —
Bước tiếp theo: gộp develop → tpe + build store 114 khi user báo.
Blocked: —
