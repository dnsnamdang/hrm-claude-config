# hrm_contracts readers survey (origin/gop_db). Format: path | what | group | note | Đã xử lý (task 40.3: nhóm 1 hrm-api, ghi cuối dòng)

## hrm-api
Modules/Assign/Entities/Contract/Contract.php · entity (table, relations, selectableForMeeting scope, firm_support_accounting morphOne) · 0  (add scope/relations only) · **Đã xử lý (40.9):** getCanExportAttribute: PLG false; PLBS = Có hiệu lực + HĐ gốc can_export; is_missing_execution_base của PLBS xét gốc · test ✓
Modules/Assign/Http/Controllers/Api/V1/ContractController.php · contract list/filters/show/picker(~829)/attachments · 1 · **Đã xử lý (40.3):** onlyContracts() ở buildListQuery (index+export), pendingApprovalBaseQuery (chờ duyệt + export), forMeeting; filterOptions lọc type=1 · test ✓
Modules/Assign/Services/ContractService.php · CRUD, approval, pending-approval counts, total recalc · 1  (?annex needs own approval flow) · **Đã xử lý (40.3):** warnExpiringContracts onlyContracts(); applyPendingApprovalScope giữ nguyên (lọc ở controller, 40.12 dùng lại cho phụ lục); expireIfOverdue nhận 1 HĐ ⇒ chặn ở lệnh · test ✓
Modules/Assign/Http/Requests/Contract/ContractUpdateRequest.php · reads customer by id · 0
Modules/Assign/Services/ContractHistoryService.php · history log + file names by id · 0
Modules/Assign/Services/ContractPrintService.php · print contract template · 0  (?annex likely own print template) · **Đã xử lý (40.10) Ruling:** không đổi ở 40.10 — in phụ lục (mẫu in, biến SO_PHU_LUC…) thuộc 40.11; không phải báo cáo gom
Modules/Assign/Services/ContractPromotionService.php · promotion/gift of one contract · 0  (?annex promotions) · **Đã xử lý (40.10) Ruling:** không đổi ở 40.10 — đã sửa ở 40.7 (giftRows theo chứng từ + decreased_qty; kiểm thanh lý gộp quà PLBS); không phải báo cáo
Modules/Assign/Transformers/ContractResource.php · list resource (+HTHT flags) · 0  (shape only)
Modules/Assign/Transformers/DetailContractResource.php · detail resource (+HTHT flags) · 0  (shape only)
Modules/Assign/Services/ContractDeliveryPlanService.php · delivery plan + warnings per contract · 1 · **Đã xử lý (40.3):** warn() onlyContracts(); các hàm khác nhận 1 HĐ · test ✓
Modules/Assign/Services/ContractExportProgressService.php · export progress from PXK emplement_contract_id · 2  (sums annex exports into root) · **Đã xử lý (40.10) Ruling:** không đổi ở 40.10 — đã gom ở 40.7 (tab Xuất hàng gốc: annex_groups PLBS Có hiệu lực + effective_qty sau PLG)
Modules/Assign/Services/ContractLegalNoteService.php · legal note on status · 0
Modules/Assign/Services/ContractNotificationService.php · contract notifications · 1  (?no direct query seen, probably expiry/status notices) · **Đã xử lý (40.3):** không đổi — chỉ nhận 1 HĐ do nơi gọi truyền vào, không tự truy vấn danh sách
Modules/Assign/Services/ContractParentImportService.php · parent assembly import, PXK by contract · 2  (?creates PXK with emplement type Contract) · **Đã xử lý (40.9):** không đổi file — bút toán PN cha về HĐ gốc ở ProductExportPostingService::postParentImportAccounting
Modules/Assign/Services/ContractPaymentScheduleService.php · payment schedule + warnings · 1  (?annex may carry own schedule) · **Đã xử lý (40.3):** warn() onlyContracts() (Q7: lịch thu theo HĐ gốc) · test ✓ · **Đã xử lý (40.9):** scheduleTotal(): HĐ gốc = valueAfterAnnexes, phụ lục = giá trị chính nó; summary/submitErrors dùng scheduleTotal; collected() phụ lục = 0; warn giữ onlyContracts · test ✓ (root_schedule_uses_value_after_annexes, payment_warn_skips_plbs)
Modules/Assign/Services/ContractProfitAnalysisService.php · profit analysis of contract · 1  (?annex adjusts profit) · **Đã xử lý (40.3):** không đổi — phân tích 1 HĐ theo id; phụ lục điều chỉnh lợi nhuận để task sau · **(40.10) Ruling:** không đổi — phân tích lợi nhuận 1 chứng từ theo id (PLBS có HTHT riêng); gộp lợi nhuận gốc + phụ lục không có trong spec ⇒ báo user
Modules/Assign/Services/ContractSupportAccountingService.php · HTHT support accounting (firm_support_accounting) · 3 · **Đã xử lý (40.9):** PLBS kế thừa HTHT HĐ gốc: inheritedDepartments() (phòng chính/hỗ trợ + NV + quy chế đè % ĐÃ DUYỆT type 3; gốc chưa duyệt ⇒ giữ quy chế, không lấy Đề xuất), TNDN + 14.2 mặc định theo HTHT gốc · test ✓ (plbs_htht_inherits_root_departments_and_regulation)
Modules/Assign/Services/Accounting/SupportAccountingTrait.php · HTHT helper · 3 · **Đã xử lý (40.9):** không đổi — trait không ghi contractable; HTHT dùng của chính PLBS, bút toán về gốc ở nơi gọi saveAccountDetail
Modules/Assign/Services/DebtLimitService.php · debt limit by contractable type->hrm_contracts · 2 · **Đã xử lý (40.9):** debt(): nhánh hrm_contracts lấy id + COALESCE(root_contract_id,id) của chứng từ người lập ⇒ gộp theo gốc; HĐ không phụ lục y cũ · test ✓ (plbs_export_posting_goes_to_root + DebtLimitServiceTest)
Modules/Assign/Services/ProductExportOverLimitService.php · over-limit check for YCXH hrm type · 3  (?debt part rolls to root) · **Đã xử lý (40.9):** không đổi — công nợ qua DebtLimitService (đã gộp gốc); TP theo department_id PLBS (kế thừa gốc, 40.8)
Modules/Assign/Services/ProductExportRequestPickerService.php · contract picker for YCXH (DB join hrm_contracts) · 3 · **Đã xử lý (40.9):** hrmContracts: join HĐ gốc g; c.type in (1,2), PLBS phải Có hiệu lực, điều kiện trạng thái/hiệu lực/thời hạn xét trên g; không có PLG · test ✓ (picker_lists_effective_plbs_not_plg)
Modules/Assign/Services/ProductExportRequestService.php · YCXH create from HRM contract · 3 · **Đã xử lý (40.9):** không đổi — assertContractCanExport dùng Contract::can_export (đã xử lý: PLG false, PLBS theo gốc) · test ✓
Modules/Assign/Http/Controllers/Api/V1/ProductExportRequestController.php · YCXH API, exists:hrm_contracts rule · 3 · **Đã xử lý (40.9):** câu hỏi "thiếu mốc thực hiện" của PLBS nêu mốc + mã HĐ gốc; is_missing_execution_base của PLBS xét gốc (Contract) · test ✓ (assert is_missing_execution_base)
Modules/Assign/Http/Controllers/Api/V1/ProductExportController.php · PXK, resolves contract type · 3 · **Đã xử lý (40.9):** không đổi — PXK theo YCXH; bút toán về gốc ở ProductExportPostingService
Modules/Assign/Services/ProductExportPostingService.php · PXK posting · 3 · **Đã xử lý (40.9):** postAccounting (20/21/22) + postParentImportAccounting: HĐ phụ lục ⇒ contractable = HĐ gốc (id/mã/người lập/khách) · test ✓ (plbs_export_posting_goes_to_root)
Modules/Assign/Services/WarehouseExportService.php · warehouse export, Contract::find · 3 · **Đã xử lý (40.9):** send(): PXK của YCXH PLBS ⇒ markInProgress HĐ gốc · test ✓ (plbs_warehouse_export_moves_root_in_progress)
Modules/Assign/Transformers/ProductExportRequestResource.php · YCXH resource · 3 · **Đã xử lý (40.9):** không đổi — hiển thị mã chứng từ của phiếu (PLBS hiện mã PLBS)
Modules/Assign/Transformers/ProductExportResource.php · PXK resource · 3 · **Đã xử lý (40.9):** không đổi — như trên
Modules/Assign/Transformers/WarehouseExportRequestResource.php · warehouse export req resource · 3 · **Đã xử lý (40.9):** không đổi — như trên
Modules/Assign/Entities/Warehouse/ContractProductImport.php · belongsTo Contract via emplement_contract_id · 3 · **Đã xử lý (40.9):** không đổi — belongsTo theo id
Modules/Assign/Entities/Warehouse/ProductExport.php · belongsTo Contract · 3 · **Đã xử lý (40.9):** không đổi — belongsTo theo id
Modules/Assign/Entities/Warehouse/ProductExportRequest.php · belongsTo Contract, isHrmContractType · 3 · **Đã xử lý (40.9):** không đổi — belongsTo theo id
Modules/Assign/Entities/Warehouse/WarehouseExportRequest.php · belongsTo Contract · 3 · **Đã xử lý (40.9):** không đổi — belongsTo theo id
Modules/Assign/Entities/Meeting/Meeting.php · belongsTo Contract (contract_id) · 1 · **Đã xử lý (40.3):** không đổi — belongsTo theo contract_id; chặn ở picker + validate
Modules/Assign/Transformers/MeetingResource/MeetingTransformer.php · meeting contract status · 1 · **Đã xử lý (40.3):** không đổi — chỉ hiển thị HĐ đã gắn
Modules/Assign/Http/Requests/Meeting/ValidatesMeetingTarget.php · meeting contract validation selectableForMeeting · 1 · **Đã xử lý (40.3):** kiểm tồn tại thêm onlyContracts() (không gắn phụ lục vào meeting) · chưa test riêng (FormRequest), cùng scope với forMeeting
Modules/Assign/Entities/Quotation.php · hasOne contract by quotation_id · 1  (?quotation_id unique, annexes must keep it null) · **Đã xử lý (40.3):** không đổi — hasOne theo quotation_id: BG đã dùng cho PLBS cũng phải coi là "đã có HĐ" (chặn bỏ chốt / chặn chọn lại), đúng nghĩa
Modules/Assign/Services/SystemLogService.php · contract status list/morph map for logs · 0  (?) · **Đã xử lý (40.10) Ruling:** không đổi — chỉ đọc lịch sử 1 HĐ (hrm_contract_histories) sau cổng xem HĐ; lịch sử phụ lục ghi lên HĐ gốc (40.6)
Modules/Assign/Services/WaitingAssignTaskService.php · only mentions Contract class path (wr_service based) · 0  (?) · **Đã xử lý (40.10) Ruling:** không đổi — chỉ wr_service_contracts + chú thích class HĐ HRM, không truy vấn hrm_contracts
app/Console/Commands/Assign/ActivateSignedContractsCommand.php · activates signed contracts + links PXK · 1 · **Đã xử lý (40.3):** cả 3 lượt quét (4 truy vấn) onlyContracts() · test ✓
app/Http/Middleware/CheckContractEditable.php · status/creator guard by id · 0
Modules/CustomerCare/Services/AssignOtherContractSourceService.php · HRM contract source for assign-other (installation) · 2 · **Đã xử lý (40.10):** popup chỉ HĐ gốc (type 1 — trước lọt PLBS/PLG vì status 6); contractRow nhánh HRM chỉ type 1 (chặn lưu YCGVK/YCLĐBG theo phụ lục); services() gộp dịch vụ HĐ gốc + PLBS Có hiệu lực, bỏ dịch vụ đã giảm (is_decreased) · test ✓ (test_install_and_assign_other_roll_plbs)
Modules/CustomerCare/Services/HandoverContractSourceService.php · handover record contract source/date · 2 · **Đã xử lý (40.10):** BGNT: popup HRM chỉ type 1; SL theo HĐ (hrmSummary) + kiểm chưa xuất hết (pendingProductIds / whereFullyExported) gộp dòng gốc + PLBS Có hiệu lực, SL = qty_needed − decreased_qty (dòng con co theo tỉ lệ cha); contractExists HRM chỉ type 1 · test ✓ (test_handover_acceptance_rolls_plbs_and_decreased_qty)
Modules/CustomerCare/Services/InstallableContractQtyService.php · need_install flag by id · 2 · **Đã xử lý (40.10):** lắp đặt: hrmLines() gộp dòng HĐ gốc + PLBS Có hiệu lực có need_install = 1 (exportedQty / productRows); phiếu + tiến độ vẫn gắn HĐ gốc · test ✓ (productMeta/exportedQty — usedQty chưa chạy được: thiếu cột assembly_requests.hrm_contract_id trên rehearsal)
Modules/CustomerCare/Services/Report/InstallDeliveryRepairReportService.php · leftJoin hc on installation lines · 2 · **Đã xử lý (40.10) Ruling:** không đổi — đọc mã HĐ theo hrm_id của phiếu lắp đặt/giao việc, phiếu nay chỉ gắn HĐ gốc (AssignOther/Assembly contractRow type 1)
Modules/CustomerCare/Services/WrAssignTaskSourceService.php · contract code by id · 2 · **Đã xử lý (40.10) Ruling:** không đổi — chỉ lấy mã HĐ theo hrm_contract_id của YCLĐBG (HĐ gốc)
Modules/CustomerCare/Entities/HandoverAcceptanceRecord/HandoverAcceptanceRecord.php · TYPE_HRM morph const · 2 · **Đã xử lý (40.10) Ruling:** không đổi — hằng morph; biên bản chỉ gắn HĐ gốc (contractExists type 1)
Modules/CustomerCare/Entities/WrAssignTask/AssemblyRequest.php · SOURCE_HRM morph · 2 · **Đã xử lý (40.10) Ruling:** không đổi — hằng morph; phiếu chỉ gắn HĐ gốc
Modules/CustomerCare/Entities/WrAssignTask/AssignOtherRequest.php · SOURCE_HRM morph · 2 · **Đã xử lý (40.10) Ruling:** không đổi — hằng morph; phiếu chỉ gắn HĐ gốc
Modules/Sale/Services/ContractDeliveredQtyService.php · delivered qty per contract · 2 · **Đã xử lý (40.10):** SL đã giao: scopeIds('hrm_contract') = HĐ gốc + PLBS Có hiệu lực (phiếu YCXH/nhập trả/bán mượn của PLBS gộp về gốc); contractLines gộp dòng cha PLBS, SL theo HĐ = qty_needed − decreased_qty · test ✓ (test_delivered_qty_and_handover_record_roll_plbs)
Modules/Sale/Services/HandoverProductRecordSourceService.php · handover product record source · 2 · **Đã xử lý (40.10):** eligibleIds: phiếu của PLBS quy về HĐ gốc; popup + isEligible HRM chỉ type 1 · test ✓ (test_delivered_qty_and_handover_record_roll_plbs)
Modules/Sale/Entities/HandoverProductRecord/HandoverProductRecord.php · TYPE_HRM morph · 2 · **Đã xử lý (40.10) Ruling:** không đổi — hằng morph; biên bản chỉ gắn HĐ gốc
Modules/Human/Services/PrintTemplateService.php · print_template_id column map · 0
Modules/MasterData/Support/ProductNatureDstcCoefficient.php · comment ref to DSTC nature join · 2  (?only cross-ref comment) · **Đã xử lý (40.10) Ruling:** không đổi — chỉ chú thích chép chuỗi JOIN, không đọc hrm_contracts
Modules/Finance/Database/Seeders/AdditionAccountingRequestTestDataSeeder.php · test seeder · 0
Modules/Finance/Database/Seeders/BillAdjustDeptRequestTestDataSeeder.php · test seeder join · 0
Modules/Finance/Database/Seeders/BillIncomeRequestTestDataSeeder.php · test seeder · 0
Modules/Finance/Entities/Account/AccountDetail.php · ledger entry morph to contract · 2 · **Đã xử lý (40.9):** không đổi (Fix round 1: gỡ khối chuyển id ở hàm dùng chung saveAccountDetail) — các writer tự truyền HĐ gốc
Modules/Finance/Entities/BillAdjustDept/BillAdjustDept.php · debt adjustment morph contract · 1  (?) · **Đã xử lý (40.3):** không đổi — morph theo id phiếu đã lưu
Modules/Finance/Entities/BillIncomeRequest/BillIncomeRequest.php · receipt request morph · 1  (?) · **Đã xử lý (40.3):** không đổi — morph theo id phiếu đã lưu
Modules/Finance/Entities/BillIncomeRequest/BillIncomeRequestDetail.php · receipt line contract morph · 1 · **Đã xử lý (40.3):** không đổi — morph theo id phiếu đã lưu
Modules/Finance/Entities/BillPaymentRequest/BillPaymentRequest.php · payment request morph · 1  (?) · **Đã xử lý (40.3):** không đổi — morph theo id phiếu đã lưu
Modules/Finance/Entities/BillPaymentRequest/BillPaymentRequestDetail.php · payment line contract morph · 1 · **Đã xử lý (40.3):** không đổi — morph theo id phiếu đã lưu
Modules/Finance/Entities/BorrowSell/BorrowSell.php · borrowed sale search by contract code · 3 · **Đã xử lý (40.9):** không đổi — tìm theo mã
Modules/Finance/Entities/BorrowSellRequest/BorrowSellRequest.php · borrowed sale req contract code · 3 · **Đã xử lý (40.9):** không đổi — tìm theo mã
Modules/Finance/Entities/Contract/FirmContract.php · Finance firm contract entity (mentions HRM type) · 0  (?) · **Đã xử lý (40.10) Ruling:** không đổi — entity HĐ hãng, hrm_contracts chỉ trong chú thích
Modules/Finance/Entities/ProductImport/ProductImport.php · import (sale return) linked to HRM contract · 3  (?) · **Đã xử lý (40.9):** không đổi — bút toán về gốc ở ProductImportService::postingContract
Modules/Finance/Entities/ProductImportRequest/ProductExportRequest.php · sale-return data from hrm_contracts · 3 · **Đã xử lý (40.9):** không đổi — đọc theo id YCXH
Modules/Finance/Entities/ServiceAccounting/ServiceAccounting.php · service accounting cost via HRM source · 3 · **Đã xử lý (40.9):** không đổi — HTDV gắn chính PLBS (HTHT riêng)
Modules/Finance/Entities/ServiceAccountingRequest/ServiceAccountingRequest.php · morph contractable incl Contract · 3 · **Đã xử lý (40.9):** không đổi — như trên
Modules/Finance/Entities/WarehouseImportRequest/WarehouseImportRequest.php · belongsTo Contract (return) · 3 · **Đã xử lý (40.9):** không đổi — belongsTo theo id
Modules/Finance/Http/Controllers/V1/ProductImportRequestController.php · contract code lookup type 21 · 3 · **Đã xử lý (40.9):** không đổi — tra mã HĐ theo id
Modules/Finance/Http/Controllers/V1/ServiceAccountingRequestController.php · filter contractable_type Contract · 3 · **Đã xử lý (40.9):** không đổi — lọc theo contractable_type
Modules/Finance/Providers/FinanceServiceProvider.php · morphMap comment (HRM contract intentionally excluded) · 0
Modules/Finance/Services/BillAdjustDeptFastPickService.php · debt adjustment fast-pick (DB hrm_contracts) · 1 · **Đã xử lý (40.3):** customerContracts: nhánh hrm thêm type=1 · test ✓
Modules/Finance/Services/BillAdjustDeptLookupService.php · debt adjustment popup lookup · 1 · **Đã xử lý (40.3):** không đổi — chi tiết 1 HĐ đã chọn (công nợ/NVKD), không liệt kê
Modules/Finance/Services/BillAdjustDeptPickerService.php · debt adjustment picker · 1 · **Đã xử lý (40.3):** customerContractQueries nhánh hrm thêm type=1 · test ✓
Modules/Finance/Services/BillIncomeDebtService.php · receipt: debt of contract · 2 · **Đã xử lý (40.9):** không đổi — picker thu tiền chỉ HĐ gốc (40.3), bút toán phụ lục nay ghi về gốc ⇒ công nợ HĐ gốc đã gồm PLBS
Modules/Finance/Services/BillIncomeReportLookupService.php · receipt report lookup · 2  (?lookup of contracts vs ledger) · **Đã xử lý (40.10) Ruling:** không đổi — không truy vấn hrm_contracts (chỉ chú thích; popup HĐ dùng BillIncomeRequestService đã lọc type 1 ở 40.3)
Modules/Finance/Services/BillIncomeRequestService.php · receipt request contract picker/statuses · 1 · **Đã xử lý (40.3):** searchSellContracts nhánh hrm thêm type=1 (mọi usage: thu tiền / YC ĐC công nợ / hạch toán bổ sung / báo có) · test ✓
Modules/Finance/Services/BillPaymentCustomerContractSource.php · payment picker customer contracts · 1 · **Đã xử lý (40.3):** union nhánh hrm thêm type=1 · test ✓
Modules/Finance/Services/BillPaymentDebtService.php · payment: debt of contract · 2 · **Đã xử lý (40.9):** không đổi — như trên
Modules/Finance/Services/BillPaymentRequestService.php · payment request contracts · 1 · **Đã xử lý (40.3):** không đổi — không truy vấn hrm_contracts (nguồn là firm_contracts / BillPaymentCustomerContractSource)
Modules/Finance/Services/BillProductivitySettlementQuarterCalculator.php · settlement quarter calc (TYPE_HRM_CONTRACT) · 1 · **Đã xử lý (40.3):** không đổi — contractRows lấy theo id từ bút toán (Q7: bút toán ở HĐ gốc)
Modules/Finance/Services/BonusContractReport/BonusContractReportService.php · bonus per contract · 1 · **Đã xử lý (40.3):** không đổi — báo cáo dẫn từ bút toán (join theo contractable_id), không liệt kê HĐ; xem lo ngại trong report 40.3
Modules/Finance/Services/BonusEmployee/BonusEmployeeReportService.php · bonus per employee, join h · 1 · **Đã xử lý (40.3):** không đổi — leftJoin theo contractable_id của quyết toán, không liệt kê HĐ
Modules/Finance/Services/BonusMonthReport/BonusMonthReportService.php · bonus per month, join h · 1 · **Đã xử lý (40.3):** không đổi — leftJoin theo contractable_id của quyết toán/bút toán, không liệt kê HĐ
Modules/Finance/Services/BorrowSell/BorrowSellPostingService.php · borrowed sale posting · 3 · **Đã xử lý (40.9):** postAccounting: HĐ HRM là phụ lục ⇒ contractable_* = HĐ gốc (HTHT vẫn của PLBS), khuôn WrAccountingServicePostingService · test ✓ (sale_return_and_borrow_sell_postings_of_plbs_go_to_root)
Modules/Finance/Services/BorrowSell/BorrowSellService.php · borrowed sale, table by source · 3 · **Đã xử lý (40.9):** không đổi
Modules/Finance/Services/BorrowSellRequest/BorrowSellRequestService.php · borrow req, DB hrm_contracts · 3 · **Đã xử lý (40.9):** searchContracts nhánh HĐ HRM: Contract::whereSelectableContractOrPlbs (HĐ; PLBS Có hiệu lực + gốc hợp lệ như picker YCXH; không PLG) · test ✓ (service_accounting_and_borrow_sell_pickers_list_plbs_not_plg)
Modules/Finance/Services/BorrowSellRequest/BorrowSellRequestSourceService.php · borrow req source · 3 · **Đã xử lý (40.9):** không đổi — snapshot theo id
Modules/Finance/Services/BorrowSellReturnProductImportAccountingService.php · borrow return import posting · 3 · **Đã xử lý (40.9):** không đổi file — bút toán về gốc ở ProductImportService::postingContract
Modules/Finance/Services/CustomerDebt/CustomerDebtAggregator.php · customer debt, table map · 2 · **Đã xử lý (40.10) Ruling:** không đổi — gom từ account_details theo contractable; bút toán PLBS đã ghi về HĐ gốc từ 40.9 (test plbs_export_posting_goes_to_root) ⇒ tự gộp; describeContracts tra mã theo id gốc
Modules/Finance/Services/CustomerDebt/CustomerDebtCompareReportService.php · debt compare report · 2 · **Đã xử lý (40.10) Ruling:** không đổi — như CustomerDebtAggregator (sổ 131 theo contractable đã về gốc)
Modules/Finance/Services/DeliveryRequestService.php · delivery request contract picker (CONTRACT_HRM, EXPORTABLE_STATUSES) · 1  (?delivery of annex goods may be annex-own) · **Đã xử lý (40.3):** searchContracts nguồn CONTRACT_HRM thêm type=1 · test ✓ (xem lo ngại: giao hàng của PLBS) · **Đã xử lý (40.9):** searchContracts nguồn HĐ HRM mở lại PLBS (type 1 hoặc PLBS có gốc Có hiệu lực/Đang thực hiện), PLG không (ruling 40.3) · test ✓ (NoLeak test_delivery_request_picker_excludes_plg)
Modules/Finance/Services/FirmContractServiceAccountingPostingService.php · service accounting posting · 3 · **Đã xử lý (40.9):** không đổi — HTHT theo chứng từ của phiếu (PLBS riêng); bút toán về gốc ở ServiceAccountingService
Modules/Finance/Services/MonitorContractImplement/MonitorContractReportService.php · contract implementation monitor · 2 · **Đã xử lý (40.10) Ruling:** không đổi — union 3 nguồn, gộp ở HrmContractSource
Modules/Finance/Services/MonitorContractImplement/Sources/HrmContractSource.php · monitor source, 1 row/contract · 2 · **Đã xử lý (40.10):** chỉ dòng HĐ gốc (type 1); familyTotals() tính dòng hàng/xuất/dự phòng theo từng chứng từ (gốc + PLBS Có hiệu lực tới end_date) rồi cộng về gốc; Giá trị HĐ = gốc + Σ PLBS − Σ PLG Có hiệu lực tới end_date; DSTC theo HĐ − SL giảm PLG × giá TC (+ dự phòng); lọc mã HĐ khớp mã gốc hoặc mã phụ lục; sổ cái giữ khoá c.id (đã về gốc từ 40.9) · test ✓ (test_monitor_rolls_plbs_into_root, test_revenue_plg_negative_in_effective_period, test_monitor_without_annex_unchanged)
Modules/Finance/Services/ProductImportAccountingService.php · import accounting (settlement comment) · 3  (?) · **Đã xử lý (40.9):** isSettled(): quyết toán xét trên HĐ gốc (rootId) · test ✓ (sale_return_of_plbs_checks_settlement_on_root)
Modules/Finance/Services/ProductImportRequestService.php · import request, guardSaleReturnHrmContract · 3 · **Đã xử lý (40.9):** guardSaleReturnHrmContract: quyết toán xét trên HĐ gốc (query root_contract_id), HTHT vẫn của chính PLBS · chưa test riêng
Modules/Finance/Services/RevenueStandardContract/HrmContractSource.php · standard revenue source · 2 · **Đã xử lý (40.10):** findHeader mã phụ lục ⇒ HĐ gốc; additionAnnexes() mỗi PLBS Có hiệu lực 1 khối (HTHT riêng); reductionAnnexes() mỗi PLG Có hiệu lực 1 khối (SL giảm × giá dòng cha, DV giảm cả khoản, spa theo HTHT cha — số dương, tổng HĐ trừ); returns gộp gốc + PLBS · test ✓ (test_revenue_standard_lists_plbs_and_plg_blocks)
Modules/Finance/Services/RevenueStandardContract/RevenueStandardContractPicker.php · picker of contracts for std revenue report · 1  (?lists only roots, report rolls up) · **Đã xử lý (40.3):** contracts() nhánh hrm thêm type=1 · test ✓
Modules/Finance/Services/RevenueStandardContract/RevenueStandardContractService.php · standard revenue per contract · 2 · **Đã xử lý (40.10):** build() nhánh HRM trả addition_annexs / annexs từ HrmContractSource · test ✓
Modules/Finance/Services/SaleByProductReportService.php · sales-by-product join on PXK emplement_contract_id · 3  (?joined via export doc, could roll to root) · **Đã xử lý (40.10):** 3 nhánh + lọc mã: chứng từ HRM của phiếu (hcd) quy về HĐ gốc (hc) ⇒ dòng bán của PLBS hiện/lọc theo mã HĐ gốc; ĐMGG vẫn theo dòng chứng từ. Ruling: PLG không có dòng âm ở báo cáo này — báo cáo dựng từ phiếu xuất thực, PLG chỉ giảm phần CHƯA xuất · test ✓ (test_sale_by_product_shows_plbs_under_root_code)
Modules/Finance/Services/SaleReturnProductImportAccountingService.php · sale-return accounting · 3 · **Đã xử lý (40.9):** không đổi file — bút toán về gốc ở ProductImportService::postingContract
Modules/Finance/Services/ServiceAccounting/HrmContractServiceAccountingSource.php · service accounting source/flags · 3 · **Đã xử lý (40.9):** pickerQuery dùng Contract::whereSelectableContractOrPlbs; assertBase chặn PLG + PLBS có gốc không can_export · test ✓ (service_accounting_and_borrow_sell_pickers_list_plbs_not_plg)
Modules/Finance/Services/ServiceAccountingRequestService.php · service accounting request · 3 · **Đã xử lý (40.9):** không đổi — nguồn qua HrmContractServiceAccountingSource
Modules/Finance/Services/ServiceAccountingService.php · service accounting · 3 · **Đã xử lý (40.9):** nhánh HĐ HRM: chứng từ là phụ lục ⇒ contractable bút toán = HĐ gốc · HrmContractServiceAccountingPostingTest xanh, chưa ca PLBS riêng
Modules/Finance/Services/WrAccountingService/WrAccountingServicePostingService.php · WR service accounting (comment ref) · 3  (?) · **Đã xử lý (40.9):** không đổi — HĐ dịch vụ BH-SC, không phải hrm_contracts
Modules/Finance/Transformers/BorrowSellRequestResource/BorrowSellRequestDetailResource.php · borrow req detail · 3 · **Đã xử lý (40.9):** không đổi — hiển thị
Modules/Finance/Transformers/BorrowSellRequestResource/BorrowSellRequestListResource.php · borrow req list · 3 · **Đã xử lý (40.9):** không đổi — hiển thị
Modules/Finance/Transformers/BorrowSellRequestResource/BorrowSellRequestPrintResource.php · borrow req print · 3 · **Đã xử lý (40.9):** không đổi — hiển thị
Modules/Finance/Transformers/BorrowSellResource/BorrowSellDetailResource.php · borrow detail · 3 · **Đã xử lý (40.9):** không đổi — hiển thị
Modules/Finance/Transformers/BorrowSellResource/BorrowSellListResource.php · borrow list · 3 · **Đã xử lý (40.9):** không đổi — hiển thị
Modules/Finance/Transformers/WarehouseImportRequestResource.php · return import req resource · 3 · **Đã xử lý (40.9):** không đổi — hiển thị

## ERP TanPhatDev app/ (resources/views/warehouse/warehouse_export_requests/show.blade.php also references HRM contract - view, group 3)
app/Model/Assign/HrmContract.php · ERP read-only model of hrm_contracts (morph target) · 0  (add type scope if ERP lists it)
app/Model/Hrm/HrmContract.php · ERP read-only model (morph target) · 0
app/Providers/AppServiceProvider.php · morphMap Contract -> HrmContract · 0
app/Model/Warehouse/ExportModel.php · isHrmContractExportType (loai 20/21) · 3
app/Model/Warehouse/ProductExport.php · belongsTo HrmContract via emplement_contract_id · 3
app/Model/Warehouse/ProductExportRequest.php · belongsTo HrmContract · 3
app/Model/Warehouse/WarehouseExportRequest.php · belongsTo HrmContract · 3
app/Model/Warehouse/WarehouseImport.php · is_hrm_contract_import attr · 3
app/Http/Controllers/Warehouse/ProductExportRequestsController.php · YCXH 20/21/22 link to HRM · 3
app/Http/Controllers/Warehouse/ProductExportsController.php · PXK 20/21 HRM contract · 3
app/Http/Controllers/Warehouse/WarehouseExportRequestsController.php · reject/skip transfer for HRM export · 3
app/Http/Controllers/Warehouse/WarehouseExportsController.php · reject PXK for HRM contract · 3
app/Http/Controllers/Warehouse/WarehouseTransfersController.php · reject transfer for HRM contract · 3
app/Model/Sale/ServiceAccounting.php · scopeExcludeHrmContract (ERP hides HRM) · 0
app/Model/Sale/ServiceAccountingRequest.php · scopeExcludeHrmContract · 0
app/Http/Controllers/Sale/ServiceAccountingController.php · excludeHrmContract · 0
app/Http/Controllers/Sale/ServiceAccountingRequestController.php · excludeHrmContract · 0
app/Http/Controllers/HomeController.php · dashboard count excludeHrmContract · 0
