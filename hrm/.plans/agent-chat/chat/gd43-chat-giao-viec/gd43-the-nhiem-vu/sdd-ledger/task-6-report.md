# Task 6 — App TPE: nút thao tác trên thẻ nhiệm vụ — BÁO CÁO

**Status: DONE_WITH_CONCERNS** (code + test xong; CHƯA chạy máy ảo — agent nền không được build / simulator, controller chạy theo mục 6).

Repo: `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-tpe-app-the-nhiem-vu` · nhánh `feature/chat-the-nhiem-vu` · base `0fecd05`
Commit: **`2fc6ef7` feat(chat-app): nút thao tác trên thẻ nhiệm vụ** (chưa push).

## 1. Đã làm

| File | Việc |
|---|---|
| `app/lib/ui/chat/model/chat_models.dart` | `ChatCard` thêm `status`, `actions` (`List<ChatTaskAction>?`), `hasActionsField` (BE có khoá `actions` hay không), `pendingExtension`; `actionsPending` (gói trung lập), `isGrey`, `keepViewerPartsFrom(old)` (giữ nút + gia hạn của người xem khi gói trung lập tới), `withoutActions()` (403). Class mới `ChatTaskAction` {key,label,requires,toStatus,extensionId} + `ChatPendingExtension`. fromJson viết tay, KHÔNG codegen. |
| `.../app_server/chat_api_service.dart` | `taskCard(taskId)` ⇒ `GET v1/assign/chat/task-cards/{id}` → `data.card`. Thêm method vào class `@LazySingleton` có sẵn ⇒ không cần `make gen`. |
| `app/lib/ui/chat/widget/task_card_actions.dart` (MỚI) | `TaskCardLook` (kiểu nút + icon theo key, sắp chính → phụ → nguy hiểm như web), `TaskCardActionRunner` (xác nhận / sheet nhập / gọi API / toast / xin tải lại), `taskCardDmy`. |
| `app/lib/ui/chat/widget/task_card.dart` | Tham số mới `onAction`. Dòng "Đề nghị gia hạn tới dd/MM/yyyy · lý do". Hàng nút (chỉ khi BE có khoá `actions` VÀ màn truyền `onAction`). |
| `app/lib/ui/chat/widget/message_bubble.dart` | Tham số `onTaskAction` chuyền xuống `TaskCard` (màn Ghim / Tìm không truyền ⇒ không nút). |
| `app/lib/ui/chat/room/chat_room_bloc.dart` | Event `ChatRoomRefreshTaskCard(taskId)` (gom theo `cardRefreshDebounce` 250ms) → `GET task-cards`, thay MỌI tin thẻ của nhiệm vụ (bỏ qua thẻ xám + thẻ BE cũ không khoá `actions`); 404 ⇒ thẻ "đã xoá", 403 ⇒ bỏ hết nút, lỗi mạng ⇒ giữ nguyên. `TaskUpdated` / `MessageUpdated` (`_replace`) / `MessageCreated` mang thẻ trung lập ⇒ giữ nút cũ + hẹn tải lại. |
| `app/lib/ui/chat/room/chat_room_page.dart` | Tạo `TaskCardActionRunner` (context của MÀN), truyền `onTaskAction`; đóng màn chi tiết nhiệm vụ / form Báo kết quả đầy đủ ⇒ tải lại thẻ. |

### Hành vi
- **BE cũ (không có khoá `actions`)**: thẻ y như trước — không hàng nút, chạm thẻ mở chi tiết; bloc không gọi `task-cards` (kể cả sau khi đóng chi tiết). Có test.
- **Bố cục nút** (thẻ ~256pt trong bong bóng): luôn có "Xem chi tiết". Tổng ≤ 2 nút ⇒ 1 hàng, nút chính ngoài cùng PHẢI (`[Xem chi tiết | Bắt đầu]`); ≥ 3 ⇒ `[Khác | nút chính]`, "Khác" mở `showActionMenuSheet` (phần còn lại theo thứ tự phụ → nguy hiểm đỏ → Xem chi tiết). `actions: []` / `null` ⇒ chỉ "Xem chi tiết". Mọi nút `PrimaryButton`/`SecondaryButton`/`DangerButton` có `icon:` tường minh (không sửa `appButtonIcon()`).
- **Gửi ngay**: start/resume/approve_result/approve_start ⇒ `PUT v1/assign/tasks/{id}` `{status: to_status, is_import_result: true}`; extension_approve ⇒ `POST tasks/extension-requests/{extension_id}/approve`. approve_result / approve_start / extension_approve hỏi `showAppConfirm` trước (câu như web, `acceptText` = nhãn nút).
- **Sheet nhập** (`showWorkEditSheet` — cùng khuôn sheet của màn chi tiết nhiệm vụ): result (ô "Kết quả" + nút "Mở đầy đủ" ⇒ `WorkTaskResultPage(id, initialStatus: to_status)`; payload `{is_import_result, status: to_status, result_text, progress_percent: 100}`; lỗi BE không gắn ô nào trên sheet ⇒ dòng đỏ + "Bấm "Mở đầy đủ" để nhập đủ thông tin."); reason (reject_result `{status: to_status, is_import_result, reject_reason}` · refuse `{action:'refuse', status_note}` · extension_reject `POST .../reject {reject_reason}`, nút đỏ); percent (điền sẵn % hiện tại, kiểm định dạng số nguyên 0–100, `POST tasks/daily-report/save` dòng hôm nay theo giờ máy; `success: 0` ⇒ câu BE `errors[0].error` dưới ô); extension (Hạn mới `showAppDatePicker` từ hôm nay + Lý do, báo đồng thời 2 ô thiếu; `POST tasks/{id}/extension-requests {new_due_date, reason}`); panel ⇒ mở `WorkTaskDetailPage`.
- Sau thao tác thành công: toast câu web ("Đã bắt đầu"…) + tải lại thẻ. Lỗi: toast/ô đỏ câu BE + tải lại thẻ. Không map trạng thái ở app (chỉ dùng `to_status`). Chống bấm lặp: nút trả Future tự quay + `_busy` theo task trong runner.

## 2. Test + kết quả

- Mới `app/test/ui/chat/task_card_actions_test.dart` (25 ca: parse model, vẽ nút theo người xem gồm BE cũ / [] / null / 1 nút / ≥3 nút + menu / icon / gia hạn / xám; runner: start, lỗi BE, xác nhận Duyệt KQ (Hủy không gọi API), Duyệt gia hạn, Trả lại (bắt buộc + payload), Từ chối nhận, Cập nhật % (định dạng + payload ngày hôm nay), success 0, Báo KQ, 422 + Mở đầy đủ, Xin gia hạn báo đồng thời, panel, bấm 2 lần ⇒ 1 request).
- Mới `app/test/ui/chat/task_card_refresh_test.dart` (6 ca bloc: TaskUpdated trung lập giữ nút rồi tải lại; BE cũ không gọi; MessageUpdated giữ nút; MessageCreated thẻ mới tải nút; 403/404/mạng; thẻ xám không tải + gom request + thay mọi thẻ).
- `fvm flutter test test/ui/chat` ⇒ **957 passed, 4 failed** — 4 ca hỏng là CÓ SẴN trên base `0fecd05` (đã chạy lại 2 file trên bản base giải nén từ `git archive` ⇒ cùng `+20 -4`): `chat_list_tabs_test` ("chạm Cá nhân → màn Đang phát triển…") và `workspace_info_test` x3 (CH-15 Quản lý…, nhóm Dự án KH…, ⋮ ⇒ onMemberMenu…). Không liên quan thẻ.
- `fvm dart analyze lib/ui/chat test/ui/chat .../chat_api_service.dart` ⇒ **11 issues, bằng base** (đo cả 2 bên; 11 cảnh báo `unused_local_variable` sẵn có trong test cũ). File mới / file sửa: 0 issue.

### TDD evidence
- RED: chép 2 file test sang bản base `0fecd05` (git archive vào scratchpad, `pub get --offline`), `fvm flutter test test/ui/chat/task_card_actions_test.dart test/ui/chat/task_card_refresh_test.dart` ⇒ biên dịch hỏng: `Error when reading 'lib/ui/chat/widget/task_card_actions.dart'`, `No named parameter with the name 'onAction'`, `The getter 'hasActionsField' / 'actions' / 'actionsPending' / 'status' isn't defined for the type 'ChatCard'`…
- Ghi chú trung thực: test viết song song với code (không phải trước từng dòng code); RED trên đây chứng minh test bắt đúng tính năng còn thiếu ở base.
- GREEN: `fvm flutter test test/ui/chat/task_card_actions_test.dart` ⇒ `+25: All tests passed!`; `task_card_refresh_test.dart` ⇒ `+6: All tests passed!`.
- Trong lúc chạy, test bắt 2 lỗi thật đã sửa: nút "Khác" trong `Row` bị lỗi layout (nút chung giãn vô hạn) ⇒ bọc `IntrinsicWidth` như sheet Nhiệm vụ.

### Môi trường
- Worktree chưa có `.dart_tool` ⇒ đã chạy `fvm flutter pub get --offline --enforce-lockfile` (không đổi `pubspec.lock`). Không chạy `make gen` / build / simulator. Chỉ `dart format --line-length 120` cho 3 file MỚI.

## 3. Self-review
- Thẻ BE cũ: không nút, không request — đã test cả 2 đường (TaskUpdated + yêu cầu tải lại tường minh).
- Ô nhập ở bottom sheet riêng (route riêng) ⇒ gói socket trung lập không thể đóng sheet / xoá chữ; bloc giữ nút cũ nên thẻ không chớp.
- Runner dùng context của màn (ổn định), không dùng context của thẻ (thẻ có thể bị dựng lại / cuộn mất).
- `_openTask` giờ hẹn tải lại thẻ sau khi đóng chi tiết — với thẻ BE cũ / không có thẻ của task đó thì bloc bỏ qua (không gọi API).
- `group_tasks_bloc.dart` KHÔNG sửa: bloc này không giữ `ChatCard` — `TaskUpdated` chỉ hẹn nạp lại danh sách (debounce), danh sách dùng thẻ riêng của tab Việc của nhóm (không có `actions`). Không có gì để "giữ nút cũ".

## 4. Concerns
1. **Thứ tự nút đáy sheet**: dùng lại `showWorkEditSheet` (khuôn sheet màn chi tiết nhiệm vụ: `[Mở đầy đủ | Gửi | ✕ Đóng]`, Đóng cuối phải — khớp yêu cầu controller "Huỷ last" và màn chi tiết nhiệm vụ). Skill `app-ui-convention` 1c ghi bottom sheet `[Hủy | nút chính]` — 2 nguồn lệch nhau, đã chọn đồng bộ với sheet Nhiệm vụ đang có (cùng thao tác, cùng khuôn). Nút đóng của sheet chữ "Đóng" (component có sẵn), không phải "Hủy".
2. **Người duyệt thấy `[Khác | Duyệt kết quả]`** — "Trả lại" nằm trong menu Khác (web hiện thẳng 3 nút). Chọn 1 hàng gọn trong tầm ngón cái vì thẻ chỉ ~256pt; nếu user muốn Trả lại hiện thẳng thì đổi luật `count <= 2` (≤ 2 hành động thì hiện cả 2, Xem chi tiết vào menu).
3. Hàng 3 nút đáy sheet Báo kết quả ở khổ 402 với font test (rộng hơn font thật) tràn 6.8px — test đã nới màn 600; **cần đo trên máy ảo** (font thật hẹp hơn, dự kiến vừa; `PrimaryButton` tự thu chữ).
4. Chưa chạy máy ảo (luật agent nền) — chưa kiểm bấm 2 lần thật, mất mạng, đổi tab rồi quay lại.

## 5. Không làm / ngoài phạm vi
- Không sửa widget dùng chung (`custom_view/`, `common_view/`, `base/`, `utils/`), không sửa `appButtonIcon()`.
- Không dời màn chi tiết nhiệm vụ sang tab Kết quả khi bấm "Mở đầy đủ" — mở thẳng `WorkTaskResultPage` (form Báo kết quả đầy đủ của app, tương đương TaskPanel form Báo kết quả của web) với `initialStatus = to_status`.

## 6. Controller cần thử trên máy ảo (flavor `tpeLocal`, skill `app-simulator-test`)

Chuẩn bị: hrm-api worktree GĐ43 (`wt-the-nhiem-vu/hrm-api`, có route `chat/task-cards`) chạy ở :8000 cho tpeLocal (hoặc trỏ flavor sang cổng worktree); socket chạy để có realtime. Tài khoản chính **namdangit@gmail.com** (user 13). Cần thêm 1 tài khoản người giao / người duyệt khác (vd NV 24 như e2e web T5) để thấy nút của vai kia.

1. **Người làm, việc Chờ bắt đầu** (thẻ trong nhóm hoặc 1–1 với người giao): mở hội thoại ⇒ thẻ có `[Xem chi tiết | Bắt đầu]` (hoặc `[Khác | Bắt đầu]` nếu có Từ chối nhận / Xin gia hạn). Bấm **Bắt đầu** ⇒ nút quay, toast "Đã bắt đầu", thẻ đổi "Đang thực hiện", nút thành `[Khác | Báo kết quả]`. **Bấm 2 lần thật nhanh** ⇒ chỉ 1 lần đổi (xem lịch sử nhiệm vụ).
2. **Đang thực hiện**: Khác ⇒ menu có "Cập nhật %", "Xin gia hạn", "Xem chi tiết". Cập nhật % ⇒ sheet điền sẵn %, nhập 120 ⇒ đỏ "Nhập số nguyên từ 0 đến 100."; nhập 75 ⇒ Lưu ⇒ thẻ 75%. Đo bàn phím ảo (⇧⌘K) không che nút Lưu.
3. **Báo kết quả**: sheet ⇒ đo hàng nút `[Mở đầy đủ | Gửi | Đóng]` ở khổ máy (không tràn / chữ không bị thu quá nhỏ). Gửi trống ⇒ "Bắt buộc phải nhập". Nhiệm vụ có yêu cầu giờ thực tế / tệp ⇒ BE 422 ⇒ dòng đỏ + gợi ý "Mở đầy đủ"; bấm ⇒ mở form Báo kết quả đầy đủ, nộp xong quay về ⇒ thẻ tự tải lại.
4. **Xin gia hạn**: chọn ngày + lý do ⇒ Gửi ⇒ thẻ hiện dòng cam "Đề nghị gia hạn tới …". Đăng nhập người giao (máy ảo thứ 2 hoặc web) ⇒ thẻ có `[Khác | Duyệt gia hạn]`; Duyệt ⇒ hộp xác nhận "Đổi hạn nhiệm vụ … thành dd/MM/yyyy?" (Hủy cuối phải); Từ chối gia hạn (trong Khác) ⇒ sheet lý do đỏ.
5. **Người duyệt, việc Chờ duyệt KQ**: `[Khác | Duyệt kết quả]`; Duyệt ⇒ hộp xác nhận ⇒ Hoàn thành. Trả lại (trong Khác) ⇒ lý do ⇒ thẻ về trạng thái Từ chối KQ.
6. **Người không có bước nào** (thành viên khác của nhóm): thẻ chỉ có "Xem chi tiết".
7. **Realtime**: máy A mở thẻ, máy B (hoặc web) đổi trạng thái ⇒ thẻ A đổi + nút A tự tải lại đúng vai A, KHÔNG chớp mất nút giữa chừng. Đang mở sheet nhập trên A mà B thả cảm xúc / ghim tin thẻ ⇒ sheet A không đóng, chữ còn.
8. **Mất mạng**: tắt mạng máy ảo ⇒ bấm Bắt đầu ⇒ toast "Mất kết nối mạng…", thẻ giữ nguyên; bật lại ⇒ bấm được.
9. **Đổi tab rồi quay lại** (Việc của nhóm / tab khác của app rồi về hội thoại) ⇒ thẻ vẫn có nút đúng; mở Xem chi tiết rồi Back ⇒ thẻ tải lại (đổi trạng thái trong màn chi tiết thì thẻ cập nhật).
10. **Chuyển người / Phân công** (người giao, việc đơn vị) ⇒ mở màn chi tiết nhiệm vụ.
11. **BE cũ**: trỏ app vào hrm-api KHÔNG có GĐ43 (vd :8000 nhánh gop_db hiện tại) ⇒ thẻ hiện như cũ, không nút, chạm mở chi tiết, không có request `task-cards` (xem log API).
12. Màn Ghim / Tìm trong hội thoại: thẻ không có nút (chỉ dữ liệu).

---

# Fix round 1 — commit `ccc5fb2` fix(chat-app): sheet thẻ theo quy ước nút đáy + không tràn màn hẹp

**Status: DONE** (vẫn chưa chạy máy ảo — mục 6 ở trên còn nguyên, xem phần đổi bên dưới).

## Đã sửa
1. **Đáy sheet `[Hủy | nút chính]`** (theo app-ui-convention 1c, controller chốt): bỏ `showWorkEditSheet`, dựng sheet riêng `TaskCardSheet` trong `lib/ui/chat/widget/task_card_actions.dart` (từ component chung `SecondaryButton` / `PrimaryButton` / `DangerButton`, mọi nút có icon). Đáy chỉ 2 nút, rộng bằng nhau: "Hủy" (✕) bên trái, nút chính (Gửi / Lưu / Trả lại / Từ chối…) ngoài cùng phải. `showWorkEditSheet` và các màn Nhiệm vụ đang dùng nó KHÔNG đổi; không sửa `common_view/`, `custom_view/`, `base/`, `utils/`.
2. **"Mở đầy đủ"** chuyển thành liên kết trong thân sheet Báo kết quả (icon ↗ + "Mở đầy đủ (kèm tệp, giờ thực tế)", màu phân hệ, dưới ô Kết quả, ngay trên dòng lỗi chung). Lỗi 422 không gắn ô vẫn kèm gợi ý "Bấm "Mở đầy đủ"…".
3. **Không tràn màn hẹp**: bỏ nới màn 600 toàn cục (mặc định lại 402×874). Thêm nhóm test "Sheet nhập — màn hẹp" chạy 360×640 và 375×667 cho 5 sheet (result, refuse, extension_reject, progress, extend): mở sheet ⇒ `takeException()` null (không RenderFlex overflow), đáy có đúng `[Hủy | <nút chính>]`, Hủy nằm trái, cùng hàng, cả 2 trọn trong màn, mỗi nút có icon; bấm nút chính khi trống (hiện lỗi ô) vẫn không tràn; Hủy đóng sheet.
   - RED thật: lần chạy đầu ca 360/375 · result hỏng "A RenderFlex overflowed by 104 pixels" — liên kết "Mở đầy đủ" không xuống dòng ⇒ bọc `Flexible` ⇒ xanh.
4. **Thiếu dữ liệu**: `extension_approve` / `extension_reject` không có `extension_id`, hoặc nút cần `to_status` (gửi ngay, `result`, `reject_result`) mà thiếu ⇒ mở màn chi tiết nhiệm vụ, không gọi API (không còn `/extension-requests/null/...`, không `WorkTaskResultPage(initialStatus: null)`). Có test.
5. **Câu xác nhận** nêu mã + tên + hệ quả: "Nhiệm vụ NV-5 - Gửi báo giá bản 2 sẽ được duyệt kết quả và chuyển sang Hoàn thành." · "… được duyệt triển khai, người làm sẽ bắt đầu thực hiện." · "Hạn của Nhiệm vụ … sẽ đổi thành 05/12/2026. Người làm sẽ nhận thông báo." (tiêu đề "Duyệt kết quả?" …, `acceptText` = nhãn nút).

## Kết quả
- `fvm flutter test test/ui/chat/task_card_actions_test.dart test/ui/chat/task_card_refresh_test.dart` ⇒ `+42: All tests passed!` (36 + 6).
- `fvm flutter test test/ui/chat` ⇒ 968 qua, 4 hỏng = đúng 4 ca có sẵn trên base (chat_list_tabs_test x1, workspace_info_test x3).
- `fvm dart analyze lib/ui/chat test/ui/chat chat_api_service.dart` ⇒ 11 issues = base (không thêm).
- Chỉ format 2 file mới của Task 6 (`--line-length 120`). Không make gen / build / simulator.

## Mục 6 (thử máy ảo) — phần đổi
- Bước 3: đáy sheet Báo kết quả giờ là `[Hủy | Gửi]`; "Mở đầy đủ" là liên kết dưới ô Kết quả. Đo trên máy hẹp (iPhone SE 375 / Android 360) khi bàn phím ảo mở: đáy không bị che, không tràn.
- Bước 4–5: hộp xác nhận nêu "Nhiệm vụ <mã> - <tên> …".
- Concern 1 và 3 của lượt trước đã xử lý; concern 2 (Trả lại nằm trong menu Khác với người duyệt) giữ nguyên, chờ user nếu muốn đổi.
