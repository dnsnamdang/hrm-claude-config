# Plan — due-config theo công ty

Worktree: `HRM/.worktrees/hrm-api-mc`, `HRM/.worktrees/hrm-client-mc`, nhánh `fix-due-config-per-company` (từ origin/develop).

1. [x] BE `DueConfigService::show(int $companyId)` / `update(int $companyId, array $ids)`; controller dùng `CurrentCompany::id()`, validate `due_config_ids`.
2. [x] BE 3 middleware + `createCheck` dùng `CurrentCompany::id()`.
3. [x] Test `tests/Feature/Finance/DueConfigPerCompanyTest.php`: show/update chỉ đụng công ty đang thao tác (backup/restore `company_due_configs`).
4. [x] FE `pages/admin/due-configs/index.vue` bỏ tab công ty, payload `due_config_ids`.
5. [x] Kiểm Playwright màn `/admin/due-configs`.

### Checkpoint — 2026-12-02 17:30 (wrap up tự động)
Vừa hoàn thành: Task 1–5. BE `DueConfigService`/`DueConfigController` chỉ đọc/ghi `CurrentCompany::id()` (payload `due_config_ids`, lịch sử theo công ty, không xác định công ty → 422); 3 middleware + `createCheck` chặn theo công ty đang thao tác. FE `pages/admin/due-configs/index.vue` bỏ tab công ty. Test `DueConfigPerCompanyTest` 2/2 (cả sau rebase). Playwright (3010/8010, tạm company_role=1 rồi trả 2): lưu chỉ ghi cty 1, cty 2 giữ nguyên, có lịch sử. `HrmGateSideEffectsTest` đỏ do fixture `permission_aliases` trùng ở DB local — không liên quan.
Commit: nhánh `fix-due-config-per-company` rebase → ĐÃ push `develop`: hrm-api `54cf1d8b1`, hrm-client `aaea2d891`.
Đang làm dở: không.
Bước tiếp theo: deploy dev/prod. Lưu ý: NV làm nhiều công ty giờ bị chặn theo cấu hình công ty ĐANG CHỌN (trước: công ty gốc).
Blocked: không.

### Checkpoint — 2026-12-03 17:16
Vừa hoàn thành: cherry-pick lên gop_db (đã push) api `28887393d`, client `914fbf4b6`.
Đang làm dở: không.
Bước tiếp theo: deploy. Dữ liệu: cty 10, 11 chưa có cấu hình chặn; cty 9 mới có 8/23.
Blocked: không.
