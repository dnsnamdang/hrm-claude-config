# Task 6 — HĐNT duyệt / BGĐ / hiệu lực / hết hạn / 1 HĐNT hiệu lực (BE) — báo cáo

Nhánh gop_db-hop-dong-nguyen-tac, commit: 714e0a7b5 (chưa push).

## Đã làm
- **Bước TP**: `ContractService::PERM_APPROVE_PRINCIPLE = 'sale.hop_dong_nguyen_tac.approve'` + `tpPermissionFor(Contract)`:
  chứng từ nguyên tắc (`isPrinciple()`, type 4–7) ⇒ mã "Duyệt hợp đồng nguyên tắc", còn lại ⇒ mã TP HĐ bán. Vẫn giữ điều kiện
  "quản lý phòng của HĐ" (ERP approve chỉ kiểm trưởng phòng — spec 9.3#2 ⇒ HRM kiểm cả quyền lẫn phòng ở BE).
  `canActOnApprovalStep` + `applyPendingApprovalScope` (bản SQL, nhánh TP tách theo type) + thông báo `submitted`
  (người nhận theo `tpPermissionFor`). Pháp chế / BGĐ dùng lại mã HĐ bán. Không bypass Super admin.
- **ĐK BGĐ** (`composeBgdReasons`): type 4/5 thêm `principle_adjusted_price` = "Có hàng điều chỉnh giá" khi có dòng
  hàng cha `allocated_price` (không NULL) ≠ `quoted_price` (so ROUND 2). Type 5 thêm `under_net_price` = "Có hàng bán
  dưới giá net: <mã>" khi giá điều chỉnh < `quoted_price × (100 − sale_max_percent)/100` (ERP getProductsUnderNetPrice).
  Mọi lý do HĐ bán giữ nguyên; HĐ bán không bao giờ sinh 2 lý do mới (test). Bị chặn ⇒ 422 key `bgd`
  "… Vui lòng Chuyển duyệt BGĐ.\n- Có hàng điều chỉnh giá" (dùng lại assertNoBgdNeeded).
- **Hiệu lực**: `recomputeEffectiveDates` type 4: `effective_date = sign_date` (bất kể effective_condition),
  `execution_end_date = until_date`. Xác nhận ký ⇒ Có hiệu lực ngay (ngày ký ≤ hôm nay).
- **activateIfEffective**: bọc transition + `PrincipleContractActivationService::onActivated` (type 4) trong 1
  `DB::transaction` — onActivated lỗi ⇒ HĐNT mới giữ KH đã ký, HĐNT cũ không đổi (test rollback).
- **expireIfOverdue**: HĐNT dùng `until_date` làm mốc (không dựa execution_end_date ⇒ dữ liệu cũ thiếu execution_end_date
  vẫn hết hạn), ghi chú "Quá hạn đến ngày (dd/mm/yyyy)"; trong cùng transaction `expireChildren` ⇒ PLBS HĐNT (type 5,
  root_contract_id) Có hiệu lực ⇒ Hết hiệu lực + lịch sử; ĐHNT HRM = hàm rỗng (TODO Đợt 3).
- **Lệnh `assign:activate-signed-contracts`**: lượt kích hoạt quét type IN (1, 4); lượt hết hiệu lực:
  `(type 1 AND execution_end_date < hôm nay) OR (type 4 AND until_date < hôm nay)` — mỗi loại theo mốc riêng. Lượt
  "Đang thực hiện" giữ type 1. (Brief nói "dùng lại nguyên" nhưng `onlyContracts()` = type 1 nên lệnh PHẢI sửa.)
- **PrincipleContractActivationService** (mới):
  - `onActivated(Contract $hdnt)`: (a) HĐNT HRM khác cùng `customer_id` + `price_type_id` (NULL chỉ khớp NULL) status 6
    ⇒ 20 + lịch sử `expire` trên nó (ghi chú "HĐNT <mới> cùng khách hàng + loại giá có hiệu lực", meta
    replaced_by_contract_id) + `expireChildren` + thông báo người lập (afterCommit, `expired($old, 'có HĐNT X thay thế')`);
    (b) ERP như dưới; ghi 1 dòng `expire` trên HĐNT mới (from = to = 6) note "Chuyển Hết hiệu lực do HĐNT này có hiệu lực:
    <mã…>", meta `pushed_codes`. Không có gì bị đẩy ⇒ không ghi.
  - `expireChildren(Contract, note): string[]`, `expireUnexportedOrders` (protected, rỗng, TODO Đợt 3).
  - `activeConflicts(Contract): string[]` — mã HĐNT HRM status 6 + ERP type 7 status 3 cùng khách + loại giá, trừ chính nó.
  - `DetailContractResource.principle_conflicts`: HĐNT ở trạng thái chưa hiệu lực (ANNEX_OPEN_STATUSES 3,13,2,14,15,16,17)
    ⇒ mảng mã; loại khác / trạng thái khác ⇒ null.
- **Thông báo**: `ContractNotificationService::prefixOf()` ⇒ `HDNT` cho type 4/5, `HDB` còn lại; `expired($c, ?$reason)`
  (HĐNT: "quá hạn đến ngày (…)"); HĐNT url `/assign/principle-contracts/{id}` (màn Task 8, luôn về chi tiết — chưa có
  màn Duyệt riêng), `type` = `principle_contract_*`. Khai nhãn `'HDNT' => 'Hợp đồng nguyên tắc'` ở
  `NotificationMeta::OBJECT_LABELS` (skill 3a, không cần hỏi).
- **Catalog**: `sale.hop_dong_nguyen_tac.approve` platforms `['erp', 'hrm']` (không đổi code). KHÔNG chạy catalog-sync.

## Đối chiếu cột ERP (đọc DB rehearsal + model TanPhatDev)
- `firm_contracts`: `type` (7 HĐNT, 8 ĐHNT, 9 HDNT_PLBS), `status` (3 Có hiệu lực, 12 Hết hiệu lực), `customer_id`,
  `price_type` (int, NOT NULL — so với `hrm_contracts.price_type_id`), `parent_contract_id`; không có deleted_at.
- `product_export_requests.firm_contract_id`, `status != 3` (ERP `ProductExportRequest::DANG_TAO = 3`).
- `borrow_sell_requests.contractable_type = 'App\Model\Sale\Firm\Contract\FirmContract'`, `contractable_id`, `status != 3`.
- Kết nối mặc định (cùng DB), không dùng mysql2. Không lọc công ty (ERP cũng không).

## Quyền
Kiểm quyền HRM (`CurrentPermission::has` → `PermissionCode::isValid` + `PermissionChecker::loadGrants`) KHÔNG đọc
`on_hrm`/`on_erp` (đã lần tới gốc: validCodes chỉ lọc `code` + `deprecated_at`; loadGrants join roles/role_has_permissions
/permissions theo code). ⇒ Test không cần sửa `on_hrm`. `on_hrm` chỉ ảnh hưởng màn Vai trò (RoleManagementService:325)
— cần `permission:catalog-sync` (hỏi user; prod `~/build_tpe.sh` tự chạy) để admin tick mã này ở HRM. DB rehearsal hiện
id 100852 on_erp=1, on_hrm=0.

## TDD
RED (trước khi cài): Approve 8 tests — 4 errors + 2 failures (2 ca "giữ nguyên" xanh: HĐ bán không đổi, allocated NULL);
Activation 9 tests — 2 errors + 7 failures (`.superpowers/sdd/plan/t6-red.txt`).
GREEN: PrincipleContractApproveTest OK 8 tests / 46 assertions; PrincipleContractActivationTest OK 9 tests / 46 assertions.

Ca test: Approve — tp_step_requires_principle_permission (có mã TP HĐ bán, thiếu mã NT ⇒ 403, thêm mã ⇒ duyệt được),
principle_permission_alone_cannot_approve_sale_contract, adjusted_price_forces_bgd, no_adjustment_goes_customer_sign,
allocated_null_counts_as_listed_price, sale_contract_bgd_reasons_unchanged, plbs_hdnt_under_net_price_reason (type 5
chèn thẳng DB — unit-level), notification_prefix_hdnt. Activation — signed_hdnt_active_from_sign_date,
hdnt_ignores_other_effective_conditions, expire_on_until_date (lệnh, cả PLBS, hạn = hôm nay còn sống),
command_expires_sale_and_hdnt_by_own_dates (RF5: 4 HĐ chéo mốc), command_activates_signed_hdnt,
activation_expires_old_hrm_hdnt, activation_expires_erp_hdnt_and_unexported_orders (RF2: ERP 7 + 9 + 5 ĐHNT: không phiếu
/ YCXH đã gửi / YCXH Đang tạo / mượn bán / mượn bán status 3; + khác loại giá / khác khách / nháp), activation_rolls_back_with_failure,
conflicts_listed_on_submit. Lệnh chạy in-process bằng `Artisan::call` trong transaction; HĐ thật khác bị đẩy mốc ra 2099
trong transaction (isolateCommand).

## Hồi quy
- `--filter Principle Modules/Assign/Tests/Feature`: trước 44 OK ⇒ sau **61 OK / 323 assertions** (44 + 17 mới).
- `--filter Contract Modules/Assign/Tests`: baseline daff4a9af 618 tests, 6 errors + 2 failures (ContractHthtStepFlowTest +
  ContractProfitAnalysisTest) ⇒ sau **635 tests (618 + 17 mới), 6 errors + 2 failures** — đúng tập cũ (ContractHthtStepFlowTest ×7, ContractProfitAnalysisTest ×1).
- tests/Feature/Rbac CatalogContentTest (3 failures) + CatalogSyncTest (2 errors FK roles.company_id) đỏ Y HỆT khi trả
  sale.php về HEAD ⇒ lỗi có sẵn của dữ liệu rehearsal, không do task này. PermissionCatalogTest OK.

## Files
- Modules/Assign/Services/ContractService.php
- Modules/Assign/Services/PrincipleContractActivationService.php (mới)
- Modules/Assign/Services/ContractNotificationService.php
- Modules/Assign/Transformers/DetailContractResource.php (principle_conflicts)
- app/Console/Commands/Assign/ActivateSignedContractsCommand.php
- app/Support/NotificationMeta.php (nhãn HDNT)
- app/Support/Permissions/Catalog/sale.php
- Modules/Assign/Tests/Feature/PrincipleContractApproveTest.php, PrincipleContractActivationTest.php (mới)

## Lưu ý / tồn
1. **catalog-sync chưa chạy** (cần user cho phép, rehearsal/local). Kiểm quyền không phụ thuộc on_hrm nên BE chạy đúng ngay.
2. Lịch sử `expire` trên HĐNT MỚI (theo chỉ đạo) sẽ hiện nhãn "Hết hiệu lực" (from = to = Có hiệu lực) — dễ hiểu nhầm;
   ghi chú nói rõ "Chuyển Hết hiệu lực do HĐNT này có hiệu lực: …". Nếu muốn nhãn riêng nên thêm action mới (vd
   `principle_replaced`) vào ContractHistory::ACTION_LABELS.
3. "1 HĐNT hiệu lực" chỉ xét HRM status 6 / ERP status 3 (như ERP). HĐNT đang **Gia hạn chờ duyệt (21)** không bị đẩy và
   không nằm trong conflicts ⇒ Task 7 extend-approve nên kiểm lại `activeConflicts` trước khi về 6 (nếu không có thể có
   2 HĐNT hiệu lực).
4. Dưới giá net (type 5) dùng `sale_max_percent` chụp trên dòng HĐ; ERP đọc giá hiện hành lúc HTHT. Type 5 chưa lập được ⇒
   chỉ test mức service.
5. Bước TP áp cho mọi `isPrinciple()` (4–7), brief nói 4/5 — ĐHNT (6/7) Đợt 3 cần chốt lại (cờ tự duyệt ĐHNT).
6. ApprovalCenter `ContractDefinition` vẫn liệt kê người duyệt bước TP theo `PERM_APPROVE_TP` — nếu trung tâm phê duyệt hiện
   HĐNT thì phải rẽ theo `tpPermissionFor` (ngoài phạm vi task; hiện pendingApproval của HĐ vẫn onlySaleTypes).
7. `warnExpiringContracts` (lệnh nhắc sắp hết hạn) vẫn `onlyContracts()` ⇒ HĐNT chưa được nhắc trước hạn.
8. Thanh lý: HĐNT hiện nút "Thanh lý" (isAnnex() false) — không đổi ở task này.
9. Thông báo HĐNT: `type` = `principle_contract_*` + url `/assign/principle-contracts/{id}` — FE/app (Task 8) phải mở
   đúng màn theo type này; icon prefix HDNT ở hrm-client `utils/notificationIcon.js` + TPE_APP chưa khai.
10. Thông báo luồng duyệt dùng DB::afterCommit ⇒ không bắn trong PHPUnit (transaction không commit) — chưa kiểm nội dung
    tin nhắn bằng test.

## Fix round 1 — I1 (commit 6de11e758)
- `ContractHistory::ACTION_PRINCIPLE_REPLACED = 'principle_replaced'`, nhãn "Thay thế HĐNT cũ", màu #6B7280. Nhãn/màu FE đi
  qua nguồn chung này (ContractApprovalFlowFields::labelOf, SystemLogService:363-364) ⇒ không nơi nào khác phải sửa.
- `PrincipleContractActivationService::onActivated`: dòng trên HĐNT MỚI (from = to = 6, note mã chứng từ bị đẩy, meta
  pushed_codes) dùng `principle_replaced`; dòng `expire` giữ trên HĐNT/PLBS HRM cũ thực sự bị chuyển Hết hiệu lực.
  Mục "Lưu ý 2" ở trên đã xử lý xong.
- Test: test_activation_expires_old_hrm_hdnt khẳng định HĐNT mới KHÔNG có `expire`, có đúng 1 `principle_replaced` (6→6,
  labelOf = "Thay thế HĐNT cũ", note chứa mã HĐNT + PLBS cũ); HĐNT cũ + PLBS cũ có `expire`.
  test_activation_expires_erp_hdnt_and_unexported_orders đọc note từ `principle_replaced` + khẳng định không có `expire`.
- RED (service tạm ghi lại 'expire'): PrincipleContractActivationTest 9 tests, 2 failures (2 ca trên). GREEN: OK 9 / 52 assertions.
- PrincipleContractApproveTest OK 8 / 46; `--filter Principle Modules/Assign/Tests/Feature` OK 61 / 329;
  `--filter 'ContractHistoryLog|ContractApprovalHistory|ContractAnnexSupplement|ContractGuaranteeExecutionBase' Modules/Assign/Tests`
  (các test có đọc ContractHistory) OK 31 / 263.

## Follow-up: company scope (commit 462318ea8, trên efc6d0833)
User chốt 03/12/2026: "1 HĐNT hiệu lực mỗi khách + loại giá" chỉ xét **cùng công ty** (khác ERP — ERP không lọc công ty).
- PrincipleContractActivationService: `sameKeyHrm` thêm `company_id = $hdnt->company_id` (NULL chỉ khớp NULL) — dùng chung
  cho onActivated (a) và activeConflicts (kèm activeScope status 6 / 21 từ 6 của Task 7). Thêm `sameKeyErp`
  (type 7, status 3, company_id + customer_id + price_type) dùng cho onActivated (b) và activeConflicts; HĐNT không có
  company_id ⇒ bỏ qua ERP. Comment đầu class + docblock ghi rõ quyết định của user, cách đẩy PLBS/ĐHNT vẫn theo ERP.
- PLBS (type 9) / ĐHNT (type 8) ERP tìm qua `parent_contract_id` của HĐNT ERP đã lọc công ty ⇒ không cần lọc thêm (đã xác nhận
  trong expireErpHdnt). PLBS HRM (type 5) tìm qua root_contract_id của HĐNT HRM đã lọc ⇒ tương tự.
- Hệ id công ty: `firm_contracts.company_id` và `hrm_contracts.company_id` đều là id bảng `companies` (DB gộp). Không có FK
  trên cả 2 cột, nhưng đối chiếu rehearsal: firm_contracts type 7 có company_id 1/2/3/8 (157/269/331/4 dòng), 0 dòng không
  khớp `companies`; HRM so company_id với `current_company_role` (id `companies`).
- Test mới `test_other_company_not_expired_nor_conflicting`: cùng khách + loại giá ở công ty khác (HRM HĐNT + PLBS, ERP
  HĐNT + ĐHNT) không bị chuyển Hết hiệu lực, không có trong activeConflicts, không có trong note principle_replaced; cùng
  công ty vẫn bị đẩy; chiều ngược lại (HĐNT nháp công ty khác) chỉ thấy HĐNT công ty nó.
- RED (service HEAD, chưa lọc công ty): ca mới 1 failure (activeConflicts có cả mã công ty khác). GREEN:
  PrincipleContractActivationTest OK 10 / 63; PrincipleContractExtendTest OK 18 / 125;
  `--filter Principle Modules/Assign/Tests/Feature` OK 80 / 465.
