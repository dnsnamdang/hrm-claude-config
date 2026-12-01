# GĐ47 — Gợi ý `#` trong chat nhóm: tìm thông minh + thêm Vấn đề

> Phụ trách: @namdangit · Mở 30/11/2026 · Trạng thái: **MOCKUP ĐÃ CHỐT 30/11** · plan xong (`plan.md`) · chưa code.

## Vấn đề hiện tại (đọc code 30/11)

- `TaskMentionSuggest.vue` → `GET workspaces/{id}/tasks/suggest` (`WorkspaceTaskListService::suggest`): 1 câu `LIKE '%cụm%'` trên mã / tên, ≤ 10 dòng, việc dở trước.
  ⇒ nhiều từ phải liền + đúng thứ tự; không tìm theo người; không xếp theo độ khớp; ô `#` dừng ở dấu cách (regex `#([^\s#]{0,30})`);
  gõ không dấu tuỳ collation (chưa kiểm), `đ`/`d` gần chắc không khớp.
- Vấn đề: thẻ `ATTACH_ISSUE` + `IssueCard.vue` + tab `issues` + `WorkspaceIssueListService::scopeIssues` đã có (GĐ34–35),
  nhưng ô soạn chưa có chỗ chọn, `MessageService::resolveTaskCard` chỉ nhận `type: 'task'`.

## Phương án đã chọn (user 30/11: "phương án tối ưu, không chọn pa nhanh")

1. **Một ô `#` chung** 2 nhóm Nhiệm vụ / Vấn đề; chip Tất cả · Nhiệm vụ · Vấn đề; tiền tố `#nv` / `#vd`; Tab đổi loại.
   Nhóm tắt tab nào thì ẩn loại đó (chỉ tab Nhiệm vụ ⇒ giữ khuôn cũ).
2. **Tìm theo từ** (AND, không cần thứ tự) trên mã · tên · người làm · người giao · người tạo; **không dấu** (cả đ→d).
   ⚠️ **ĐỔI 30/11 khi code: KHÔNG làm cột `search_text` / migration / backfill.** Đã kiểm db_gop_6_11: `tasks.title/code`,
   `issues.title/issue_code` dùng `utf8mb4_unicode_ci` — đã bỏ qua dấu thanh + hoa thường ("ke toan" LIKE "Kế toán" = 1),
   chỉ "đ" ≠ "d". ⇒ REPLACE(đ/Đ→d) ngay trong câu (cùng cách `App\Support\AccentInsensitiveSearch`), tên người qua
   EXISTS employees ⨝ employee_infos theo khoá chính. Kết quả như phương án cột, không lệch khi NV đổi tên, không phải chạy gì lúc deploy.
   Không dùng được index — chấp nhận vì luôn lọc hẹp trong 1 nhóm (`scopeTasks`/`scopeIssues`, local tối đa 40 việc/nhóm).
3. **Mã**: chỉ so phần số riêng (00412, 202611-0031) hoặc mã đầy đủ — không so tiền tố chung `TPE.TASK.NB.26`
   (gõ "tpe" sẽ khớp mọi việc của công ty).
4. **Xếp hạng**: trùng mã > mã bắt đầu bằng > tên bắt đầu bằng > khớp đủ từ > việc của tôi > việc dở > mới cập nhật. ≤ 6 dòng/loại + "Còn N …".
5. **1 API** `GET workspaces/{id}/mentions/suggest?q=&type=all|task|issue` ⇒ `{tasks, issues, more}`; debounce 300ms + huỷ request cũ.
6. **Gửi thẻ Vấn đề**: `card: {type:'issue', id}`; mở rộng `resolveTaskCard` → `resolveCard`, kiểm `scopeIssues` + tab Vấn đề bật.

Quyết định UI chi tiết (U1–U8) + quy tắc tìm: comment đầu `mockup.html`.

## Còn mở (hỏi trước khi viết plan code)

- ~~L1~~ Chốt: làm cả app cùng đợt.
- ~~L2~~ Chốt: vẫn gợi ý, xếp cuối.
- ~~L3~~ Đã rõ qua code: dùng nguyên `WorkspaceIssueListService::scopeIssues` (nhóm thường theo `workspace_id`, nhóm GP theo
  `solution_id`, nhóm TKT không có Vấn đề) ⇒ gợi ý `#` và tab Vấn đề luôn cùng một phạm vi.
