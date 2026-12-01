# GĐ43 — Thẻ nhiệm vụ có nút thao tác trong chat — THIẾT KẾ

> 28/11/2026 · tổng đợt: `../README.md` · mô phỏng tham khảo (bấm thử): https://claude.ai/artifact/SnKZ6mU9GAsgTaJkFyeQhq
> Ký hiệu: **[U]** user chốt · **[Đ]** Claude đề xuất, user đã xem bản tóm tắt và không sửa · **[B]** để người làm tự quyết.

## 1. Mục đích

Người làm và người giao xử lý nhiệm vụ ngay trên thẻ trong chat (nhận/bắt đầu, báo kết quả, cập nhật %, gia hạn,
duyệt) thay cho: bấm thẻ → mở TaskPanel → sửa → Lưu.

**Không làm:** sửa nội dung nhiệm vụ trên thẻ (tên, mô tả, hạn, người làm…), checklist, đính kèm tệp trên thẻ —
vẫn ở TaskPanel. Không thay TaskPanel.

**Thất bại nếu:** thẻ hiện nút mà BE từ chối (lệch quyền); chat 1–1 bị ngập thẻ làm mất tin trao đổi; push bị gấp đôi.

## 2. Hiện trạng (origin/gop_db 28/11)

- Thẻ nhiệm vụ trong chat chỉ sinh khi **tạo nhiệm vụ từ tin** — `MessageService::postTaskCard()` (gọi ở
  `TaskService.php:530`), tin `type=card`, `attachable_type=task`, trả lời tin gốc.
- Hiển thị: BE `ChatPresenter::taskCard()`; web `components/chat/TaskCard.vue` (chỉ có `@click → open`); app
  `lib/ui/chat/widget/task_card.dart`.
- Realtime: `Task::updated` ⇒ `task.updated` (GĐ25) ⇒ thẻ trong tin + panel tự đổi.
- Tin trạng thái gọn trong nhóm: `Task::WORKSPACE_ANNOUNCE_STATUSES` (GĐ23/32).
- Logic bước có sẵn trong `Task`:
  - `quickAction()`: Bắt đầu (TODO→IN_PROGRESS) · Làm tiếp (PAUSED/REJECTED→IN_PROGRESS) · Báo kết quả
    (IN_PROGRESS→REVIEW nếu có `approver_id`, không thì DONE) · Duyệt kết quả (REVIEW→DONE) · Duyệt triển khai
    (PENDING_APPROVAL→TODO, quyền `assign.trien_khai_task.approve` + phòng quản lý).
  - `nextActions()`: send · assign · reassign · transfer · recall · refuse (có `requires`: assignee / reason).
  - Gia hạn: `canRequestExtension()`, `canDecideExtension()`; route `POST tasks/{task}/extension-requests`,
    `POST tasks/extension-requests/{id}/approve|reject|cancel`.
  - Tiến độ: `displayProgressPct()` = `progress_pct` (log báo cáo định kỳ) hoặc `progress_percent` (lúc nộp KQ).
- Task có cột `workspace_id` (nhiệm vụ thuộc nhóm trao đổi).

## 3. Thẻ xuất hiện ở đâu

1. **[U]** Nhiệm vụ có `workspace_id` (thuộc nhóm trao đổi) ⇒ thẻ gửi vào **hội thoại của nhóm**.
2. **[U]** Không thuộc nhóm ⇒ thẻ gửi vào **chat 1–1 người giao ↔ người làm** (tạo hội thoại direct nếu chưa có).
   Giao hàng loạt ⇒ mỗi người làm 1 thẻ trong 1–1 của mình.
3. Thẻ tạo từ tin giữ nguyên chỗ cũ (trả lời tin gốc), chỉ thêm nút. Nhiệm vụ đã có thẻ từ tin thì KHÔNG gửi thêm thẻ
   theo quy tắc 1–2 **[Đ]**.
4. **[Đ]** Người giao = người làm (tự giao) ⇒ không gửi thẻ.
5. **Thời điểm gửi [Đ]:** khi nhiệm vụ **có người làm mới** — tạo mới có người làm, bước `assign`, `reassign`,
   `transfer`, đổi `assignee_id` trực tiếp. Nhiệm vụ Nháp / Chờ phân công chưa có người làm ⇒ chưa gửi. Người
   "giao" = người thực hiện thao tác đó (đứng tên người gửi thẻ).
6. **Người giao không phải thành viên nhóm** (nhóm có `allow_outside_assignee`) **[B]**: gửi vào 1–1 thay cho nhóm,
   hoặc gửi vào nhóm đứng tên hệ thống — chọn cách không phải nới quyền gửi của nhóm.
7. **[Đ]** Thẻ tự gửi **không bắn push chat** (nhiệm vụ đã có thông báo/push riêng qua `notifyAssigneeChanged`),
   nhưng **tính là tin chưa đọc** và đưa hội thoại lên đầu.
8. Việc tạo từ quy tắc lặp (`TaskRecurringRule`) **[B]**: áp như tạo mới, người giao = người tạo quy tắc.

## 4. Nút trên thẻ

Nút **theo người xem**, BE tính và trả trong dữ liệu thẻ (`actions: [{key, label, requires, style}]`), FE chỉ vẽ.
BE vẫn kiểm quyền khi bấm (gọi lại đúng API/ hàm sẵn có, không đường tắt).

| Nút | Ai thấy | Nguồn | Khi bấm |
|---|---|---|---|
| Bắt đầu / Làm tiếp | người làm | `quickAction()` start/resume | đổi trạng thái ngay |
| Báo kết quả | người làm | `quickAction()` result | **[U] ô ghi chú ngắn trên thẻ** + Gửi; nút "Mở đầy đủ" ⇒ TaskPanel phần nhập KQ (kèm tệp) |
| Duyệt kết quả / Trả lại | người duyệt | `quickAction()` approve + luồng từ chối KQ sẵn có | Trả lại cần lý do (ô nhập trên thẻ) |
| Duyệt triển khai | người có quyền | `quickAction()` approve_start | đổi trạng thái ngay |
| Từ chối nhận | người làm (việc đơn vị) | `nextActions()` refuse, `requires=reason` | ô lý do trên thẻ |
| Chuyển người / Phân công / Đổi người | theo `nextActions()` | `requires=assignee` | **[Đ]** mở TaskPanel (chọn người cần danh sách đầy đủ) |
| Cập nhật % **[U]** | người làm, trạng thái Đang làm | ghi/cập nhật dòng báo cáo HÔM NAY (xem §10.B) | chọn 0–100% (tổng) |
| Xin gia hạn **[Đ]** | `canRequestExtension()` | API gia hạn sẵn có | ngày mới + lý do trên thẻ |
| Duyệt / Từ chối gia hạn **[Đ]** | `canDecideExtension()` | API approve/reject | 1 bấm (từ chối cần lý do) |
| Xem chi tiết | mọi người xem được thẻ | — | mở TaskPanel như hiện tại |

- Người không có bước nào ⇒ chỉ thấy **Xem chi tiết**.
- Tối đa 3 nút chính hiện thẳng + "⋯" cho phần còn lại **[B]** (app: nút theo memory "Nút mobile: tầm ngón cái").
- "Báo kết quả" nhanh chỉ gửi `result_text`; các ràng buộc bắt buộc khác của luồng nộp KQ (giờ thực tế, tệp bắt
  buộc theo cấu hình…) mà BE yêu cầu ⇒ BE trả lỗi rõ và FE gợi ý "Mở đầy đủ" **[B: kiểm luồng nộp KQ hiện có trước
  khi viết plan]**.

## 5. Sau khi bấm

- Thẻ đổi tại chỗ qua `task.updated` (GĐ25) cho mọi người đang xem; người bấm thấy ngay từ response.
- Tin trạng thái GĐ23/32 trong nhóm giữ nguyên. Ở chat 1–1 **[Đ]** không thêm tin trạng thái (thẻ tự đổi là đủ).
- Lỗi quyền / sai trạng thái (người khác vừa đổi) ⇒ toast lỗi BE + tải lại thẻ.

## 6. Nền tảng

Web (`TaskCard.vue`, ngăn trượt + màn Tin nhắn) và app TPE (`task_card.dart`) cùng một hợp đồng dữ liệu `actions`.

## 7. Kiểm thử (định hướng cho plan)

- PHPUnit: dữ liệu thẻ trả đúng `actions` theo vai (người làm / người duyệt / người giao / người ngoài); gửi thẻ đúng
  nơi (nhóm / 1–1 / không gửi khi tự giao / không gửi trùng khi đã có thẻ từ tin); push chat không bắn cho thẻ tự gửi.
- e2e web: cả có quyền và không quyền (memory "Always test permission cases"), tài khoản namdangit.
- App: test widget thẻ + chạy máy ảo.

## 8. Để người làm quyết [B]

Mục 3.6, 3.8, bố cục nút 4 (3 nút + ⋯), cách gọi API (dùng lại endpoint sẵn có hay thêm 1 endpoint `cards/{msg}/action`
mỏng gọi vào service cũ — ưu tiên dùng lại).

## 9. Soát trước plan (28/11) — điểm đã chốt bằng đọc code (origin/gop_db, đã tự kiểm lại)

- **Thẻ ở chat 1–1 hiện thành `moved` nếu không sửa**: `ChatPresenter` chỉ coi thẻ hợp lệ khi hội thoại thuộc đúng
  nhóm của nhiệm vụ (`$inGroup`, ~dòng 136 + 319). Phải cho phép thẻ ở hội thoại direct.
- **Realtime `task.updated` chỉ phát vào hội thoại nhóm** (`TaskChatSync`, gói `card` chung cho mọi người nhận) ⇒ không
  nhét được `actions` theo người xem vào gói này. Cách làm: gói realtime chỉ báo "thẻ đổi", FE gọi lại API lấy `actions`
  của mình (hoặc BE phát riêng từng người) **[B]**; phải phát thêm vào các hội thoại direct có thẻ của nhiệm vụ.
- **Tạo đề nghị gia hạn không đổi cột nào của `tasks`** ⇒ không bắn `task.updated`; phải phát riêng để thẻ hiện
  "Duyệt gia hạn".
- **Duyệt gia hạn thuộc `created_by`** (`Task::canDecideExtension`), Duyệt kết quả thuộc `approver_id` — có thể không
  phải người giao.
- **Tiến độ**: `saveDailyReport` coi % mỗi ngày là phần làm thêm (tổng các ngày ≤ 100), nhưng nơi hiển thị lấy % ngày
  mới nhất (nghĩa cộng dồn); 1 dòng/ngày theo `report_date`, cột `hours` dùng cho báo cáo hiệu suất ⇒ xem câu hỏi user.
- **App 2.4.0 hiện tại** nhận biết tin `system · card · poll · call` (`chat_models.dart`).

## 10. Quyết định sau soát (user 28/11)

### A. Thẻ gửi cho ai — **[U] phương án 1**
- **Mỗi người làm luôn có thẻ của mình**:
  - người làm ở trong nhóm của nhiệm vụ ⇒ thẻ trong nhóm;
  - người làm không vào được hội thoại nhóm (nhóm cho giao người ngoài, việc giao về đơn vị) ⇒ thẻ qua **1–1 với
    người giao**;
  - giao nhiều người từ 1 tin: thẻ "và n người khác" giữ như cũ cho bản đầu; **mỗi người làm còn lại nhận thẻ của
    mình** (trong nhóm nếu là thành viên — [B: gộp hay rời, ưu tiên không ngập nhóm] — không thì 1–1). Thay quy tắc
    3.3 "không gửi thêm".
- **Người duyệt kết quả (`approver_id`) và người tạo (duyệt gia hạn) KHÔNG nhận thẻ riêng**: thấy nút nếu ở chung
  hội thoại có thẻ; không thì duyệt qua thông báo + TaskPanel như hiện nay.

### B. "Cập nhật %" — **[U] sửa luôn lỗi báo cáo ngày trong đợt này**
- **Nghiệp vụ đúng (user chốt): % mỗi ngày = TIẾN ĐỘ TỔNG (cộng dồn) tới ngày đó**, không phải phần làm thêm.
- Sửa (phạm vi đã dò trên origin/gop_db):
  - BE `TaskService::saveDailyReport` (~2041–2052): bỏ kiểm "tổng các ngày ≤ 100", thay bằng mỗi lần 0–100.
  - BE `formatDailyReportTask` (~2154): `total_progress_pct` = % của ngày báo cáo **mới nhất**, không `sum`.
  - FE `pages/assign/tasks/daily-report.vue` (~288–300): bỏ kiểm cộng dồn + câu lỗi "Tổng tiến độ vượt 100%".
  - Nơi hiển thị (`displayProgressPct`, ghi `progress_pct` của task theo ngày mới nhất) đã đúng nghĩa cộng dồn ⇒ giữ.
  - `assign:calculate-progress` (tiến độ giải pháp/hạng mục) không đọc log ngày ⇒ không đụng.
- Đây là **sửa hàm dùng chung** (báo cáo ngày) ⇒ đã được user cho phép về nội dung; vẫn hỏi "làm" trước khi code.
- Dữ liệu cũ: không chuyển đổi (log cũ có thể đang là phần làm thêm; màn hiển thị vốn đã đọc ngày mới nhất) **[Claude chốt]**.
- **Nút "Cập nhật %" trên thẻ: GIỮ**. Ghi/ cập nhật dòng báo cáo **hôm nay** qua cùng service; nếu hôm nay đã có dòng
  thì **giữ nguyên `hours` + ghi chú cũ**, chỉ đổi %. Cho phép giảm % (đánh giá lại) **[Claude chốt]**.

## 11. Quyết định user chốt sau khi code xong (28/11)

- **[U] Thẻ hiện cả nút "Gửi" và "Thu hồi"** (lấy từ `nextActions()` send / recall, như TaskPanel) — thay ruling cũ "không hiện send/recall".
- **[U] App hiện thẳng nút như web** (không gom "Trả lại" vào menu Khác khi người duyệt có [Duyệt kết quả | Trả lại]).
- **[U] Việc con:** cha có N việc con cùng nhóm ⇒ N thẻ — chấp nhận.
- **[U] % tiến độ KHÔNG được nhập thấp hơn lần báo cáo trước** (giữ luật TaskPanel) — thay ruling "cho phép giảm" ở §10.B; áp cho nút Cập nhật % trên thẻ và màn Báo cáo ngày (BE chặn, FE báo dưới ô). Vẫn là tiến độ TỔNG, 0–100.
- **[U] Báo kết quả rồi bị trả lại:** % giữ nguyên 100.
