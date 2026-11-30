# Plan — Thêm quyền `human.phan_cong_nhiem_vu.manage`

Spec: `./design.md` · Hướng A (user chốt). Không commit/push. Chỉ thêm metadata quyền → verify = `php -l` + grep.

## Task 1 — Thêm mã vào Catalog dùng chung  [hrm-api]  ✅
- [x] `app/Support/Permissions/Catalog/human.php`: thêm entry `human.phan_cong_nhiem_vu.manage`
      (`kind=action`, `scopes=[]`, group "Quản trị", subsystem "Thông tin nhân sự",
      feature "Quản lý phân công nhiệm vụ", platforms `['hrm']`, legacy `[]`) ngay sau mã `.view` (dòng ~201).

## Task 2 — Verify (không sinh hành vi runtime)  ✅
- [x] `php -l` sạch.
- [x] grep: entry mới hiện ở human.php, cạnh `.view`.
- [x] Fixture RBAC an toàn: `HumanScopeCodesTest` chỉ lặp danh sách CODES của nó (không có mã mới ⇒ bỏ qua);
      `CatalogContentTest` validate cấu trúc (mã 3 đoạn + action scopes rỗng) ⇒ entry hợp lệ pass. Không count cứng.

## Task 3 — Enforcement (✓code + ✓verify Playwright)  [hrm-api + hrm-client]

> ⚠️ **ĐÃ SỬA ENDPOINT so với bản nháp cũ.** Đường ghi nhiệm vụ THẬT **không** phải `store`/`delete` của
> `/human/department-manpowers` (2 route đó là của ĐỊNH BIÊN — bảng nhân sự theo định biên, chức năng khác).
> Luồng ghi thật (đã trace tới gốc): FE row-action "Lưu" → `dispatch('addEmployeeMission')` →
> `apiPost('payroll/employee-salary-histories/store_mission')` → `EmployeeSalaryHistoryController::store_mission`.

- [x] **BE route** `Modules/Payroll/Routes/api.php` — route `POST /store_mission` gắn
      `->middleware('checkPermission:human.phan_cong_nhiem_vu.manage')` (chốt chặn GHI thật, 1 điểm duy nhất).
- [x] **BE flag** `DepartmentManpowerController::assignment_missions` — thêm `can_manage` vào `permissions`
      (`isCurrentEmployeeHasPermission('human.phan_cong_nhiem_vu.manage')`) để FE ẩn nút / khóa ô.
- [x] **FE** `pages/human/assignment_missions/index.vue`:
      `data().permissions.can_manage = false` (fail-closed);
      `getRowActions` nút Lưu `visible: this.permissions.can_manage && this.isDirty(item)` (ẩn hẳn, không disable);
      ô chọn nhiệm vụ `<V2BaseSelect :disabled="!permissions.can_manage">` (read-only khi không có quyền ghi).
- [x] Phạm vi 4 cấp (AI được phân) vẫn do `.view` đảm nhiệm qua `canAssignMissionTo()` trong
      `EmployeeSalaryHistoryController::store_mission` — KHÔNG đụng, KHÔNG tự viết `if ($scope >= …)`.

### Ruling — route dùng chung 2 màn
`store_mission` được 2 màn gọi: màn V2 `assignment_missions` (đang dùng) và màn legacy
`assignment_mission_reports` (tiền thân). Màn legacy gửi payload PHẲNG (`{id, working_position_id, …}`) trong khi
controller đọc `data.id` → **save của màn legacy ĐÃ 404 sẵn từ trước** (commit remake V2 `86ec44501`), không phải do
quyền. Quyết định: **vẫn gate route dùng chung** (bảo vệ đúng thao tác ghi từ cả 2 lối vào; không làm hỏng hành vi
đang chạy vì màn legacy vốn đã hỏng). Màn legacy 404 là phát hiện tồn đọng RIÊNG — báo user, không sửa trong đợt này.

## Checkpoint — 2026-11-30
Task 1 + 2 xong (Catalog). Task 3 (enforcement) ✓code cả BE lẫn FE — `php -l` sạch 2 file BE.
**✓ Verify Playwright (local, cả 2 nhánh):** user cho phép → đã `catalog-sync` vào DB local (mã `.manage` giờ VALID)
+ cấp tạm mã cho role 18 (Super admin @ cty1 TPE, role tài khoản test emp13 giữ) để test nhánh có quyền.
- **Nhánh KHÔNG quyền** (chưa cấp): API `assignment_missions` trả `can_manage=false`; màn KHÔNG 500, 36 dòng hiện;
  nút Lưu = 0 (ẩn hẳn); 72/72 ô chọn nhiệm vụ disabled (read-only).
- **Nhánh CÓ quyền** (đã cấp): API 200, `can_manage=true`; component Vue `permissions.can_manage=true`;
  36/36 ô MỞ (0 disabled); chưa sửa → 0 nút Lưu; sau khi xóa 1 tag nhiệm vụ dòng đầu (dirty) → đúng 1 nút Lưu
  hiện chỉ trên dòng đó. (KHÔNG bấm Lưu → không gọi `store_mission`, không mutate dữ liệu.)
- Local-500 trước đó = đúng `PermissionCode::ensure` văng `UnknownPermissionCode` ở local/testing khi mã chưa sync;
  prod `throws()`=false → trả `false`, KHÔNG 500 (đã kiểm gốc `PermissionCode.php:127-141`).
Rollout (user tự chạy): `php artisan permission:catalog-sync` (prod qua `~/build_tpe.sh`) → cấp mã ở `/admin/roles`.
Ghi chú: grant role 18 ở trên là trên **DB local** để verify; prod vẫn chưa ai có mã cho tới khi cấp ở `/admin/roles`.

## Ngoài scope
- KHÔNG đổi mã `.view`. KHÔNG chạy catalog-sync. KHÔNG commit/push.

## Checkpoint — 2026-11-30 17:00 (wrap up cuối ngày)
Vừa hoàn thành: commit + push develop — hrm-api `345466d1c` (Catalog `.manage` + gate `store_mission` + cờ `can_manage`), hrm-client `71375b2f3` (ẩn nút Lưu / khoá ô chọn nhiệm vụ). Quyết định đã chốt: Hướng A (action, scopes=[]; phạm vi do `.view`).
Đang làm dở: —
Bước tiếp theo: user chạy `permission:catalog-sync` prod rồi cấp mã ở `/admin/roles` (chưa ai có → thêm/sửa/xoá nhiệm vụ TẮT tới khi cấp). Hỏi user: màn legacy `assignment_mission_reports` (save 404 sẵn từ commit `86ec44501`) xử riêng hay để đó. Chưa gop_db.
Blocked:
