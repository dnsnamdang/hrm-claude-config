# Khoá / mở khoá tài khoản làm lệch trạng thái hồ sơ nhân sự (HRM issue #179 · ISS-202612-0077) — @cuong61n

Nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=179 — người giao huyenntt.qttt (867), hạn 07/12 17:30, ưu tiên cao.
NV: 11710183 Nguyễn Sơn Anh — HSNS `employee_infos.id=81` (nghỉ việc `leave_date=2026-04-17`), tài khoản `employees.id=92`.

## Phase 1 — Điều tra (07/12)

- [x] 07/12 Đọc issue + dữ liệu prod (`hrm_erp_gop`): HSNS 81 đang `status=1` (Đang làm) dù đã nghỉ từ 17/04; tài khoản 92 `status=0` (khoá). Lịch sử `employee_history`: 02/12 15:52 mở khoá (0→1, người 34), 04/12 16:35 khoá (1→0, người 34).
- [x] 07/12 Đối chiếu access log nginx prod: 02/12 15:52:25 `POST /api/v1/admin/accounts/92/unlock`; 04/12 16:35:33 `PUT /api/v1/admin/accounts/92` (form Sửa tài khoản, không phải nút Khoá).
- [x] 07/12 Gốc lỗi (code origin/gop_db 974d8ec49 = bản đang chạy prod):
  - Nghiệp vụ: Mở khoá tài khoản ghi đè trạng thái HSNS → NV đã nghỉ thành "Đang làm". Khoá lại bằng form Sửa thì chỉ khoá tài khoản, HSNS vẫn "Đang làm" → NV lên bảng công / lương.
  - Kỹ thuật: `Modules/Human/Services/EmployeeService::changeStatus()` (gọi từ `AccountService::setStatus` ← nút Khoá/Mở khoá `/admin/accounts`) gán `employee_infos.status = $status`. Nguồn gốc: 4 dòng thêm ở commit f2b2c075c 12/05/2026 (Manh Cuong, `EmployeeController::updateStatus` màn tài khoản cũ); commit a7fefc312 27/10/2026 (dnsnamdang) chỉ chuyển nguyên sang `EmployeeService::changeStatus()`. Đường `PUT admin/accounts/{id}` (`EmployeeService::update`) chỉ đổi `employees.status`, không đụng HSNS → 2 đường xử lý không nhất quán.
  - Chiều ngược lại (`EmployeeInfo::updated` → ép `employees.status = employee_infos.status`) vẫn đúng nghiệp vụ (nghỉ việc → khoá TK), giữ nguyên.
- [x] 07/12 Rà phạm vi dữ liệu: chỉ 1 NV dính (đã nghỉ + bị mở khoá TK sau 27/10 + HSNS đang là Đang làm) = NV 11710183.

## Phase 2 — Sửa (user chốt 07/12)

- [x] 07/12 BE: bỏ đoạn đồng bộ `employee_infos.status` trong `EmployeeService::changeStatus()` + sửa docblock — khoá/mở khoá tài khoản chỉ tác động tài khoản đăng nhập, không đổi trạng thái HSNS. Sửa ở worktree `gop_db-api` (đã ff lên 974d8ec49), `php -l` sạch; chỉ `AccountService::setStatus` gọi hàm này. Commit 6381108bd, đã push gop_db 07/12.
- [x] 07/12 Sửa dữ liệu prod (user đồng ý): `UPDATE employee_infos SET status=0, updated_by=1349 WHERE id=81` lúc 12:00:40 — 1 dòng; kiểm lại HSNS 81 = 0 (Đã nghỉ), TK 92 = 0 (khoá). Bản trước khi sửa: status=1, updated_by=13, updated_at 2026-12-02 15:52:25.
- [x] 07/12 Deploy PROD (user bảo): `~/build_tpe.sh` trên hrm-prod — BE fast-forward 974d8ec49→6381108bd (kéo kèm commit Khoá mic meeting online của người khác + migration `2026_12_07_000003_create_meeting_online_mic_locks` chạy OK), route:cache + catalog-sync + queue:restart OK; kiểm file trên prod đã không còn dòng ghi `employee_infos.status`.
- [ ] Test (chưa làm): mở khoá / khoá TK của NV đã nghỉ → HSNS giữ "Đã nghỉ"; NV đang làm khoá TK → HSNS giữ "Đang làm".
