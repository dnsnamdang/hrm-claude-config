# GĐ48 — Khoá tự rời nhóm + Xin rời nhóm + nghỉ việc tự ra nhóm (HRM issue #107 + #109) — @cuong61n

Nguồn: issue 107 (ISS-202612-0005, Đào Thị Thúy 01/12: "cài đặt trong nhóm để thành viên không được chủ động rời nhóm
khi vẫn đang làm việc tại công ty") + issue 109 (ISS-202612-0007, Ngô Thị Lý 01/12: "nghỉ việc rồi mà trong nhóm vẫn có").
Nền: GĐ33 Rời nhóm (`../gd33-roi-nhom/design.md`, đã deploy 17/11). Nhánh gop_db.

## Quyết định đã chốt (user 02/12/2026)
- Cài đặt mới của nhóm: **"Không cho thành viên tự rời nhóm"** — mặc định TẮT cho mọi nhóm (cũ + mới), chỉ Quản lý gạt.
- Áp cho vai trò **Thành viên + Xem**. Quản lý vẫn tự rời như GĐ33 (giữ luật còn ≥ 1 Quản lý), vẫn "Mời ra" người khác như cũ.
- Bật cài đặt ⇒ nút vẫn hiện nhưng đổi thành **"Xin rời nhóm"**: gửi yêu cầu ⇒ báo chuông/push cho mọi Quản lý + **1 dòng
  hệ thống trong nhóm** (khuôn dòng mờ 1 dòng như "Vấn đề ISS-… đã được … cập nhật từ: A → B"), **chỉ Quản lý thấy**,
  có thao tác Duyệt / Từ chối. **1 Quản lý xử lý là xong** (dòng đổi sang kết quả, người khác không bấm được nữa).
- Còn nhiệm vụ chưa xong của nhóm (khác Nháp / Hoàn thành / Huỷ) ⇒ **chặn NGAY lúc bấm Xin rời** (chưa gửi yêu cầu), người xin
  **tự xử lý**: việc Chờ bắt đầu tự "Chuyển việc"; việc Đang thực hiện / Tạm dừng / Chờ duyệt kết quả làm xong hoặc nhờ người tạo
  huỷ. Quản lý nhóm KHÔNG chuyển hộ, không đổi quyền nhiệm vụ (user chốt 02/12 — đã nêu: hiện chỉ người tạo / người phân công / chính
  người làm đổi được người làm, việc đã triển khai 4–9 không ai đổi được). Có việc mới giao sau khi gửi ⇒ Duyệt vẫn bị chặn.
- "Khi vẫn đang làm việc tại công ty" = issue 109: **nghỉ việc (hồ sơ `employee_infos.status` 1 → 0) ⇒ tự động ra khỏi mọi
  nhóm**, làm cùng đợt + dọn 1 lần người đã nghỉ còn sót trong nhóm trên prod.

## Luật chi tiết (Claude đề xuất — user xem khi duyệt design)
- Xin rời: popup xác nhận chung `$confirm` (không bắt nhập lý do). Mỗi người chỉ có 1 yêu cầu đang chờ / nhóm; đang chờ ⇒ nút
  thành "Huỷ yêu cầu rời nhóm" (người xin tự huỷ được, dòng của Quản lý đổi thành "đã huỷ").
- Duyệt ⇒ gọi lại `WorkspaceMemberService::remove()` (tin "X đã rời nhóm" có sẵn, hội thoại biến mất ở máy người rời) + báo
  người xin. Từ chối ⇒ báo người xin (kèm người từ chối). Quản lý tắt cài đặt khi còn yêu cầu chờ ⇒ yêu cầu giữ nguyên, vẫn duyệt được.
- Người xin bị Mời ra / nghỉ việc / nhóm bị xoá trước khi duyệt ⇒ yêu cầu tự đóng, dòng hệ thống đổi "không còn hiệu lực".
- Nhóm gắn Dự án KH: giữ như GĐ33 (chưa hỗ trợ tự rời ⇒ không có nút Xin rời).
- Nghỉ việc tự ra nhóm (user chốt 02/12): CHỈ status = 0 (tạm đình chỉ status 3 giữ nguyên). Còn việc dở vẫn ra nhóm; việc giữ
  tên người cũ; tin hệ thống "X đã nghỉ việc, tự rời nhóm — còn n nhiệm vụ, m vấn đề chưa xong, Quản lý / người tạo việc cần giao
  lại" + thông báo `[NHOMTD] Chờ xử lý` cho Quản lý nhóm + người tạo việc (không đổi quyền nhiệm vụ). Quản lý cuối nghỉ ⇒ vẫn ra,
  job nâng Quản lý chạy ngay. Dữ liệu cũ: migration dọn 1 lần IM LẶNG (không tin, không thông báo) chạy khi build prod.
- Trung tâm phê duyệt: đăng ký loại "Xin rời nhóm" (người duyệt = Quản lý nhóm) theo skill approval-center-register.

## Kỹ thuật (tóm tắt — spec đầy đủ viết khi lên plan)
- DB: `workspaces.lock_self_leave` boolean default 0; bảng mới `workspace_leave_requests` (workspace_id, employee_id, status
  0 chờ / 1 duyệt / 2 từ chối / 3 huỷ / 4 hết hiệu lực, message_id dòng hệ thống, handled_by, handled_at, audit).
- Dòng hệ thống chỉ Quản lý thấy: tin `system` meta `leave_request_id`; lọc ở BE (danh sách tin + socket chỉ gửi Quản lý,
  hội thoại gần nhất không lấy tin này làm "tin cuối" của người không phải Quản lý). Đổi vai trò ⇒ thấy/mất theo vai trò hiện tại.
- API: `POST workspaces/{id}/leave` (khoá ⇒ 422 gợi ý dùng xin rời) · `POST workspaces/{id}/leave-requests` · `DELETE …/leave-requests/{rid}`
  (huỷ) · `POST …/leave-requests/{rid}/approve|reject` (Quản lý). `abilities`: `can_leave`, `can_request_leave`, `pending_leave_request_id`.
- Nghỉ việc: hook `EmployeeInfo::updated` khi status 1 → 0 ⇒ job xoá khỏi mọi `workspace_members` + đóng yêu cầu chờ; lệnh
  `workspace:remove-resigned --dry-run` dọn dữ liệu cũ (chạy prod phải hỏi).
- Thông báo theo skill notification-convention (prefix Nhóm, deep-link mở đúng nhóm).
- Web: ⚙ Cấu hình (công tắc + 3 lối vào nút) · ChatMessageItem dòng mới. App TPE_APP: nút Xin rời / Huỷ + dòng hệ thống + bấm
  thông báo mở nhóm (sửa cả 2 cho đồng bộ).

## Kiểm
PHPUnit (khoá/không khoá, từng vai trò, 1 Quản lý duyệt xong người khác 422, việc dở chặn, huỷ, hết hiệu lực, chỉ Quản lý thấy tin,
nghỉ việc tự ra kể cả Quản lý cuối) · Playwright web :3002 nhiều tài khoản · app simulator iOS + Android.

## Design Pencil (02/12/2026)
File `~/Downloads/meeting-mobile_v2.pen`, frame "CHAT · GĐ48 Xin rời nhóm (ISS-202612-0005 + 0007)" (id `bW1qA`): 4 hàng —
khung chat web (Quản lý thấy / Thành viên khác thấy), ⚙ Cấu hình (Quản lý gạt · Thành viên nhóm khoá · đang chờ duyệt),
popup xác nhận + thông báo + chặn việc dở, app (khung chat Quản lý · Thông tin nhóm) + bảng luật. Chờ user duyệt.
- 02/12: thêm hàng 3b — bấm thông báo chuông / push ⇒ mở nhóm + popup duyệt (`/assign/messages?c=<hội thoại>&leave_request=<id>`,
  khuôn `?open_issue=`): popup chờ duyệt (Từ chối / Duyệt) · có việc mới giao sau ⇒ Duyệt bị chặn · Quản lý khác đã xử lý ⇒ chỉ xem kết quả.
