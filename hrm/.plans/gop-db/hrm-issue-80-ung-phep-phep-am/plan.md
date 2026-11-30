# Logic ứng phép: trừ phép ứng khi không đủ công, phép âm chuyển năm sau (HRM issue #80, ISS-202611-0080) — @cuong61n

Yêu cầu: chị Nguyễn Thị Thu Huyền (26/11), file "Logic ứng phép_21112026.xlsx" (trong issue). User duyệt 30/11: làm cả 5 điểm, cột "Tổng phép còn lại" hiện số âm, chỉ tính từ năm 2026 trở đi; test e2e Playwright kỹ.

## Hiện trạng (đã đọc code 30/11)
- Tính phép: `Modules/Timesheet/Services/EmployeeAttendanceService.php` — cron prod `update:attendance` 12h hằng ngày ⇒ `updateDataAll`; nút web `timesheet/employee-attendance/update-data` ⇒ Job ⇒ `updateData` ⇒ `handleUpdateData`.
- Tháng có phép: `calcUsableLeaveDays` + `addingDayToMonth`; ứng phép: `getUsableLeaveDays` cộng min(tối đa, 12 − tháng hiện tại) — trừ trước / hồi lại đã đúng.
- Thiếu: phép còn lại bị chặn ≥ 0 (`getRemainingLeaveDays`, báo cáo); phép năm ngoái ≤ 0 ⇒ 0; không có cột phép âm; tháng giữa kỳ thai sản vẫn có thể được phép (rơi xuống quy tắc nghỉ không lương); tháng đầu/cuối kỳ thai sản xét theo ngưỡng nghỉ không lương.

## Task
### BE (gop_db-api)
- [x] (30/11) Migration `employee_attendances.negative_last_year` (decimal, mặc định 0) + fillable
- [x] (30/11) Phép năm trước: số dư < 0 ⇒ `negative_last_year` = số âm (không qua cấu hình chuyển phép), `remaining_last_year` = 0; ≥ 0 ⇒ như cũ — cả `updateDataAll` lẫn `handleUpdateData`; công ty di trú giữ nguyên
- [x] (30/11) `getUsableLeaveDays` cộng `negative_last_year`; `getRemainingLeaveDays` không chặn 0
- [x] (30/11) `addingDayToMonth` theo loại tháng: thai sản TH1 ⇒ 1; TH2 tháng đầu/cuối ⇒ công ≥ ngưỡng thai sản; tháng giữa ⇒ 0; tháng thường ⇒ quy tắc nghỉ không lương như cũ
- [x] (30/11) Báo cáo phép (xem + xuất): cột phép âm, phép còn lại không chặn 0
- [x] (30/11) Test PHPUnit đủ các trường hợp trong file đặc tả
### FE (gop_db-client)
- [x] (30/11) Màn Báo cáo phép + file Xuất excel: cột "Số phép âm chuyển từ năm trước" trước "Số phép còn lại năm ngoái"
### Test
- [x] (30/11) Playwright e2e màn Báo cáo phép; dữ liệu `[TEST-I80]` (TI80A id 5049, TI80B id 5050)

### Kết quả (30/11)
- Kèm sửa lỗi có sẵn: vòng 12 tháng dùng `Carbon::create()->month()` (gốc = hôm nay) ⇒ ngày 29–31 tháng 2 bị tràn sang tháng 3 ⇒ đổi `Carbon::create(năm, tháng, 1)`.
- Thêm `update:attendance --employee=<id>` (tính lại riêng NV — sửa tay / test).
- PHPUnit `Modules/Timesheet/Tests/Feature/LeaveAdvanceNegativeTest.php` 6/6: loại tháng thai sản; bảng quy tắc cộng phép (TH1/TH2 thai sản, tháng giữa không phép kể cả không lương TH1, tháng đầu/cuối xét ngưỡng thai sản 13 không phải 12); tách số dư năm trước (âm chuyển nguyên kể cả tắt / giới hạn chuyển phép); kịch bản cả năm: T11 thiếu công ⇒ còn lại −1, T12 thiếu ⇒ −2, sang 2027 negative_last_year −2, được dùng 0; đủ công ⇒ hồi lại phép, dư +2 chuyển theo cấu hình.
- Dữ liệu thật + lệnh: TI80A 2026 được dùng 11 / còn −1; TI80B 12 / +2; TI80A 2027 (giả lập 31/12 + 15/01) âm −2.
- Playwright :3002 Báo cáo phép: cột "Số phép âm chuyển từ năm trước" trước "(1)"; 2026: A −1, B 2; đổi năm 2027: A âm −2, được dùng 0; NV thật local Phạm Thị Hường giờ hiện −1 (trước bị chặn 0); Xuất excel có cột mới.
- Lên prod: chạy migration (có cột mới) + deploy BE + web; cron 12h sẽ tính lại năm 2026 ⇒ NV đã nghỉ quá phép sẽ thấy số âm.

Trạng thái: code + test xong, chưa commit (gop_db-api, gop_db-client).

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n
