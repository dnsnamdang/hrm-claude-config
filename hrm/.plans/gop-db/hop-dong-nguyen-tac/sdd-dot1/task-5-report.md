# Task 5 — HĐNT lập / sửa / gửi duyệt (BE) — báo cáo

Commit: 271a95dc6 (nhánh gop_db-hop-dong-nguyen-tac, chưa push). Test: Modules/Assign/Tests/Feature/PrincipleContractCreateTest.php (18 ca).

## Đã làm
- ContractService::createFromQuotation: `data.type = 4` ⇒ HĐNT. Báo giá NT <-> HĐNT, báo giá thường <-> HĐ bán; lệch ⇒ 422 `quotation_id`. `$parent` type 4 hoặc type=4 kèm parent ⇒ 422 `parent_contract_id` (PLBS HĐNT = Đợt 2). type 4 gán trước lần save đầu ⇒ mã `HĐNT_…`. `allocated_price = quoted_price` khi chép dòng. ĐK hiệu lực ép = EFFECTIVE_COND_SIGN, bỏ execution_deadline_*.
- update: HĐNT ép lại ĐK hiệu lực, ghi until_date + 5 trường điều khoản (credit_limit, payment_method, duration_payment_day, payment_slow_limit, payment_method_content); loại HĐ khác bỏ qua (không ghi). `line_adjustments.*.allocated_price` (setLineAdjustment, cả lúc lập lẫn sửa).
- recomputeTotals: HĐNT / PLBS HĐNT dùng allocated_price (null ⇒ quoted); unit_price_after_discount theo cùng đơn giá. HĐ bán không đổi (có test).
- submit: HĐNT ⇒ bỏ executionTermsErrors, kế hoạch giao hàng, tiến độ thanh toán (không xuất hàng / không thu tiền, spec 3.2); thêm until_date bắt buộc + > hôm nay; lỗi until_date + mẫu in báo CÙNG 1 lần 422.
- Mẫu in mặc định: `hrm_print_templates` type = 7 (HOP_DONG_BAN_HANG), sub_type = sale_contract, status = 1, name LIKE 'Hợp đồng nguyên tắc%', id nhỏ nhất (rehearsal ra id 78; không bắt "Phụ lục…"). Không gán cứng id; không có ⇒ null. HĐ bán không có mẫu mặc định (FE gửi) nên đây chỉ là cho HĐNT; gửi print_template_id thì giữ lựa chọn người lập. Chỉ áp lúc lập (update không tự điền).
- FormRequest (chỉ rules): type in 1,4; until_date date; credit_limit / payment_slow_limit numeric >= 0; payment_method in 1..4; duration_payment_day integer >= 0; payment_method_content string; allocated_price numeric >= 0. process_payments không còn bắt buộc với type 4.
- Resource: list thêm until_date(+_text); detail thêm until_date + điều khoản + allocated_price từng dòng (ẩn giá thì null).
- Controller: selectableQuotations lọc `is_principle` (=1 ⇒ báo giá NT; vắng / 0 ⇒ báo giá thường, tức đổi cả hành vi mặc định: báo giá NT không còn lọt ô chọn của HĐ bán); index nhận `?type=4`.

## Thiết kế view-scope
ContractViewScope::scopedQuery / visibleQuery / findViewable nhận thêm `array $types = Contract::SALE_TYPES` (thay `onlySaleTypes`). ContractController::viewTypes(): `?type=4` trên QUERY STRING (không đọc body, tránh trùng `type` của YCXH) ⇒ [4], còn lại SALE_TYPES. Dùng cho index/export/show/histories/print-data/print-variables/supportAccounting/profitAnalysis/exportProgress/legal-notes (mọi chỗ qua findViewableContract). Không `type` ⇒ y như cũ (PrincipleNoLeakTest xanh). pendingApproval vẫn onlySaleTypes. Quyền xem dùng CHUNG `sale.hop_dong_du_an_tkt.view` + ẩn giá như HĐ bán (Task 8 FE dùng; nếu sau tách mã quyền NT thì sửa PERM_VIEW theo $types). update/submit/destroy vốn dùng Contract::findOrFail + middleware người lập nên chạy được type 4, không cần $types.
FE (Task 8) phải gọi `?type=4` cho index/show/print... của HĐNT.

## Phát hiện cần lưu ý
- `Contract::isAnnex()` (Task 2 để nguyên) = `type != 1` ⇒ HĐNT (4) bị coi là phụ lục ở submit/duyệt/ký/hiệu lực/in/thông báo (nhiều nơi). Đã đổi: isAnnex() = type NOT IN (1, 4). ĐHNT (6) vẫn là "annex" tới Đợt 3. Test ContractAnnexModelTest (PLBS) vẫn xanh.
- Hết hạn HĐNT theo until_date (expireIfOverdue) + hết hiệu lực chéo = task khác; hiện expireIfOverdue bỏ qua HĐNT vì execution_end_date null.
- BGĐ khi allocated_price != niêm yết (spec 8.1) CHƯA làm (không thuộc brief).
- Giữ promotion/discount submitErrors cho HĐNT (vô hại); assertImplementsComplete: HĐNT không còn bị bỏ qua (isAnnex false) — đúng yêu cầu phòng thực hiện / HTHT.

## TDD
RED (trước khi code, 17 ca ban đầu): 2 error + 12 failure (chỉ 3 ca "HĐ bán giữ nguyên" qua). GREEN sau khi cài: 18/18 (67+ assertion).
Baseline (base 1326bff + a293915a1, trước sửa): `--filter Principle Modules/Assign/Tests/Feature` 23 OK; `--filter Contract Modules/Assign/Tests` 597 tests, 6 errors + 2 failures (ContractHthtStepFlowTest ×7, ContractProfitAnalysisTest ×1).
Sau: Principle 41 OK (220 assertions); Contract 615 tests (597 + 18 mới), 6 errors + 2 failures — đúng tập cũ, không thêm.

## Files
Services/ContractService.php, ContractViewScope.php; Entities/Contract/Contract.php (isAnnex); Http/Controllers/Api/V1/ContractController.php; Http/Requests/Contract/ContractStoreRequest.php, ContractUpdateRequest.php; Transformers/ContractResource.php, DetailContractResource.php; Tests/Feature/PrincipleContractCreateTest.php.

## Fix round 1 (commit sau 271a95dc6)
- I1: ContractPrintService (map dòng hàng) dùng allocated_price (fallback quoted) + extra cho type 4/5; type 1–3 giữ nguyên. Test `test_print_lines_use_allocated_price_and_match_total` (dòng đặt 777 ⇒ price/amount = 777×SL, tổng after_vat các dòng = total_after_vat HĐ).
- I2: Contract::getCanExportAttribute trả false cho type 4/5 (trước nhánh PLBS). Mọi cổng xuất theo HĐ đều đọc can_export (ContractController::storeExportRequest + storePromotionExportRequest, ProductExportRequestService:991/1300, ContractExportProgressService) nên thừa hưởng; thông báo 422 riêng cho HĐ NT. Test `test_hdnt_never_exports_directly`: HĐNT status 6 + effective_date ⇒ can_export false, storeExportRequest 422, số product_export_requests không đổi.
- S2: maskPrices thêm credit_limit, payment_slow_limit (payment_method_content là chữ tự do, giữ nguyên). Test `test_detail_masks_credit_limit_and_slow_limit_when_price_hidden`.
- RED: gỡ 3 sửa ⇒ 3 ca mới đỏ (21 tests, 3 failures); có sửa ⇒ OK 21 tests, 80 assertions.
- Lệnh: `phpunit PrincipleContractCreateTest` OK 21; `--filter Principle Modules/Assign/Tests/Feature` OK 44 tests / 231 assertions (gồm PrincipleNoLeakTest); `--filter 'ContractPrint|ContractAnnexPrint|ContractExport|ContractAnnex|ContractCostPrice|ContractViewSupport' Modules/Assign/Tests` OK 156 tests / 1418 assertions.

## Follow-up 2
- payment_slow_limit = số lần được chậm thanh toán (0 = không cho phép, 1–5): bỏ khỏi maskPrices (credit_limit vẫn ẩn), resource trả int, rule Store/Update `nullable|integer|min:0|max:5`. Mirror ERP required_if payment_method=2 tại gửi duyệt (ContractService::untilDateErrors, gộp cùng 422; 0 hợp lệ, null mới lỗi). Test mask đổi: slow_limit không bị ẩn.
- Index `?type=4`: thêm `until_date_from` / `until_date_to` (whereDate, gồm 2 đầu, mỗi đầu tuỳ chọn; chỉ áp khi type=4, danh sách mặc định bỏ qua — có test). `price_type_id` và `customer_id` đã có sẵn trong buildListQuery nên dùng lại (có test cho cả hai).
- Test mới: submit_requires_slow_limit_when_payment_method_2, index_type_4_filters_until_date_price_type_and_customer, until_date_filter_ignored_for_default_list. Kết quả: PrincipleContractCreateTest OK 24 tests / 94 assertions; `--filter Principle Modules/Assign/Tests/Feature` xem dòng kết quả cuối phiên.

## Follow-up 3
1. List `?type=4`: ContractResource trả `price_type_id`, `price_type_name` (map price_types nhớ theo request, 1 truy vấn/trang).
2. Excel `GET /assign/contracts/export?type=4`: dùng màn cột mới `principle_contracts` (Mã HĐNT, Mã báo giá, Khách hàng, Bảng giá, Ngày ký, Ngày hiệu lực, Hạn đến ngày `until_date_text` dd/mm/yyyy, Giá trị, Trạng thái, Người tạo/cập nhật…); `fields=` lọc cột như cũ. Không có type ⇒ màn `contracts` cũ.
3. need_install: FormRequest `nullable|in:0,1` cho type 4 (Store theo `type` body, Update theo dòng HĐ), service ghi null cho HĐNT.
4. ERP PrincipleContractStoreRequest đòi: until_date required|after:today; payment_method required in 1..4; payment_method_content required; duration_payment_day required_if payment_method ∈ 1,2,4 (numeric 0..31); payment_slow_limit required_if payment_method=2 (ở HRM int 0..5, 0 hợp lệ); credit_limit nullable. HRM: giữ nguyên các rule định dạng khi lưu nháp (+ duration max 31), còn các "required" kiểm ở SUBMIT (ContractService::untilDateErrors), gộp 1 lần 422, key lỗi: until_date, payment_method, payment_method_content, duration_payment_day, payment_slow_limit. ERP còn đòi attachments khi status=2 — chưa làm (không thuộc yêu cầu).
5. Pending-approval: TRƯỚC ĐÓ thiếu — pendingApprovalBaseQuery cứng onlySaleTypes và route gate không có mã HĐNT. Đã sửa: `GET /assign/contracts/pending-approval?type=4` (và `/export?type=4`) trả HĐNT chờ duyệt cho người duyệt đúng bước (TP theo `sale.hop_dong_nguyen_tac.approve` + phòng quản lý, Pháp chế / BGĐ dùng chung mã với HĐ bán); không có `type` ⇒ chỉ HĐ bán + phụ lục (không lẫn). Route gate thêm `sale.hop_dong_nguyen_tac.approve`. Lưu ý: Pháp chế/BGĐ có mã chung nên cũng thấy HĐNT ở `?type=4` (khớp canActOnApprovalStep). Approval Center (ContractDefinition) vẫn sale-only (Đợt 5). Test ContractPendingApprovalTest::route_gate cập nhật thêm mã mới.
Test: PrincipleContractCreateTest 30 ca OK; `--filter Principle Modules/Assign/Tests/Feature` 91 OK / 528 assertions; `--filter Contract Modules/Assign/Tests` trước sửa test gate: 663 tests, 6 errors + 3 failures (2 failure cũ + ContractPendingApprovalTest gate, đã sửa ⇒ về baseline 6 + 2).
