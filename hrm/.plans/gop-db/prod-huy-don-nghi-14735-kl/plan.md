# Hỗ trợ PROD: yêu cầu huỷ đơn nghỉ không lương 14735 đã duyệt — @cuong61n

Không có số Redmine. Yêu cầu qua chat 01/12/2026: Nguyễn Thị Duyên (12410497, NSHC HN) làm đơn nghỉ KL "để phòng", định sau khi phần mềm cộng lại phép sẽ tra soát rồi đổi, nhưng chị Lý (lynt.nshn) đã duyệt. Nhờ huỷ đơn https://hrm.eteksofts.com/timesheet/attendance/14735 để tự tra soát phép.

- [x] 01/12 — Tra dữ liệu PROD (chỉ đọc): đơn 14735 = Nghỉ không lương (loại 46), 17/11/2026 cả ngày, 1 ngày, Đã duyệt (NSHC duyệt 17/11 08:36). Cùng người còn đơn 14734 = KL chiều 16/11 (0,5 ngày), cũng Đã duyệt. Bảng công `timesheet_summaries`: 16/11 KL 0,5; 17/11 KL 1,0. Phép 2026: còn `remaining_leave_days = 1` (cập nhật 01/12 09:38), tháng 12 chưa cộng. Chưa có bảng lương tháng 11/2026.
- [x] 01/12 — Tra code (gop_db): hệ thống KHÔNG có chức năng huỷ đơn đã duyệt — `AttendanceService::delete()` chỉ xoá đơn "Đang tạo". Duyệt chỉ đổi trạng thái + chạy `calc:employee_timesheet` tính lại công; loại KL `is_nghi_phep = 0` nên không trừ phép. ⚠️ Đơn mới không lùi ngày được (`AttendanceRequest`: `attendance_start_at after_or_equal:today`) → huỷ xong NV không tự làm lại đơn phép cho 17/11, ngày đó sẽ thành vắng không lý do.
- [x] 01/12 — User hỏi xoá hẳn được không: kiểm PROD — chỉ `attendances_extend_requests.attendance_id` tham chiếu (khoá ngoại), đơn 14735 có 0 dòng gia hạn ⇒ xoá được, không vỡ dữ liệu. Tính công chỉ đọc đơn Đã duyệt nên xoá hay Từ chối cho kết quả công như nhau (phải chạy lại `calc:employee_timesheet`); xoá thì mất dấu vết người làm/người duyệt, thông báo cũ bấm vào mở đơn không còn.
- [x] 01/12 — User chốt XOÁ HẲN đơn 14735 rồi tính lại công 17/11 (đơn 14734 chiều 16/11 giữ nguyên)
- [x] 01/12 12:03 — PROD: in bản sao dòng trước khi xoá (`{"id":14735,"attendance_reason":"Có việc cá nhân","application_date":"2026-11-15 18:28:00","attendance_start_at":"2026-11-17 08:30:00","attendance_end_at":"2026-11-17 17:30:00","total_days":1,"attendance_status":2,"leave_type_id":46,"company_id":1,"created_by":883,"updated_by":224,"created_at":"2026-11-15 18:29:27","updated_at":"2026-11-17 08:36:39","employee_id":1281,"department_id":43}`), 0 dòng gia hạn, xoá 1 dòng `attendances`; chạy `calc:employee_timesheet 1281 2026-11-17 2026-11-17`. Kiểm: đơn không còn; công 17/11 từ KL 1,0 → `work_day_khong_ly_do = 1,0`, `labour_day 0` (đúng dự kiến — NV phải tra soát rồi báo NSHC xử lý ngày này). 16/11 không đổi.

### Checkpoint — 2026-12-01
Vừa hoàn thành: xoá đơn 14735 trên PROD + tính lại công 17/11
Đang làm dở: —
Bước tiếp theo: — (xong; nếu NV muốn chuyển 17/11 thành phép thì NSHC/dev phải can thiệp vì đơn mới không lùi ngày được)
Blocked:
