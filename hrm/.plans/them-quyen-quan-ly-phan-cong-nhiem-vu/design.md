# Thêm quyền "Quản lý phân công nhiệm vụ"

**Ngày:** 2026-11-30 · **Trạng thái:** ✓code Catalog + ✓code enforcement (BE+FE) · ✓catalog-sync LOCAL + ✓verify Playwright (2 nhánh) · CHƯA catalog-sync PROD · ✓push develop api `345466d1c` + client `71375b2f3` (30/11).

## Ý định (why)
Chủ nghiệp vụ muốn có quyền **thêm/sửa/xóa nhiệm vụ của từng nhân viên** trên màn Phân công nhiệm vụ
(`assignment_missions` — `DepartmentManpowerController`), **không đi qua Quyết định (QĐ)**. Yêu cầu: phạm vi theo
Tổng công ty / Công ty / Phòng ban / Bộ phận.

## Hiện trạng (đã kiểm tới gốc)
- Đã có mã Xem: `human.phan_cong_nhiem_vu.view` — `kind=view`, `scopes=[1,2,3,4]`, legacy đủ 4 cấp.
  - Dùng ở `DepartmentManpowerController::assignment_missions` qua `HumanService::viewScopeFlags(...)` +
    `CurrentPermission::scope('human.phan_cong_nhiem_vu.view')` (lọc phạm vi phòng ban hiển thị).
- **Chưa có** mã quản lý (thêm/sửa/xóa).
- ⚠️ **Đường ghi nhiệm vụ THẬT (đã trace tới gốc):** `POST payroll/employee-salary-histories/store_mission`
  → `EmployeeSalaryHistoryController::store_mission` (gọi `canAssignMissionTo()` dùng scope `.view`).
  KHÔNG phải `store`/`delete` của `/human/department-manpowers` — 2 route đó là của ĐỊNH BIÊN (chức năng khác).
  Trước đợt này `store_mission` **chưa gắn `checkPermission`** (mở cho mọi người có vào màn).

## Quyết định đã chốt — Hướng A (theo quy ước), user chốt 2026-11-30
- Thêm `human.phan_cong_nhiem_vu.manage`: `kind=action`, `scopes=[]`, subsystem_group "Quản trị",
  subsystem "Thông tin nhân sự", feature "Quản lý phân công nhiệm vụ", platforms `['hrm']`, legacy `[]`.
- **Phạm vi 4 cấp KHÔNG gắn trên mã quản lý** mà do mã Xem `.view [1,2,3,4]` đảm nhiệm: cấp vai trò quyền Xem ở
  mức nào thì được thêm/sửa/xóa nhiệm vụ của đúng nhóm nhân viên mức đó. Mã `.manage` chỉ là công tắc bật/tắt.
- Đúng mẫu sẵn có cùng subsystem: `human.ho_so_nhan_su.view` [1,2,3,4] + `human.ho_so_nhan_su.manage` (action, []).

### Vì sao không chọn B (scope riêng cho mã quản lý)
- Quy ước skill + 100% tiền lệ Catalog: chỉ `kind=view` mang `scopes`; `action`/`approve` để `scopes=[]`
  (grep toàn Catalog = 0 ngoại lệ). B phải mở tiền lệ "action có scope" → lệch chuẩn, không chọn.
- Bảng spec chủ nghiệp vụ liệt kê cột phạm vi cho mọi dòng (kể cả dòng Thao tác); "phạm vi 4 cấp" ở đây là của
  **tính năng**, đã được mã `.view` thỏa.

## Cơ chế (nền tảng)
- `scopes` → cột `permissions.allowed_scopes` (JSON) = tập mức picker `/admin/roles` cho chọn. Action ⇒ null/không phạm vi.
- Mã mới chưa ai có (kể cả Super admin HRM — không bypass) → phải cấp ở `/admin/roles` sau khi sync.

## Non-goals (đợt này)
- KHÔNG đổi `code`/`name`/`feature`/`scopes` của mã `.view` đã có.
- Chạy `permission:catalog-sync` do user tự chạy (như migration).
- Enforcement đã làm trong đợt này (xem plan.md Task 3): gate `checkPermission:human.phan_cong_nhiem_vu.manage`
  vào `POST store_mission` + trả cờ `can_manage` + FE ẩn nút Lưu / khóa ô chọn nhiệm vụ. Verify Playwright chờ
  catalog-sync local.
