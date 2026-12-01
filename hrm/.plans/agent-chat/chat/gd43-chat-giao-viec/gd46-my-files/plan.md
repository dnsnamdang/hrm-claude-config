# GĐ46 — My Documents — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development hoặc superpowers:executing-plans. Checkbox `- [ ]`.
> ✅ 30/11 user cho phép "Làm — cả 3 repo" theo đúng Global Constraints (không migration/seeder/quyền, không commit/merge khi chưa báo; quota theo size client khai, đo S3 để đợt sau).

**Goal:** Mỗi người có hội thoại riêng "My Documents" (loại `self`) để tự lưu ghi chú/tệp/link, lưu tin từ hội thoại khác, và nhận
bản sao bản tin sáng · nhắc việc tự động · cơm nhanh BGĐ; hạn mức 1 GB/người.

**Spec:** `gd46-my-files/design.md` (§3 bảng quyết định đã chốt 30/11).

**Architecture:** Thêm `ChatConversation::TYPE_SELF`, khoá duy nhất bằng `direct_key = "self_{employees.id}"` (dùng lại unique
`chat_conversations_direct_key_unique` ⇒ **không migration**). `SelfConversationService` (getOrCreate, usage, assertQuota,
postNotice). Tin thông báo = `MessageService::system()` (type system, sender null ⇒ đã tự không push, có tính chưa đọc, đẩy hội
thoại lên đầu). Xoá trong `self` = xoá cứng tin + dòng `files` (KHÔNG xoá S3 — bản chuyển tiếp dùng chung `file_path`).

## Global Constraints

- Nhánh: hrm-api + hrm-client `gop_db-chat-my-documents` tách từ `origin/gop_db` (api 778ee03ba · client 53f2e48b8), worktree
  `websites/wt-my-documents/{hrm-api,hrm-client}` (vendor `cp -Rc`, symlink `.superpowers`). TPE_APP `feature/chat-my-documents`
  tách `origin/develop` (01ffab7), worktree `websites/wt-tpe-app-my-documents`. Merge khi user báo.
- Không bảng mới, không migration, không quyền mới (chat mở cho mọi người đăng nhập; quyền = thành viên hội thoại).
- Không bypass super admin; `ConversationAccess` giữ nguyên nguyên tắc thành viên.
- Hạn mức `config('chat.self_quota_bytes', 1073741824)`; dung lượng = SUM(`files.file_size`) của tin trong hội thoại `self`
  (bảng `files`, `table='chat_messages'`). `size` do client khai (giống luồng chat hiện nay) — giới hạn đã biết, ghi lại.
- Ghi tin thông báo vào My Documents bọc `try/catch` + `report()`: lỗi không được chặn chuông/push gốc.
- Nội dung tin thông báo theo `notification-convention` (dùng lại `NotificationMeta` đã dựng cho chuông) + `meta.notice`
  {source, url} để bấm mở đúng màn.
- FE V2Base*, popup xác nhận `$confirm`; app theo app-ui-convention, không sửa widget dùng chung.

## Phase A — BE (hrm-api)

- [x] A1 `ChatConversation`: `TYPE_SELF`, `isSelf()`; `SelfConversationService::forEmployee($empId)` (firstOrCreate theo
      `direct_key`, 1 thành viên, chống đua bằng bắt lỗi unique rồi đọc lại) · `usage($conv)` · `assertQuota($conv, $addBytes)`
      (ValidationException câu đã chốt) · `postNotice($empId, $text, $meta)`.
- [x] A2 `ConversationService`: `listMine` thêm `self` + gọi `forEmployee($me)` khi trang đầu; `present`/`detail`: `title =
      "My Documents"`, `is_self`, `quota {used, limit}` ở detail; tìm theo `q` khớp "My Documents"; `members` trả 1 người.
- [x] A3 Chặn hành vi không hợp: typing no-op, poll (PollService:39), @all (`mentionAllFlag`), gọi điện, sourceMessage — với `self`.
- [x] A4 `MessageService::send` + `forward`: nếu đích là `self` và có tệp ⇒ `assertQuota` trước transaction; `forward`: đích
      `self` hợp lệ (canSend true).
- [x] A5 Xoá cứng: `MessageService::deleteInSelf($message, $me)` (chủ hội thoại, mọi loại tin, không giới hạn thời gian; xoá
      pins/reactions/mentions/links/files dòng DB; cập nhật `last_message_*`), route `DELETE chat/messages/{id}`, socket
      `message.deleted` tới chính chủ. `hide`/`recall` trong `self` ⇒ trả lỗi hướng dẫn dùng Xoá.
- [x] A6 Tin thông báo: `WorkReminderService::sendRaw` (gồm bản tin sáng + tổng quá hạn thứ Hai + sắp đến hạn/quá hạn, cả
      người tắt nhắc) và `NotifyAgentQuickReceivers::send` gọi `postNotice` sau khi gửi chuông; đổi `employee_info_id` →
      `employees.id` bằng 1 query. NV nghỉ việc không nhận (theo luồng gốc).
- [x] A7 PHPUnit `Modules/Assign/Tests/Feature/Workspace/ChatSelfConversationTest.php` (+ nhánh trong test WorkReminder / rice):
      các ca ở design §4.

## Phase B — Web (hrm-client)

- [x] B1 Danh sách: `ConversationRow.vue` avatar/tên/biểu tượng My Documents, menu bỏ Rời; `ConversationList.vue` bộ lọc.
- [x] B2 `ChatPane.vue`: header (không gọi, không "đã xem"), `isSelf`; thanh dung lượng "Đã dùng X / 1 GB" (≥ 90% màu cảnh báo);
      đếm chưa đọc trong pane tính tin system của `self`.
- [x] B3 `ChatMessageItem.vue`: trong `self` bật menu cho cả tin system, "Xoá" (confirm) thay "Thu hồi"/"Xoá ở phía tôi";
      ngoài `self` thêm "Lưu vào My Documents" (gọi forward tới `self`); tin thông báo có liên kết mở màn gốc.
- [x] B4 `ForwardModal.vue`: My Documents đứng đầu; `store/chat.js` + `chatNotifier.js`: xử lý `message.deleted`, không toast/âm
      báo cho tin tự gửi.
- [x] B5 Composer: lỗi vượt hạn mức hiện như lỗi gửi hiện có.
- [x] B6 Playwright (đo DOM) + e2e `e2e/tests/chat-my-documents.spec.ts`: ca design §4 + tài khoản thứ 2 không thấy; chạy lại
      toàn bộ spec chat liên quan.

## Phase C — App (TPE_APP)

- [x] C1 `chat_models.dart` `isSelf`; `chat_room_bloc.dart:363` sửa `isDirect` để `self` không bị coi là 1–1 (other null).
- [x] C2 Danh sách + header + `chat_id_card` + banner: tên/biểu tượng My Documents, ẩn gọi/trạng thái.
- [x] C3 `message_actions_sheet.dart`: "Lưu vào My Documents"; trong `self`: Xoá mọi tin; `forward_sheet` My Documents đầu.
- [x] C4 Thanh dung lượng + lỗi vượt hạn mức; xử lý socket `message.deleted`.
- [x] C5 `flutter analyze` + kiểm trên máy ảo (phiên chính).

## Phase D — Bàn giao

- [ ] D1 Cập nhật README đợt + memory; báo user để merge / deploy (deploy không cần migration).

### Checkpoint — 30/11/2026
Vừa hoàn thành: chốt 6 câu design, khảo sát điểm chạm 3 repo (đã tự kiểm lại listMine / unreadCounts / system() / hide /
ánh xạ employee_info → employees 1–1 trên prod).
Đang làm dở: —
Bước tiếp theo: hỏi user cho phép code (phạm vi ở Global Constraints).
Blocked: chờ user "làm".

### Checkpoint — 30/11/2026 (code xong, chưa commit)
Vừa hoàn thành: A1–A7 (BE, PHPUnit ChatSelfConversationTest 15 · ChatSelfNoticeTest 7 · NotifyAgentQuickReceiversTest 5 + chat cũ OK), B1–B6 (web; e2e `HRM/e2e/tests/assign/chat-my-documents.spec.ts` 6/6; chat-toolbar-zalo cập nhật Z3/Z4 9/9; chat-xem-tep 11/11; chat-ban-tin-nhom 8/8), C1–C4 (app; analyze không thêm lỗi; test chat 1056 qua, 4 lỗi có sẵn trên develop). Review từng task + review toàn nhánh: không Critical/Important còn mở.
Đang làm dở: — (worktree `websites/wt-my-documents/{hrm-api,hrm-client}` nhánh `gop_db-chat-my-documents`, `websites/wt-tpe-app-my-documents` nhánh `feature/chat-my-documents`; thay đổi đã `git add` làm mốc, CHƯA commit)
Bước tiếp theo: C5 kiểm app trên máy ảo (cần user cho phép dùng máy ảo + tạm trỏ tpeLocal sang API :8085); ca e2e realtime cần socket :8895 (chưa chạy); commit/merge khi user báo.
Blocked: —
Ghi chú ngoài luồng: e2e chat-drawer N2 + chat-thong-bao-emoji E1 hỏng sẵn từ GĐ44 (ô soạn Quill, không còn textarea) — cần sửa spec riêng.

### Checkpoint — 30/11/2026 11:50 (kiểm app máy ảo xong)
Vừa hoàn thành: C5 — máy ảo "iPhone 18 Pro - Thuy" (FE6D…, user chọn), tpeLocal + `--dart-define=APP_API_BASE_URL=http://127.0.0.1:8085/api/`, TK namdangit (NV 13). 29 bước step.sh, 0 lỗi Flutter, mọi API 2xx: dòng danh sách (icon, chưa đọc 2) · "Lưu vào My Documents" từ 1–1 (toast) · Chia sẻ có My Documents đầu · khung self (header, ⓘ, không gọi, quota) · tin thông báo trái + "Mở" (nhắc việc → chi tiết nhiệm vụ #290; cơm không có Mở) · ⓘ → Thông tin hội thoại → Tệp thấy tệp vừa lưu · sheet tin thông báo (Sao chép/Nhắc việc/Xoá) · sheet tin tự gửi (Sửa/Xoá, không Thu hồi) · xoá tệp ⇒ 0 B · quota 972.8 MB cam · xoá ⇒ về 0 B · xoá tin thông báo. Dữ liệu ZZAPP đã dọn.
Chưa thử: Android; mất mạng; TK không quyền trên app (BE 403 đã có PHPUnit + e2e web W6); socket realtime (local không có :8895).
Ghi nhận: gửi/lưu tin vào My Documents ⇒ đánh dấu đã đọc cả tin thông báo trước đó (hành vi chung của chat khi mình gửi tin).

### Checkpoint — 30/11/2026 12:15 (thẻ tin thông báo — user yêu cầu "các thông báo cần có format cho dễ đọc")
User chọn "Thẻ có nhãn màu" + cho phép code 3 repo (không migration/commit).
- [x] BE `SelfConversationService::noticeMeta` lưu thêm prefix · action · title (push_title ưu tiên) · note · lines; `WorkReminderService::dailyPush` trả `notice_lines` (ĐỦ việc theo giờ, không vào chuông); `noticeText` dùng danh sách đủ. PHPUnit ChatSelfNoticeTest 9/9 (+2 ca meta thẻ, chuông không chứa notice_lines), ChatSelfConversationTest 15/15, NotifyAgentQuickReceiversTest 5/5.
- [x] Web `ChatMessageItem.vue` thẻ `cm-ntc` (nhãn + màu + icon phân hệ dùng `utils/notificationDisplay.notificationModule`), tin cũ không có meta.title ⇒ chữ thuần. e2e chat-my-documents 6/6 (W1 đo chip rgb(30,138,99), title ≥600, note #6b7280).
- [x] App `notice_bubble.dart` thẻ (dùng `NotificationModule` của màn Thông báo); test my_documents 9/9; analyze không thêm; máy ảo Thuy: 3 thẻ (bản tin · nhắc việc · cơm) hiện đúng, không lỗi Flutter.
Ghi chú: lệnh test gõ sai đường dẫn đã chạy toàn bộ PHPUnit trên db_gop_6_11 ~10 phút rồi bị dừng — đa số test dùng DatabaseTransactions; test không transaction có thể để lại dữ liệu thử ở DB local.

### Checkpoint — 30/11/2026 12:35 (ghim mặc định — user: "Mặc định ghim My Documents nằm sau Smart Agent", chọn bỏ ghim được)
- [x] BE `SelfConversationService::forEmployee` ghim lúc tạo; `ConversationService::listMine` self đầu khối ghim. PHPUnit ChatSelfConversationTest 16/16 (+ca ghim mặc định/đứng đầu/bỏ ghim không tự ghim lại), ChatSelfNoticeTest 9/9, ChatApiTest 15/15.
- [x] Web `store/chat.js` getter `pinned` đưa self lên đầu; e2e chat-my-documents 6/6 (W1 khẳng định dòng đầu khối ghim là My Documents).
- [x] App `chatPinnedOrder` (chat_list_bloc: tải trang đầu, nạp thêm, ghim) + test 3 ca; test chat app 1061 qua / 4 lỗi có sẵn trên develop. Máy ảo Thuy: đầu khối ghim · ghim hội thoại khác ⇒ đứng sau My Documents · bỏ ghim ⇒ về Gần đây · ghim lại ⇒ về đầu; 0 lỗi Flutter.
- DB local: đã ghim sẵn 3 My Documents có sẵn; trả lại ghim của hội thoại 4237.

### Checkpoint — 30/11/2026 chiều
Vừa hoàn thành: fix hạn mức theo dung lượng thật S3 (gop_db 0f7c29528); thẻ thông báo web — Mở Nhiệm vụ/Vấn đề bằng panel, loại khác tab mới, hiện đủ tên (gop_db api 81e7ec142 · client c31c8ce40). ĐÃ DEPLOY PROD TPE. e2e chat-my-documents 7/7 (thêm W7; W3 dùng tệp S3 thật).
Đang làm dở: —
Bước tiếp theo: build store app develop 686587c khi user báo.
Blocked:

### Checkpoint — 30/11/2026 wrap up
Vừa hoàn thành: GĐ46 ĐÃ DEPLOY PROD TPE (api 81e7ec142 · client c31c8ce40, Nothing to migrate, site 200). Commit: nhánh api fdb7eac64 / client 7f5595155 / app 3435e1a → gop_db b87a08e6b / c479fbceb, app develop 686587c; fix hạn mức 5fbd92d85 → gop_db 0f7c29528; Mở panel + tên đủ fa38b7abf / f9df36826 → gop_db 81e7ec142 / c31c8ce40. App: kiểm máy ảo — Mở nhiệm vụ đã là màn chi tiết đè lên chat, tên dài hiện đủ ⇒ user chốt giữ nguyên app. Đã xoá tin thử 26597/26598, tắt :8085 / :3085 / flutter run.
Đang làm dở: —
Bước tiếp theo: build app (TestFlight / CH Play) từ develop khi user báo. Ngoài luồng: e2e chat-drawer N2 + chat-thong-bao-emoji E1 hỏng sẵn từ GĐ44; CmcS3Helper ghi cứng khoá S3 trong code.
Blocked:
