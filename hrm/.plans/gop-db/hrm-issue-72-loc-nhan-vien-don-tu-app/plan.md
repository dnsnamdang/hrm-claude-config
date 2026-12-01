# App Chấm công — lọc "Nhân viên" ở Quản lý đơn / Phê duyệt không ra kết quả (HRM issue #72, ISS-202611-0072) — @cuong61n

Yêu cầu (người báo employees.id 867 — Nguyễn Thị Thu Huyền, 26/11): ô lọc Nhân viên = lọc theo NGƯỜI TẠO phiếu; ở Đơn xin nghỉ, Đề nghị tra soát công… (mọi loại phiếu) chọn người tạo mà không ra đơn của họ.

## Điều tra (30/11)
- BE (gop_db) 4 màn đều lọc `employee_id` = `<bảng>.created_by` (employees.id): AttendanceService:147, LateEarlyOutService:92, RequestUpdateTimeSheetService:146, OvertimeAssignmentService:109. `employee_info_id` (chỉ đơn nghỉ) = nhân viên của đơn (employee_infos.id).
- App bản TPE: ô chọn Nhân viên lấy `getEmployeesForFilter` ⇒ id = **employees.id** (Thành An lấy `list_employee_infos` ⇒ employee_infos.id).
- **Lỗi thật — Đơn xin nghỉ**: commit 3841888 (23/11) gửi id đó vào `employee_info_id` (tưởng là employee_infos.id) ⇒ BE lọc theo nhân viên CÓ employee_infos.id trùng số ⇒ ra đơn người khác / rỗng. Tái hiện iPhone 15 (tpeLocal): chọn Đặng Bá Duy (employees.id 340, info 323) ⇒ gửi `employee_info_id=340` ⇒ "Xem 42 đơn" (sai; SQL đúng = 34).
- Đi muộn về sớm / Làm thêm / Tra soát công: app gửi `employee_id` = employees.id ⇒ đúng (API local: 14 / 314 / 263 ≠ 0 khi gửi info id; simulator Đi muộn chọn Lê Thị Thanh Huyền ⇒ 2 đơn đúng).
- Log nginx prod: nhiều lần lọc thật có kèm ô tìm "Tìm theo mã phiếu" bị gõ TÊN (vd `overtime-assignment?code=thảo&employee_id=766` ⇒ 0 dòng dù có 29 phiếu do 766 tạo) — ô tìm chỉ lọc mã phiếu (`code`), gõ tên ⇒ rỗng. Chưa sửa, hỏi user.

## Task
- [x] (30/11) `user_api_service_nghi_phep_ext.dart`: ô Nhân viên gửi `employee_id` (người tạo) cho flavor thường, giữ `employee_info_id` cho Thành An (`env.isThanhAnGroup`) — `TPE_APP` nhánh develop (30/11 chuyển từ worktree TPE_APP develop theo yêu cầu user)
- [x] (30/11) iPhone 15: Đơn xin nghỉ chọn Đặng Bá Duy ⇒ gửi `employee_id=340` ⇒ "Xem 34 đơn" ⇒ danh sách 34 đơn đều của Đặng Bá Duy. `dart analyze` sạch.
- [ ] Phê duyệt đơn xin nghỉ (attendance/approve) dùng cùng hàm ⇒ cùng sửa; chưa bấm thử màn Duyệt
- [ ] Ô tìm "Tìm theo mã phiếu" bị gõ tên ⇒ rỗng — chờ user quyết có cho tìm theo tên không

- [x] (30/11) Chạy lại toàn bộ: phát hiện thêm lỗi thật — bấm Lọc NGAY khi vừa vào màn (trước khi danh mục ~1.300 NV về) ⇒ bảng lọc dựng với danh sách Nhân viên / Trạng thái RỖNG, đóng mở mục Nhân viên vẫn "Chưa có dữ liệu" (khớp log prod 26/11: lọc mà không gửi tham số NV nào). Sửa 4 màn Đơn xin nghỉ / Đi muộn về sớm / Đăng ký làm thêm / Đề nghị tra soát công: `_openFilter` chờ danh mục về (tối đa 15s) rồi mới mở — khuôn ds_phieu_giao_cong_tac_page. iPhone 15: vào màn bấm Lọc liền tay ⇒ đủ Trạng thái + danh sách NV; Đơn xin nghỉ Đặng Bá Duy ⇒ employee_id=340 ⇒ 34; Tra soát công Nguyễn Thị Kim Vinh ⇒ employee_id=432 ⇒ 263 (= API).

Trạng thái: code + test app xong, chưa commit; cần build app mới (TestFlight / CH Play) mới tới người dùng.

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n

- [x] (01/12/2026) Phát hành app HRM TPE 2.4.0 (122): merge develop (bfaa9b6) → tpe, bump build 122 (tpe 173bdb21); TestFlight build 122 APPROVED nhóm external Tân Phát; CH Play versionCode 122 gửi xét duyệt production 100%; gỡ worktree worktrees/tpe_app — @cuong61n
