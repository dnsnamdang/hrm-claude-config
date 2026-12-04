# Task 1 report — chặn HĐNT (type 4-7) lọt vào HĐ bán

Status: DONE_WITH_CONCERNS · commit 1326bff02 `feat(contract): chặn HĐNT lọt vào HĐ bán (onlySaleTypes)` (chưa push)

## Đã làm
- `Contract::SALE_TYPES=[1,2,3]`, `PRINCIPLE_TYPES=[4,5,6,7]` (literal), `scopeOnlySaleTypes` (whereIn `<table>.type`).
- Gắn `onlySaleTypes()` ở 5 file: `ContractViewScope` (scopedQuery, visibleQuery nhánh quyền xem giá, findViewable nhánh cấp truy cập), `ContractController::pendingApprovalBaseQuery`, `ContractDefinition::pendingQuery` (Trung tâm phê duyệt), rule `emplement_contract_id` ở `ProductExportRequestController` (Rule::exists whereIn type SALE_TYPES, chuyển thành mảng rule).
- Không đổi hành vi type 1-3 (chỉ thêm lọc).
- Bảng kiểm (ngoài repo, không commit): /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/gop-db/hop-dong-nguyen-tac/bang-kiem-noi-doc-hrm-contracts.md

## Tóm tắt bảng kiểm
- A. phải lọc, đã sửa: 6 dòng (5 file).
- B. đã lọc dương từ Phase 40 (type=1, IN(1,2), onlyContracts/onlyAnnexes, whereSelectableContractOrPlbs): ~13 nhóm, tự an toàn.
- C. đọc theo id / join theo chứng từ: ~20 file, để nguyên, ghi "chỉ ĐHNT về sau" (Đợt 3/5).
- D. không liên quan (lao động...).
- Endpoint trong brief: "báo cáo theo dõi thực hiện HĐ" = `Finance/Services/MonitorContractImplement/Sources/HrmContractSource::query` (đã `c.type=1`); picker YCXH = `ProductExportRequestPickerService::hrmContracts` (đã lọc dương); `/assign/contracts/pending-approval` = `ContractController::pendingApproval`. Test gọi trực tiếp controller/service (khuôn ContractAnnexNoLeakTest), không qua HTTP route.

## TDD
- RED: `php vendor/bin/phpunit Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php` => `Tests: 10, Assertions: 74, Failures: 4` (chờ duyệt lọt id NT; show trả 200 thay vì 404; Trung tâm phê duyệt trả thêm 4 id NT; 1 ca là assert sai của chính test báo cáo, đã sửa).
- Sau fix lượt 1 còn 1 fail (show 200) => lộ nhánh `visibleQuery` có quyền xem giá dựng lại `Contract::query()` không qua scopedQuery => thêm onlySaleTypes.
- GREEN: `OK (10 tests, 80 assertions)`. `ContractAnnexNoLeakTest`: OK (13 tests, 87 assertions) trước và sau.

## Hồi quy `--filter Contract`
- `php vendor/bin/phpunit --filter Contract` (suite mặc định, không gồm Modules/*): trước `Tests: 67, Assertions: 324, Errors: 37`; sau y hệt. (37 lỗi có sẵn: fixture trùng `hrm_contracts_quotation_id_unique` trên DB rehearsal.)
- Filter trên không chạm test trong Modules, nên chạy thêm `php vendor/bin/phpunit Modules/Assign/Tests --filter Contract` SAU thay đổi: `Tests: 594, Assertions: 3737, Errors: 6, Failures: 2`. Đối chiếu code cũ (checkout HEAD~1 các file đã sửa rồi trả lại): ContractHthtStepFlowTest cũ = 6 errors + 1 failure; ContractProfitAnalysisTest cũ = 1 failure => cùng 6 errors + 2 failures => không ca nào đổi. (Không đối chiếu được toàn bộ 594 ca trên code cũ vì hook chặn việc cất tạm thay đổi; đối chiếu ở 2 file lỗi.)

## Files
Sửa: Modules/Assign/Entities/Contract/Contract.php, Modules/Assign/Services/ContractViewScope.php, Modules/Assign/Http/Controllers/Api/V1/ContractController.php, Modules/Assign/Http/Controllers/Api/V1/ProductExportRequestController.php, Modules/ApprovalCenter/Definitions/Assign/ContractDefinition.php. Mới: Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php.

## Concerns
- Ca picker YCXH và báo cáo theo dõi trong test chỉ kiểm "không lọt" (đã lọc dương từ trước nên xanh cả trước fix) — là chốt chặn hồi quy.
- Nhóm C để nguyên (Đợt 3/5 phải xét lại khi ĐHNT có PXK/thu chi).
- `onlySaleTypes` trong ContractViewScope nghĩa là HĐNT sẽ cần scope xem riêng (Đợt sau) — cố ý.
- Dòng Co-Authored-By dùng "Claude Sonnet 5.5" + Claude-Session theo system reminder, không phải "Opus 5.5" như brief.
