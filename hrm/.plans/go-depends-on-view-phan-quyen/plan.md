# Plan — Gỡ depends_on → view toàn hệ thống

## Task
- [x] T1-T5. Gỡ 69 `depends_on` → view (sale 11 · master_data 18 · payroll 20 · purchase 16 · customer_care 4) → `[]`
- [x] T6. `permission:catalog-sync` — dry-run "sửa 69, thêm 0, ngừng 0", đã ghi thật
- [x] T7. Verify: script catalog đếm lại depends_on→view = 0; gọi LIVE API `GET admin/roles/18/permissions`
      (data FE dùng) → `remainingViewDeps: 0`, mã Sửa HĐ `depends_on: []`, 2 mã `.manage` còn giữ

## STATUS: XONG (local erp_hrm_check). ✓ PUSH 07/12:
   - ✓ `develop` commit 45a605249 (fast-forward, không merge commit)
   - ✓ nhánh `feature/go-depends-on-view-phan-quyen` (cùng commit)
   - ✓ `gop_db` commit a53c21853e (cherry-pick) — gop_db còn 0 depends_on→view
   Tất cả chỉ 5 file Catalog. Prod: CHƯA deploy — qua ~/build_tpe.sh (tự catalog-sync).

## Ghi chú
- Chỉ đổi giá trị `depends_on`, KHÔNG đổi `code`/`name`/`scopes`/`legacy`.
- 4 mã dep→`.manage` giữ nguyên.

### Checkpoint — 2026-12-07 17:20 (wrap up tự động)
Vừa hoàn thành: gỡ 69 `depends_on` → Xem, catalog-sync local, kiểm qua API; ✓push hrm-api `45a605249` lên `origin/feature/go-depends-on-view-phan-quyen` và cherry-pick ✓push gop_db `a53c21853`.
Đang làm dở: không. 5 file Catalog cùng việc này vẫn còn chưa commit trên cây làm việc chính (nhánh `feature/posting-rule-engine-hrm`), không commit vào nhánh posting.
Bước tiếp theo: mở PR/merge vào develop khi user yêu cầu; deploy chạy `permission:catalog-sync`; tick thử "Sửa hợp đồng" trên màn Phân quyền.
Blocked:
