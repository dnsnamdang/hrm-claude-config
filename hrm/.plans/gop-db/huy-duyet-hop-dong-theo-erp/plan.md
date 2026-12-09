# Plan — Hủy duyệt HĐ theo ERP

1. BE `ContractService`
   - `cancelApproveStatuses(Contract)`: ĐHNT [6]; PLG/PLG ĐHNT [16]; còn lại [16,17,6].
   - `canCancelApprove`: trạng thái ∈ bảng + người duyệt cuối + `cancelApproveBlockers() === []`.
   - `cancelApprove`: 422 "Trạng thái không hợp lệ" · 403 người · 422 blockers ("Không thể hủy duyệt hợp đồng đã có …") · transition [status hiện tại] → 13, xoá trường sau ký.
   - `cancelApproveBlockers` thay `dhntCancelBlockers` (gộp `assertNoEffectiveAnnex` cho hủy duyệt vào check HĐ con).
2. Controller: docblock. Không đổi route.
3. FE: `principleRowActions` + danh sách phụ lục thêm `cancel_approve` (to chi tiết). Kiểm detail HĐNT/PLBS dùng chung ContractDetail.
4. Test: `ContractCancelApproveErpTest` (6/17 cho HĐ bán, PLG 6 chặn, HĐNT 6 không khôi phục, từng blocker, cờ). Chạy lại test cũ hủy duyệt.
5. `approval-inbox:verify`; Playwright list + detail; STATUS.

### Checkpoint — 2026-12-09 (wrap up, @nguyentrancu97)
Vừa hoàn thành: design + plan. User chốt: (1) KHÔNG cho hủy duyệt PLG đã có hiệu lực; (2) phương án b như ERP — cho hủy duyệt HĐ nguyên tắc, HĐ cũ vẫn để hết hạn. Hủy được khi ở Chờ KH ký / KH đã ký / Có hiệu lực; chặn khi đã có chứng từ liên quan (danh sách theo ERP).
Đang làm dở: bước 1 BE, CHƯA commit. Đang sửa ở hrm-api (gop_db): `Modules/Assign/Services/ContractService.php`, `Modules/Assign/Http/Controllers/Api/V1/ContractController.php`, `Modules/Assign/Services/PrincipleContractActivationService.php`. Lúc 17:02 test cũ `test_cancel_or_close_root_blocked_when_effective_annex` đang đỏ, đang tìm nguyên nhân.
Bước tiếp theo: sửa test đỏ → bước 3 FE (`principleRowActions` + danh sách phụ lục) → bước 4 test `ContractCancelApproveErpTest` → bước 5 approval-inbox:verify + Playwright → hỏi user commit/push gop_db.
Blocked: —
