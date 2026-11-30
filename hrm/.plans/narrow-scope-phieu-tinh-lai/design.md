# Thu hẹp phạm vi quyền "Xem phiếu tính lãi"

**Ngày:** 2026-11-30 · **Trạng thái:** ✓code (CHƯA catalog-sync, CHƯA commit) · Không commit/push.

## Ý định (why)
Chủ nghiệp vụ báo: phiếu tính lãi **chỉ xem theo Công ty / Tổng công ty** — không có cấp Bộ phận / Phòng ban. Mã `accounting.phieu_tinh_lai.view` đang mở `scopes = [1,2,3,4]` (Bộ phận/Phòng ban/Công ty/Tổng công ty) → picker `/admin/roles` vẫn cho cấp 2 mức nhỏ vô nghĩa.

## Cơ chế (đã kiểm tới gốc)
- `scopes` → cột `permissions.allowed_scopes` (JSON) qua `CatalogSync::values()` (dòng 104) — là **tập mức mà picker `/admin/roles` còn cho chọn về sau**. 1 dòng/mã, scope là thuộc tính của từng lần cấp (cột `role_has_permissions.scope tinyint`), KHÔNG phải nhiều dòng.
- `legacy` → bảng `permission_aliases` (dựng lại mỗi lần sync) — bảng ánh xạ tên ERP cũ → mã khi convert gộp DB. `scopes` và `legacy` độc lập.
- `PermissionScope`: 1=Bộ phận, 2=Phòng ban, 3=Công ty, 4=Tổng công ty.

## Kiểm production (`hrm_erp_gop`, read-only, 2026-11-30)
`SELECT scope, COUNT(*) FROM role_has_permissions WHERE permission_id=100248 GROUP BY scope`:
- scope 3 (Công ty): **7** vai trò
- scope 4 (Tổng công ty): **15** vai trò
- scope 1, 2: **0** → không vai trò nào dùng mức Bộ phận/Phòng ban.
- Mã đã convert xong (tên ERP cũ không còn dòng permission riêng; grant nằm thẳng trên mã id `100248`).

⇒ Thu hẹp an toàn tuyệt đối: không ai mất quyền, không grant nào bị treo ở mức bị gỡ.

## Quyết định đã chốt
- `scopes`: `[1,2,3,4]` → **`[3,4]`**.
- `legacy`: **bỏ 2 dòng** "của phòng ban" (min_scope 2) + "của bộ phận" (min_scope 1) — đã chết, convert xong, 0 vai trò dùng. Giữ 2 dòng Công ty (3) + Tổng công ty (4).
- Fixture RBAC ERP `tests/Feature/Rbac/Concerns/AccountingCatalog.php` sửa khớp (nếu không test đỏ — fixture neo cả scopes + legacy).

## Non-goals
- KHÔNG đổi `code`/`name`/`feature`/`kind`. KHÔNG commit/push. Rollout `catalog-sync` do user chạy.
