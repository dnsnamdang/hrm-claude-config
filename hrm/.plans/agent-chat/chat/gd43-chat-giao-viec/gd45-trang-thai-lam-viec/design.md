# GĐ45 — Trạng thái làm việc tự động — THIẾT KẾ

> 28/11/2026 · tổng đợt: `../README.md` · làm sau GĐ44.
> Ký hiệu: **[U]** user chốt · **[Đ]** Claude đề xuất, user đã xem tóm tắt và không sửa · **[B]** người làm tự quyết.

## 1. Mục đích

Biết ngay ai đang nghỉ phép / đi công tác / đang họp để không giao nhầm việc và không nhắn vào chỗ không ai trả lời.

**[U] Dùng ở 3 nơi:** (1) hiển thị nhãn · (2) cảnh báo khi giao việc · (3) dải nhắc khi nhắn 1–1.
**Không làm đợt này:** gợi ý người thay thế khi @ trong nhóm; người dùng tự đặt trạng thái tay; chặn giao việc.

**Thất bại nếu:** lộ loại nghỉ / lý do (ốm, thai sản…); hiện "nghỉ" từ đơn chưa duyệt / bị từ chối; danh sách chat
chậm đi rõ rệt.

## 2. Nguồn dữ liệu (origin/gop_db 28/11)

| Trạng thái | Nguồn | Điều kiện |
|---|---|---|
| Nghỉ phép | `attendances` (đơn nghỉ): `employee_id`, `attendance_start_at`, `attendance_end_at`, `leave_type_id`, `substituter_id`, `attendance_status` | **[Đ] chỉ `attendance_status = 2` (Đã duyệt)** |
| Công tác | `business_trip_assigns` (`from_time`, `to_time`) + `business_trip_employees` (`employee_id`) | [B: xác định trạng thái phiếu công tác hợp lệ] |
| Đang họp | meeting `Modules/Assign/Entities/Meeting/Meeting.php` (`start_date`, `end_date`, `status`) + người tham dự | [B: kiểm `start_date` có giờ không; loại meeting đã huỷ] |

**Chưa kiểm xong (phải đọc trước khi viết plan):** nghỉ nửa ngày lưu thế nào (`attendance_start_at` có giờ hay chỉ
ngày + ca); đơn nghỉ đa công ty (lọc `company_id` hay không); trạng thái hợp lệ của phiếu công tác; meeting có giờ.

## 3. Quy tắc trạng thái

- Ưu tiên khi trùng: **Nghỉ phép > Công tác > Đang họp** **[Đ]**.
- Nghỉ nửa ngày ⇒ chỉ hiện trong khung giờ nghỉ **[Đ]**.
- Không có trạng thái ⇒ giữ như hiện nay (chấm trực tuyến / lần cuối hoạt động — `ChatPresence`).
- **[Đ]** Chỉ nhãn chung, không loại nghỉ / lý do: `🏖 Nghỉ phép đến 05/12` · `✈ Công tác đến 03/12` ·
  `👥 Đang họp đến 10:30`.

## 4. Nơi dùng

### 4.1 Hiển thị [U]
Danh sách hội thoại (1–1), đầu khung chat 1–1, popup hồ sơ (`ChatProfileModal` / `profile_sheet.dart`), tab Thành viên
nhóm (`MembersPanel`). Nhãn nhỏ cạnh tên, không đổi bố cục dòng (cột danh sách 320px — GĐ26).

### 4.2 Cảnh báo khi giao việc [U]
- TaskPanel (web + app): khi chọn người làm có nghỉ phép / công tác **trùng khoảng [hôm nay → hạn việc]** ⇒ dòng vàng
  "Hùng nghỉ phép 02–05/12, trùng hạn 04/12". **Chỉ cảnh báo, không chặn.**
- **[Đ]** Tính cả đơn **đã duyệt trong tương lai**, không chỉ hôm nay. Đang họp không cảnh báo.
- Giao hàng loạt: cảnh báo theo từng người được chọn **[B: cách gom hiển thị]**.

### 4.3 Nhắc khi nhắn 1–1 [U]
- Dải nhắc trên ô soạn: "Hùng đang nghỉ phép đến 05/12 · Người thay thế: Lê Văn Nam [Nhắn cho Nam]".
- Không có `substituter_id` ⇒ chỉ nửa đầu. **[Đ]** Công tác / đang họp ⇒ chỉ nhãn (4.1), không dải nhắc.
- Người thay thế đã nghỉ việc ⇒ ẩn phần người thay thế **[B]**.

## 5. Kỹ thuật [Đ]

- 1 service BE `WorkStatusService::forEmployees(ids, at)` trả `{employee_id: {kind, until, substitute?}}`, truy vấn gộp
  cho cả danh sách (không mỗi người 1 query). Đệm ngắn ~5 phút (Redis, khoá theo người + phút làm tròn) **[B: chi tiết]**.
- Gắn vào các API chat sẵn có (conversations, direct, profile, members) dạng trường `work_status`; TaskPanel gọi 1 API
  kiểm theo người + khoảng ngày.
- Không bảng mới, không migration (dự kiến).

## 6. Kiểm thử (định hướng)

- PHPUnit: đơn chưa duyệt / từ chối không tính; nửa ngày; ưu tiên khi trùng; không lộ loại nghỉ trong response;
  số query không tăng theo số người.
- e2e web: nhãn ở 4 nơi, cảnh báo TaskPanel, dải nhắc + nút "Nhắn cho" mở đúng 1–1.
- Đo thời gian API danh sách hội thoại trước/sau.

## 7. Soát trước plan (28/11) — các mục "chưa kiểm xong" đã kiểm (code origin/gop_db + DB local db_gop_6_11)

- Nghỉ nửa ngày: `attendance_start_at/_end_at` **lưu cả giờ** (local: 1.254 đơn 08:30–12:00, 262 đơn 13:00–17:00) ⇒
  so theo giờ là đủ.
- Đơn đã duyệt = `attendance_status = 2` (`AttendanceStatus`).
- ⚠️ `attendances.employee_id` là **id `employee_infos`**, không phải `employees.id` mà chat dùng ⇒ phải quy đổi.
- Phiếu công tác hợp lệ = status 2 (4 = huỷ, `BusinessTripAssignStatus`); có `business_trip_employees.to_time_actual`
  (giờ về thực tế) ⇒ dùng khi có.
- Meeting: `start_date/end_date` có giờ, huỷ = `HUY = 4`.
- **[Claude chốt] Đang họp** = meeting module Công việc đang diễn ra, chưa huỷ, người đó tham dự và **không báo vắng**
  (`meeting_employees.attendance_status`). Lịch đặt phòng họp + Lịch làm việc lãnh đạo: đợt sau.
- **[Claude chốt] Đa công ty**: không lọc `company_id` — nghỉ là vắng ở mọi công ty.
