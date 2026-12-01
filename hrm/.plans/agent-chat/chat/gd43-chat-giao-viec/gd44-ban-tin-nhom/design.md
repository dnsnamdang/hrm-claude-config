# GĐ44 — Bản tin tiến độ gửi vào nhóm — THIẾT KẾ

> 28/11/2026 · tổng đợt: `../README.md` · làm sau GĐ43.
> Ký hiệu: **[U]** user chốt · **[Đ]** Claude đề xuất, user đã xem tóm tắt và không sửa · **[B]** người làm tự quyết.

## 1. Mục đích

Cả nhóm thấy mỗi ngày việc nào trễ hạn, đến hạn, đang chờ duyệt — không phải mở tab Nhiệm vụ. Khi cần nhận xét sâu,
người trong nhóm nhờ Agent phân tích.

**Không làm:** bản tin cho chat 1–1; thay bản tin cá nhân 7:30 "Việc của tôi"; Agent tự viết bản tin hằng ngày.

**Thất bại nếu:** nhóm đông bị làm phiền (push/chưa đọc); số liệu bản tin lệch tab Nhiệm vụ; Agent lộ việc người bấm
không được xem.

## 2. Hiện trạng

- Bản tin cá nhân: `assign:send-work-digest` 07:30 hằng ngày (`WorkReminderService::sendDigests`), push riêng từng
  người + tổng quá hạn sáng thứ Hai. GĐ44 KHÔNG đụng.
- Nhóm trao đổi: `workspaces.enabled_tabs` (bật tab Nhiệm vụ / Vấn đề / Meeting), `status` (đóng/mở).
- Tab Nhiệm vụ của nhóm: `GET workspaces/{id}/tasks` (WorkspaceTaskController) — **nguồn đối chiếu số liệu**.
- Agent: có hạn mức theo người, nhúng trong Tin nhắn (`?agent=1&ac=`, `AgentWorkspace`).

## 3. Cách làm: **[U] Lai** — mẫu cố định hằng ngày + nút "Agent phân tích" theo yêu cầu

## 4. Bật / tắt và lịch

- **[Đ]** Mặc định **tắt**; Quản lý nhóm bật ở ⚙ Cấu hình nhóm. Chỉ cho nhóm đã bật tab Nhiệm vụ và đang mở.
- **[Đ]** Bản tin sáng **07:45**, **thứ 2 – thứ 7**, chỉ gửi khi có ít nhất 1 dòng nội dung.
- **[Đ]** Tổng kết tuần **thứ 6 17:00**: số việc xong trong tuần, % đúng hạn, số việc còn trễ.
- **[Đ]** Quản lý nhóm đổi được giờ bản tin sáng và tắt riêng tổng kết tuần.
- Lưu cấu hình **[B]**: cột mới trên `workspaces` hoặc bảng cấu hình riêng (cần migration ⇒ hỏi user trước khi chạy).
- Lệnh lịch: 1 command chạy mỗi 5–15 phút, gửi cho nhóm đến giờ và chưa gửi trong ngày (chống gửi lặp, chạy lại an
  toàn) **[B]**. Tôn trọng timezone `Asia/Ho_Chi_Minh` như các lệnh sẵn có.

## 5. Nội dung (mẫu cố định)

```
📋 Tiến độ nhóm — Thứ 3, 01/12
Trễ hạn (3): NV-1184 Khảo sát xưởng B2 · Hùng · trễ 2 ngày …
Đến hạn hôm nay (5): …
Chờ duyệt (2): …
[Xem tab Nhiệm vụ]   [Agent phân tích]
```

- 3 nhóm: **Trễ hạn** · **Đến hạn hôm nay** · **Chờ duyệt** (chờ duyệt kết quả + chờ duyệt triển khai + gia hạn chờ
  duyệt). Định nghĩa "trễ hạn" / trạng thái loại trừ (Xong, Huỷ, Nháp) **phải khớp tab Nhiệm vụ của nhóm** [B: đọc
  điều kiện lọc của WorkspaceTaskController/màn gốc trước khi viết plan — memory "Đếm phiếu chờ theo điều kiện màn gốc"].
- **[Đ]** Mỗi nhóm tối đa 5 dòng, phần còn lại "và n việc khác".
- **[Đ]** Thêm **Vấn đề** đang mở quá hạn nếu nhóm bật tab Vấn đề.
- Mỗi dòng bấm mở TaskPanel / IssuePanel.
- Số liệu **chụp tại thời điểm gửi** (lưu trong `meta` của tin) để bản tin cũ không đổi khi xem lại **[Đ]**.
- **[Đ]** Đăng dạng **tin hệ thống** (loại riêng, vd `digest`): không push, không tính chưa đọc, không đẩy hội thoại lên đầu.

## 6. Nút "Agent phân tích"

- Ai trong nhóm cũng bấm được.
- Agent nhận **đúng số liệu của bản tin đó** (từ `meta`) + được tra thêm nhiệm vụ trong phạm vi **người bấm có quyền
  xem** **[Đ]**.
- Trả lời **riêng người bấm** trong khung Agent (mở Agent với ngữ cảnh bản tin), **không** đăng vào nhóm **[Đ]**.
- Tính vào **hạn mức Agent của người bấm**; hết hạn mức ⇒ báo như luồng Agent hiện có.

## 7. Nền tảng

Web + app TPE: hiển thị tin bản tin, mở panel từ dòng, nút Agent phân tích, màn cấu hình nhóm.

## 8. Kiểm thử (định hướng)

- PHPUnit: số liệu khớp API tab Nhiệm vụ trên cùng dữ liệu; không gửi khi tắt / nhóm đóng / không có nội dung;
  không gửi lặp; không push, không tính chưa đọc.
- Command `--at=` giả lập thời điểm như `send-work-digest`.
- e2e: quản lý nhóm bật được, thành viên thường không thấy cấu hình; bấm Agent phân tích không lộ việc ngoài quyền.

## 9. Soát trước plan (28/11) — điểm đã chốt bằng đọc code

- Tab Nhiệm vụ của nhóm cho **mọi thành viên thấy cùng danh sách** (chỉ ẩn nháp người khác —
  `WorkspaceTaskListService` ~330) ⇒ bản tin hiện cho cả nhóm không lộ thêm gì.
- Tab không có sẵn nhóm "Đến hạn hôm nay"; nhóm theo hạn của tab: Quá hạn > Chờ duyệt (chỉ REVIEW) > 7 ngày tới…
  (~383). **[Claude chốt]** "Đến hạn hôm nay" = hạn = hôm nay, chưa xong/huỷ/nháp; việc vừa quá hạn vừa chờ duyệt chỉ
  nằm ở **Trễ hạn** (khớp tab). "Nộp trước hạn không tính quá hạn" như tab.
- **Tin hệ thống đang bị tính chưa đọc** (`ConversationService` đếm không lọc loại, ~468–495) ⇒ phải loại tin bản tin
  ra khỏi hàm đếm.
- **[Claude chốt] % đúng hạn tuần** = trong các việc **có hạn** được xong (DONE) trong tuần, tỷ lệ việc **nộp kết quả
  (`submitted_at`) không muộn hơn hạn**; việc không hạn không tính. Mốc nộp khớp tab.
- **[Claude chốt] Tương thích app cũ**: tin bản tin lưu `type=system` + `meta.kind=digest` (không thêm loại mới) để
  app 2.4.0 vẫn hiện được dòng chữ; app mới đọc `meta` để vẽ đầy đủ.
- App có sẵn Agent (`lib/ui/agent/*`) ⇒ nút "Agent phân tích" làm được trên app.
