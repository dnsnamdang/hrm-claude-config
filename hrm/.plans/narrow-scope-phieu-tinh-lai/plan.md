# Plan — Thu hẹp scope `accounting.phieu_tinh_lai.view` → [3,4]

Spec: `./design.md` · Không commit/push. Đổi metadata quyền, không sinh hành vi runtime → verify = `php -l` + grep + đọc prod.

## Task 1 — Kiểm prod trước khi chốt (read-only)  [hrm_erp_gop]
- [x] Query `role_has_permissions` theo `permission_id=100248` group by scope: scope 3=7, scope 4=15, scope 1/2=0. Không ai dùng Bộ phận/Phòng ban.

## Task 2 — Sửa Catalog dùng chung  [hrm-api]
- [x] `app/Support/Permissions/Catalog/accounting.php` mã `accounting.phieu_tinh_lai.view`:
  - `scopes` [1,2,3,4] → **[3,4]** (dòng 658).
  - `legacy`: bỏ dòng "của phòng ban" (2) + "của bộ phận" (1); giữ tổng công ty (4) + công ty (3).

## Task 3 — Sửa fixture RBAC ERP cho khớp  [ERP]
- [x] `TanPhatDev/tests/Feature/Rbac/Concerns/AccountingCatalog.php` dòng mã: `[[3,4], [[tổng công ty,4],[công ty,3]]]`.

## Task 4 — Verify
- [x] `php -l` sạch 2 file.
- [x] grep: entry còn `scopes => [3, 4]`, legacy chỉ 2 dòng (tổng công ty + công ty).

## Checkpoint — 2026-11-30
Vừa hoàn thành: thu hẹp scope mã Xem phiếu tính lãi về [3,4] + dọn 2 dòng legacy chết; fixture ERP khớp.
Đã verify: prod 0 vai trò scope 1/2; `php -l` sạch; grep đúng.
Bước tiếp theo (user tự chạy, ngoài scope): `php artisan permission:catalog-sync` (prod qua build_tpe.sh) → `allowed_scopes` cột trên bảng `permissions` thành [3,4], picker chỉ còn Công ty/Tổng công ty. Review & commit/push khi user cho phép.
Blocked: (không)

## Ngoài scope
- KHÔNG đổi `code`/`name`/`feature`. KHÔNG commit/push.

## Checkpoint — 2026-11-30 (wrap up cuối ngày)
Vừa hoàn thành: commit + push — hrm-api develop `6cacda012` (Catalog scopes [3,4], bỏ 2 legacy chết), ERP develop_02 `f9f0c4e27e` (fixture RBAC khớp). 5 file Finance WIP của phiên khác được stash tạm khi rebase rồi trả nguyên.
Đang làm dở: —
Bước tiếp theo: user chạy `permission:catalog-sync` prod. Chưa gop_db.
Ngoài lề (user để đó, hỏi lại người dùng sau): "Xem báo cáo bán hàng theo mặt hàng" `accounting.bao_cao_ban_hang_theo_mat_hang.view` — màn `/sale/sale-by-product-report` chỉ nằm ở menu Bán hàng nhưng Catalog dán `subsystem='Kế toán'`, scopes [1,2,3,4]; prod 15 vai trò dùng scope 1/2 (13/15 có mã sale dự phòng, ngoại lệ `TPE_Trưởng bộ phận`, `TPSG_Phòng CSKH Sài Gòn`). Đề xuất đổi `subsystem` → 'Bán hàng', giữ scopes — CHƯA làm. `accounting.bao_cao_tong_hop_ban_hang.view` (màn `/finance/sale-summary-report`) đã đúng [3,4].
Blocked:
