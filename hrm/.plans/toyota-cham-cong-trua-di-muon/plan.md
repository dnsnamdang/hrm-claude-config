# Toyota — Chấm công ra/vào buổi trưa + tính đi muộn (#9776) — @cuong61n

Yêu cầu (anh Nam 04/12): "Sửa để chấm công ra vào buổi trưa, tính đi muộn nữa" — Toyota đòi lâu nên chưa dùng được;
làm rõ luôn logic tính công hiện tại thành tài liệu vì team không ai nắm. Site: /var/www/toyota (nhánh `tpe`, commit 27432a2 ngày 28/08/2026), DB `hrm_toyota`.

## Phase 0 — Điều tra luồng chấm/tính công hiện tại
- [x] 04/12 Đọc code đầu-cuối: lấy lượt chấm (attendance:fetch 5 phút/lần, máy Hikvision/ZK, app TimekeeperService) → sinh dòng công từ phân ca (create:timesheet_detail 23:00) → tính công ngày `TimesheetSummaryService::calcTimesheetEmployee` (calc:timesheet mỗi giờ phút 45 cho hôm nay, calc:many_timesheet 21:00 tính lại cả tháng) → bảng công màn hình `getDataTimesheet` → bảng công tổng hợp `CreateTimesheetSummary::calc_employee_new` → lương `CreateEmployeePayroll` (CONG_TINH_LUONG, SO_PHUT_DI_MUON_VE_SOM, CONG_CONG_GIAM_TRU).
- [x] 04/12 Kết luận: code chỉ lấy 1 lượt VÀO (sớm nhất trong khung "chấm vào từ–đến") + 1 lượt RA (muộn nhất trong khung "chấm ra"); đi muộn chỉ so lượt vào sáng. Ô "Nghỉ giữa ca → Chấm ra / Chấm vào (từ–đến)" trên form Ca CÓ lưu (`has_recess_check_in/out`, `attendance_recess_*`) nhưng KHÔNG chỗ nào trong phép tính đọc. Lượt chấm giữa ngày chỉ dùng làm `checkin_out_center` để quyết nửa công khi thiếu 1 đầu.
- [x] 04/12 Kiểm DB prod Toyota (chỉ đọc): ca HC 07:30–17:00, nghỉ 11:45–13:30, đã cấu hình chấm ra trưa 11:45–12:40, chấm vào trưa 12:46–13:30, cho muộn 5'; luật phạt 3–10' = 0,03 công, 11–30' = 0,1 công. Tháng 11: 2.161/3.425 người-ngày có đúng 4 lượt chấm; **0 ngày nào có phút đi muộn ở mọi ca** (vào 08:37 → coi như không chấm vào → nửa công; vào trưa 13:47 → minutes_late = 0). Nguyên nhân: khung "chấm vào đến" = giờ vào + phút cho muộn (07:35) nên lượt muộn rơi ra ngoài khung.
- [x] 04/12 Đọc task #9776 (Huyền tạo 27/12/2025, giao Trần Cư, trạng thái Mới) + file "Logic chấm công 27122025.xlsx" (sheet "tất cả TH" 39 trường hợp, dòng xanh = phần mới; ảnh ca HC Toyota). Đối chiếu code: ca 2 lần chấm khớp phần lớn (đi muộn chỉ bắt trong khung Từ–Đến là ĐÚNG spec — Toyota ra 0 phút muộn vì cấu hình khung 07:35); lệch: thiếu 1 đầu mà ca không cài trừ công → code cho đủ công (spec: không công), lượt 'giữa ca' tự cho 0,5 công; ca khoán không chấm → code 0 công (spec: đủ); toàn bộ phần giữa giờ (TH15–39), tra soát 5 TH, đơn nghỉ nửa ngày theo khung trưa, dòng Nghỉ giữa giờ ở bảng công chi tiết, cảnh báo cấu hình ca: CHƯA làm. Spec tự mâu thuẫn ở vài chỗ (ảnh vs bảng) → hỏi Huyền.
- [ ] Hỏi chị Huyền chốt nghiệp vụ (danh sách câu hỏi trong chat 04/12) → viết design.md
- [ ] Viết tài liệu logic tính công cho team (anh Nam yêu cầu)

## Phase 1 — Code (chưa làm, chờ chốt nghiệp vụ + chọn nhánh deploy Toyota)
