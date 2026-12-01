# GĐ47 — Plan: gợi ý `#` Nhiệm vụ + Vấn đề (web + app)

> Chốt 30/11/2026: phương án đầy đủ (cột `search_text` bỏ dấu) · làm cả app · Vấn đề đã kết thúc vẫn gợi ý, xếp cuối · mockup chốt (`mockup.html`).
> Nền: api `origin/gop_db` 81e7ec142 · client `origin/gop_db` c31c8ce40 · app `develop` 26c465d.
> 30/11 user cho phép code (chọn 1: BE → web → app). Đổi khi code: KHÔNG migration (collation đã bỏ dấu — xem design.md mục 2). App tách từ origin/develop 1091f6a (develop local chậm 7 commit).

## Phạm vi đề xuất

| Repo | Nhánh (tách mới) | Ghi chú |
|---|---|---|
| hrm-api | `gop_db-chat-goi-y-hashtag` từ `origin/gop_db` 81e7ec142 — worktree `websites/wt-goi-y-hashtag/hrm-api` | không migration |
| hrm-client | `gop_db-chat-goi-y-hashtag` từ `origin/gop_db` c31c8ce40 — worktree `websites/wt-goi-y-hashtag/hrm-client` | |
| TPE_APP | `feature/chat-goi-y-hashtag` từ `origin/develop` 1091f6a — worktree `websites/wt-goi-y-hashtag/tpe-app` | |

## BE — hrm-api

- [~] ~~B1. `App\Support\SearchText`: `fold()` (bỏ dấu, đ→d, chữ thường, gộp khoảng trắng) + `tokens()` (tách từ, bỏ trùng, tối đa 6 từ, mỗi từ ≤ 30 ký tự).
- [~] ~~B2. Migration `2026_12_01_000001_add_search_text_to_tasks_and_issues_table`: thêm `search_text VARCHAR(1000) NULL` vào `tasks` và `issues`.
      Không index (LIKE `%…%` không dùng được index; truy vấn đã bị giới hạn theo nhóm bằng `scopeTasks` / `scopeIssues`).
- [~] ~~B3. Trait `HasSearchText` gắn vào `Task` + `Issue`: hook `saving`, chỉ tính lại khi đổi mã / tên / người làm / người giao.
      Nội dung = phần số riêng của mã (task: sau dấu `.` cuối; issue: `202611-0031`) + mã đầy đủ + tên + tên người làm + tên người giao.
      (Đã grep: không có chỗ `->update([...])` hàng loạt đổi tên / người trên tasks / issues ngoài migration cũ + test.)
- [~] ~~B4. Lệnh `assign:search-text-backfill` (chunk 500, chạy lại được nhiều lần) — điền cho dữ liệu cũ.
- B1–B4 BỎ (không cần cột search_text — xem design.md mục 2).
- [x] B5. `WorkspaceMentionSuggestService` + route `GET workspaces/{id}/mentions/suggest?q=&type=all|task|issue`
      (cùng middleware thành viên nhóm như `tasks/suggest`). Tách từ ⇒ mỗi từ `search_text LIKE %từ%` (AND). Xếp hạng bằng CASE:
      trùng mã > mã bắt đầu bằng > tên bắt đầu bằng > việc của tôi > việc dở > `updated_at`. ≤ 6/loại + `more`. Loại tắt tab ⇒ không truy vấn.
      Giữ nguyên `tasks/suggest` cũ cho app bản cũ.
- [x] B6. `MessageService::resolveTaskCard` → `resolveCard`: nhận `type: 'issue'`, kiểm tab Vấn đề bật + `scopeIssues`; ghi `attachable_type = issue`.
      Presenter / IssueCard đã có từ GĐ35. Kiểm lại socket + thông báo của tin thẻ vấn đề.
- [x] B7. PHPUnit (`WorkspaceMentionSuggestTest` 12 ca xanh): nhiều từ không thứ tự · không dấu (cả đ) · theo người · "tpe" không khớp tiền tố mã · xếp hạng · tab tắt · (nhóm GP / TKT dùng nguyên scopeTasks/scopeIssues đã có test riêng, không viết thêm) ·
      không phải thành viên ⇒ 403 · gửi thẻ vấn đề (đúng / tab tắt 422 / vấn đề nhóm khác 422) · hook `saving` cập nhật `search_text`.

## FE — hrm-client

- [x] F1. `components/chat/MentionSuggest.vue` (thay `TaskMentionSuggest`): chip, 2 nhóm, tô khớp, "Còn N …", rỗng có gợi ý, phím ↑↓ / Enter / Tab / Esc.
- [x] F2. `ChatComposer.vue`: regex `#` cho phép dấu cách (2 dấu cách liền ⇒ đóng), tiền tố `#nv ` / `#vd `, thẻ Vấn đề trên ô nhập,
      payload `card.type`, tooltip / dòng nhắc theo tab đang bật; cha (`ChatPane` / `WorkspaceView`) truyền thêm cờ tab Vấn đề.
- [x] F3. e2e: cập nhật spec gợi ý `#` cũ + thêm ca Vấn đề / nhiều từ / không dấu / tab tắt; chạy lại TOÀN BỘ bộ chat; đo DOM bằng Playwright.

## App — TPE_APP

- [x] A1. `ChatApiService.mentionSuggest()` + model kết quả 2 nhóm.
- [x] A2. `ui/chat/room/widget/task_suggest.dart` → gợi ý chung (chip, nhóm, tô khớp) theo khuôn sheet hiện có.
- [x] A3. `chat_room_page.dart`: `#` cho dấu cách, chip thẻ Vấn đề trên ô soạn, gửi `type: 'issue'`, mục "Chèn nhiệm vụ / vấn đề" ở sheet Gửi kèm.
- [x] A4. Test + `flutter analyze`; chạy máy ảo (phiên chính) kiểm.

## Deploy (sau khi user báo)

- Không migration. App bản cũ vẫn dùng `tasks/suggest` (giữ nguyên, thêm trường `assigner`), không vỡ.

### Checkpoint — 30/11/2026 20:00
Vừa hoàn thành: BE + web + app code xong (CHƯA commit, cả 3 worktree `websites/wt-goi-y-hashtag/{hrm-api,hrm-client,tpe-app}`).
- BE: `WorkspaceMentionSuggestService` + `WorkspaceMentionController` + route `mentions/suggest`; `MessageService::resolveCard` nhận thẻ `issue`;
  `WorkspaceTaskListService::presentSuggest` (dùng chung, thêm `assigner`); dòng gợi ý có `is_mine` + `assignee_is_me`.
  PHPUnit `WorkspaceMentionSuggestTest` 12/12 · bộ Workspace chạy từng file: 4 file đỏ (ChatCallQuery 2 · ChatCallStart 3 ·
  WorkspaceOutsideAssignee 5 · WorkspaceTaskList 1) — ĐÃ đối chiếu worktree origin/gop_db gốc: đỏ y hệt ⇒ có từ trước (dữ liệu DB local).
  Sửa 1 ca do mình: WorkspaceTaskListTest khoá cứng danh sách khoá dòng gợi ý cũ ⇒ thêm `assigner`.
- Web: `MentionSuggest.vue` (thay TaskMentionSuggest — đã xoá), `utils/chat/mentionSearch.js`, `ChatComposer` (prop `issueWorkspaceId`, thẻ có `type`),
  `ChatPane` truyền cờ tab Vấn đề + chữ gợi ý ô soạn. e2e mới `e2e/tests/assign/chat-goi-y-hashtag.spec.ts` 6/6; gd2-polish 7/7;
  workspace-tasks 10/11 + chat-core ca "GĐ2 #" qua hết phần `#` (đỏ ở phần sau: hover tin cuối, vai trò Xem — chưa đối chiếu gốc).
  Spec cũ lỗi thời đã sửa: `toHaveValue` trên ô soạn Quill (chat-core, gd2-polish, workspace-tasks), placeholder ⇒ `data-placeholder` của `.cre`,
  stub `tasks/suggest` ⇒ `mentions/suggest`. 30/11 (user ok): workspace-tasks ca 2 + ca 9 đổi `ws-panel-chat` ⇒ `ws-back-chat` ⇒ CẢ BỘ 12/12 xanh. Còn `ws-panel-chat` lỗi thời ở chat-core.spec.ts:253 và chat-giao-dien.spec.ts:181 (chưa sửa).
- App: agent nền code + phiên chính thử máy ảo iPhone 18 Pro (tpeLocal): gõ #, chip, nhiều từ không dấu, chọn vấn đề, gửi ⇒ thẻ vấn đề OK.
  Sửa sau khi đo máy ảo: dòng gợi ý 3 tầng (tên · [badge + hạn · người] · mã nhỏ) vì mã dài đẩy mất người/hạn; badge không còn maxWidth;
  chữ ô soạn khi bật 2 tab = "@ tên · # nhiệm vụ / vấn đề" (bản dài bị cắt). flutter test 118 xanh, analyze sạch.
Đang làm dở: —
Bước tiếp theo: user thử (web :3000 + máy ảo đang chạy, nhóm "[thử app] Gợi ý # GĐ47" id 6385 trên db_gop_6_11) ⇒ user báo merge/commit.
Blocked:

### Checkpoint — 30/11/2026 (push)
Vừa hoàn thành: ĐÃ PUSH (user cho phép, CHƯA deploy): api origin/gop_db `b086f01e0` (rebase trên 306365472) · client origin/gop_db
`4e8ce474e` · app origin/develop `bfaa9b6` (chưa merge `tpe`, chưa build store). Không migration.
Bước tiếp theo: deploy prod TPE khi user báo (skill deploy-hrm; prod lúc push: api 306365472 · client c31c8ce40, không migration chờ);
app: merge develop → tpe + build HRM TPE khi user báo.
Blocked:

### Checkpoint — 30/11/2026 (wrap up)
Vừa hoàn thành: dọn local — xoá nhóm thử 6385 trên db_gop_6_11, tắt :3000/:8000/flutter run của phiên, gỡ 3 worktree + 3 nhánh tạm.
Kiểm deploy khi user báo "đã deploy xong": prod TPE api `306365472` · client `c31c8ce40` (CHƯA có b086f01e0 / 4e8ce474e);
dev hrm_crm api `778ee03ba` · client `53f2e48b8` (cũng chưa). Site prod 200.
Đang làm dở: —
Bước tiếp theo: xác nhận với user deploy ở đâu ⇒ deploy prod TPE (skill deploy-hrm, không migration) · app merge develop → tpe + build HRM TPE.
Blocked: chờ user xác nhận deploy.

### Checkpoint — 30/11/2026 (deploy)
Vừa hoàn thành: ĐÃ DEPLOY PROD TPE (`build_tpe.sh` EXIT 0): api `b086f01e0` · client `4e8ce474e`, không migration chờ, site 200,
`GET /api/v1/assign/workspaces/{id}/mentions/suggest` = 401 khi thiếu token (route có), bundle client chứa `mentions/suggest`.
Log có WARNING favicon.ico "Module parse failed" — cảnh báo cũ, không liên quan.
Bước tiếp theo: app — merge develop (bfaa9b6) → tpe + build HRM TPE khi user báo. Dev hrm_crm chưa kéo.
Blocked:
