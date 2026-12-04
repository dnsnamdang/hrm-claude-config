# Task 13 — PLBS HĐNT: xem, tab Phụ lục, chờ duyệt, Trung tâm phê duyệt (BE)

Trạng thái: XONG, đã commit (không push). Không migration / seeder / catalog-sync / backfill.

## Đã làm
- `DetailContractResource::resolveAnnexes`: lọc `whereIn(type, Contract::annexTypesOfRoot($contract))` thay `onlyAnnexes()` ⇒ HĐNT thấy PLBS HĐNT (type 5) cùng gốc, vẫn ẩn Đang tạo của người khác; HĐ bán / PLBS bán vẫn [2, 3] như cũ; PLBS HĐNT trả `[]` (không có phụ lục con).
- `is_can_create_plbs` (DetailContractResource + ContractResource): HĐNT ⇒ `canCreateAnnex($hdnt, TYPE_PLBS_HDNT)` (trước đây tính theo type 2 ⇒ luôn false); loại khác giữ TYPE_PLBS. `is_can_create_plg` không đổi (HĐNT / PLBS HĐNT ⇒ false do assertParentState).
- Chi tiết type 5: `root_contract_code` + `principle_conflicts = null` đã có sẵn — chỉ thêm test.
- `ContractController::pendingApprovalBaseQuery`: không đổi logic (viewTypes `?type=4` ⇒ [4, 5] đã gồm type 5), sửa comment + thêm test.
- `ContractDefinition` (Trung tâm phê duyệt): `INBOX_TYPES` thêm 5; hằng `PRINCIPLE_SHELL_TYPES = [4, 5]` dùng cho `describe` (tiền tố [HDNT], handler_path màn HĐNT) và `truth` (đọc như màn HĐNT [4, 5]); nhãn giữ "Hợp đồng bán hàng"; bước TP theo `tpPermissionFor` (đã gồm isPrinciple). `version()` 3 ⇒ 4 (bảng gom tự nạp lại dòng pending def_version cũ qua needsBootstrap).
- Ruling 1: `ContractNotificationService::urlOf` — bỏ `isHdnt()` khỏi điều kiện trả sớm ⇒ HĐNT chờ duyệt mở `/assign/principle-contracts/{id}/support-accounting`; PLG giữ nguyên; docblock viết lại.
- Ruling 2: `ContractService::liquidate` dùng `Contract::annexTypesOfRoot($contract)` thay ternary isHdnt (cùng kết quả).

## Test
- Mới `Modules/Assign/Tests/Feature/PrincipleAnnexViewTest.php` 5 ca: test_hdnt_detail_lists_plbs_hdnt_only (kèm chi tiết type 5 + dòng type 2 gắn nhầm gốc HĐNT không hiện), test_create_plbs_flag (chi tiết + danh sách `?type=4`, người khác, status 21, HĐ bán giữ true), test_pending_approval_type4_includes_plbs_hdnt, test_sale_pending_approval_excludes_plbs_hdnt, test_notification_url_hdnt_waiting_opens_approval_screen.
  RED (t13-red.txt): 3 Failure — tab Phụ lục trả nhầm dòng type 2 thay PLBS HĐNT, cờ PLBS false, url HĐNT thiếu /support-accounting. 2 ca pending-approval xanh sẵn (khoá hồi quy, đúng brief "đã có").
- `ContractDefinitionTest`: thêm test_inbox_includes_plbs_hdnt_with_principle_tp_permission; sửa chung_tu_nguyen_tac_khac_hdnt_chua_vao_bang_gom (type 6–7 vẫn ngoài, type 4–5 trong pendingQuery). RED (t13-red-ac.txt): 2 Failure pendingQuery thiếu type 5.
- Sửa kỳ vọng theo ruling: PrincipleAnnexCreateTest::test_notification_url_and_type_for_plbs_hdnt, PrincipleAnnexApproveTest::test_notification_url_plbs_hdnt (HĐNT wait_tp ⇒ /support-accounting); PrincipleNoLeakTest pendingQuery ⇒ đổi tên test_contract_approval_center_pending_query_includes_hdnt_and_plbs_hdnt_excludes_types_6_7, kỳ vọng [sale, HĐNT, PLBS HĐNT].
- GREEN: PrincipleAnnexViewTest 5/5; `--filter Principle Modules/Assign/Tests/Feature` OK 139 (134 + 5); `--filter Annex Modules/Assign/Tests` OK 133 (128 + 5); ContractDefinitionTest OK 9 (8 cũ + 1; plbs hdnt tp so 2208 cặp, 108 dương); `--filter Contract Modules/Assign/Tests` 672, 6E + 2F = đúng baseline (ContractHthtStepFlowTest ×7, ContractProfitAnalysisTest::test_hd_734_doi_chieu_tay).

## Lưu ý
- Sau khi bộ Principle/Annex chạy, rút gọn `resolveAnnexes` (bỏ nhánh `isPlbs ? [PLG]` ⇒ dùng thẳng annexTypesOfRoot, kết quả tương đương); đã chạy lại PrincipleAnnexViewTest (5/5) và bộ Contract chạy trên code cuối.
- Trung tâm phê duyệt trên rehearsal: không chạy `approval-inbox:backfill`. Bump version 4 ⇒ engine tự bootstrap khi có dòng pending cũ; PLBS HĐNT đang chờ duyệt trước commit sẽ vào bảng gom ở lần bootstrap/backfill — nếu cần chạy backfill tay thì hỏi user.
- FE HĐNT chưa đọc `is_can_create_plbs` / tab Phụ lục (task FE sau); cờ giờ có thể true trên danh sách HĐNT.
- Máy tải rất cao (load ~83) ⇒ ContractDefinitionTest chạy ~45 phút thực.
