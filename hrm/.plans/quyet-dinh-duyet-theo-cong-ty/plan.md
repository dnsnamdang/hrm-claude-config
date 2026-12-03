# Plan — quyet-dinh-duyet-theo-cong-ty

- [x] `Modules/Decision/Services/Decision/DecisionService.php` — lọc `waiting-approve` theo công ty + chặn trong `toggleApprove`
- [x] `Modules/Decision/Services/Decision/WaitingApproveService.php` — lọc theo công ty
- [x] `Modules/ApprovalCenter/Definitions/Decision/Support/BaseDecisionDefinition.php` — `approvers()` theo công ty quyết định, `truth()` chặn khác công ty
- [x] Test: `PermissionLevelsTests` thêm cờ `approversInPhieuCompany()`; `DecisionDefinitionTest` bật cờ.
  Kết quả: DecisionDefinitionTest 17/18 (ca `moi_cap_dung_ma_rieng_...` lỗi CÓ TỪ TRƯỚC do DB local thiếu vai trò giữ cả 2 mã — đã xác nhận trên code gốc), DecisionScopeCodesTest 8/8.
- [x] `approval-inbox:backfill` + `verify decision_termination_labor_contract` local: 331 cặp, chênh lệch 0.
- [x] Đổi sang bản Manh Cuong `715c3781af` làm chuẩn: develop revert `10c86dd10` (`e44e3d3c3`) + cherry-pick (`0ba586c75`).
- [x] Sửa tiếp: toggleApprove kiểm công ty sau kiểm quyền — develop `7dea4e616`, gop_db `f88920f5d`.
- [ ] Deploy: chạy `php artisan approval-inbox:backfill` cho các doc_type `decision_*` để bỏ người duyệt khác công ty khỏi bảng gom.

### Checkpoint — 2026-12-03 17:16
Vừa hoàn thành: lấy bản Manh Cuong làm chuẩn (develop revert `e44e3d3c3` + cherry-pick `0ba586c75`), sửa toggleApprove kiểm cty sau kiểm quyền — develop `7dea4e616`, gop_db `f88920f5d` (đã push). User đã chạy `approval-inbox:backfill` (15551 phiếu, đóng 9, 0 lỗi).
Đang làm dở: không.
Bước tiếp theo: deploy; chạy backfill trên môi trường deploy nếu chưa.
Blocked: không.
