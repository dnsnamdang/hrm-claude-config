# Plan — Gom nhóm `feature='Yêu cầu làm dịch vụ'` (5 mã)

Spec: `./design.md` · Không commit/push. Task đổi metadata nhãn nhóm, không sinh hành vi → không RED-GREEN; verify = `php -l` + grep.

## Task 1 — Đổi `feature` 2 mã bên Kế toán  [hrm-api]
- `app/Support/Permissions/Catalog/accounting.php`:
  - `accounting.yeu_cau_lam_dich_vu.approve`: `feature` 'Kế toán' → 'Yêu cầu làm dịch vụ'.
  - `accounting.hach_toan_yeu_cau_lam_dich_vu.create`: `feature` 'Kế toán' → 'Yêu cầu làm dịch vụ'.
- STATUS: [x] xong

## Task 2 — Đổi `feature` 3 mã bên CSKH  [hrm-api]
- `app/Support/Permissions/Catalog/customer_care.php`:
  - `customer_care.yeu_cau_lam_dich_vu.view`: → 'Yêu cầu làm dịch vụ'.
  - `customer_care.yeu_cau_lam_dich_vu.confirm`: → 'Yêu cầu làm dịch vụ'.
  - `customer_care.yeu_cau_hach_toan_lam_dich_vu.view`: → 'Yêu cầu làm dịch vụ'.
- STATUS: [x] xong

## Task 3 — Verify
- `php -l` 2 file sạch. ✓
- grep: đúng 5 dòng `'feature' => 'Yêu cầu làm dịch vụ'` ở 2 file. ✓
- grep test: không có test neo `feature` 5 mã. ✓
- STATUS: [x] xong

## Checkpoint — 2026-11-30
Vừa hoàn thành: đổi `feature` 5 mã chuỗi "Yêu cầu làm dịch vụ" → gom đúng chức năng ở picker.
Đã verify: `php -l` sạch 2 file; grep 5/5 đúng feature mới; không test nào neo feature 5 mã.
Bước tiếp theo (user tự chạy, ngoài scope): `php artisan permission:catalog-sync` (prod qua build_tpe.sh) để cột `feature` trên bảng `permissions` cập nhật → picker gom lại. Review & commit/push khi user cho phép.
Blocked: (không)

## Ngoài scope
- KHÔNG đổi `code`/`legacy`/`scopes`. KHÔNG commit/push. Rollout catalog-sync do user chạy.

## Checkpoint — 2026-11-30 (wrap up cuối ngày)
Vừa hoàn thành: commit + push hrm-api develop `9211c819b` (đúng 5 dòng `feature`; rebase sạch lên remote).
Đang làm dở: —
Bước tiếp theo: user chạy `permission:catalog-sync` prod. Chưa gop_db.
Blocked:
