# Bảng kiểm nơi đọc `hrm_contracts` — chặn HĐ nguyên tắc (type 4–7) lọt vào HĐ bán (Đợt 1, task 1)

Nguồn kiểm: `git grep` trên worktree `wt-hop-dong-nguyen-tac/hrm-api` (= origin/gop_db), bỏ Tests/Seeders/Migrations. Khuôn: `HRM/.plans/hop-dong/phase40-bang-kiem-noi-doc-hrm-contracts.md`.
Loại chứng từ: 1 HĐ bán · 2 PLBS · 3 PLG (đã có) · 4 HĐNT · 5 PLBS HĐNT · 6 ĐHNT · 7 PLG ĐHNT (mới, chung bảng).
Hằng mới: `Contract::SALE_TYPES = [1,2,3]`, `Contract::PRINCIPLE_TYPES = [4,5,6,7]`, `scopeOnlySaleTypes()` (qualify tên bảng, an toàn khi JOIN).

Kết luận chính: Phase 40 đã đổi hầu hết nơi sang lọc DƯƠNG (`type = 1`, `type IN (1,2)`, `whereSelectableContractOrPlbs`) nên HĐNT không lọt tự nhiên. Chỉ 5 nơi không lọc `type` (hoặc đi đường vòng) ⇒ đã thêm `onlySaleTypes()`.

Cột quyết định: **Chỉ HĐ bán** (thêm/giữ lọc) · **Tính cả NT** (để nguyên) · **Chỉ ĐHNT về sau** (để nguyên, Đợt 3/5 mở rộng tường minh).

## A. Phải lọc — ĐÃ SỬA (5 nơi)
| Nơi | Đang lọc | Quyết định | Lý do / xử lý |
|---|---|---|---|
| `Assign/Services/ContractViewScope::scopedQuery()` (gốc của `visibleQuery`, dùng cho index/show/HTHT/in/phụ lục) | không lọc type | Chỉ HĐ bán | thêm `onlySaleTypes()` ⇒ mọi đường đi qua phạm vi xem HĐ không thấy NT |
| `ContractViewScope::visibleQuery()` nhánh có quyền xem giá (dựng lại `Contract::query()`) | không lọc type | Chỉ HĐ bán | nhánh này bỏ qua scopedQuery ở phần ngoài ⇒ thêm `onlySaleTypes()` riêng (bắt được bằng test show) |
| `ContractViewScope::findViewable()` nhánh cấp truy cập (`Contract::with()->find`) | không lọc | Chỉ HĐ bán | id NT ⇒ 404 thay vì 200/403 |
| `ContractController::pendingApprovalBaseQuery()` (HĐ chờ duyệt + xuất file) | không lọc type (cố ý gộp PLBS/PLG, 40.12b) | Chỉ HĐ bán | `onlySaleTypes()`; HĐNT chờ duyệt thuộc màn riêng của Đợt sau |
| `ApprovalCenter/Definitions/Assign/ContractDefinition::pendingQuery()` | `status IN PENDING` | Chỉ HĐ bán | `onlySaleTypes()` — Trung tâm phê duyệt không lẫn HĐNT |
| `Assign/Http/Controllers/Api/V1/ProductExportRequestController` rule `emplement_contract_id` (YCXH loại 20/21) | `exists:hrm_contracts,id` | Chỉ HĐ bán | `Rule::exists(...)->whereIn('type', SALE_TYPES)` (picker đã lọc, đây là chặn API gọi thẳng) |

## B. Đã lọc dương từ Phase 40 — tự an toàn (không đổi)
| Nơi | Điều kiện hiện có |
|---|---|
| `ContractController::buildListQuery` (index + export), `forMeeting`, `filterOptions` (project scope), parent picker | `onlyContracts()` / `type = 1` |
| `ValidatesMeetingTarget` | `onlyContracts()->selectableForMeeting()` |
| `ContractAnnexController` (index/export/filter/parentOptions) | `onlyAnnexes()` (type 2,3) |
| `ContractService` (warnExpiring, annex helpers 1451/1468/1995), `ContractDeliveryPlanService::warn`, `ContractPaymentScheduleService::warn`, `ActivateSignedContractsCommand` | `onlyContracts()` / `onlyAnnexes()` |
| `ProductExportRequestPickerService::hrmContracts` | `c.type IN (1,2)`, `g.type = 1` |
| `Contract::whereSelectableContractOrPlbs` (BorrowSellRequestService:757, HrmContractServiceAccountingSource:314) | `type = 1` hoặc PLBS hợp lệ |
| `DeliveryRequestService` (picker HRM) | `type = 1` hoặc PLBS |
| `BillIncomeRequestService::searchSellContracts` (:501), `BillPaymentCustomerContractSource` (:85), `BillAdjustDeptPickerService` (:381), `BillAdjustDeptFastPickService` (:76) | `type = 1` |
| `MonitorContractImplement/Sources/HrmContractSource` (báo cáo theo dõi thực hiện HĐ) | `c.type = 1` (+ PLBS/PLG theo gốc, chỉ type 2/3) |
| `RevenueStandardContract/RevenueStandardContractPicker` (:94) / `HrmContractSource` | `type = 1`; PLBS/PLG theo `root_contract_id` |
| `CustomerCare/AssignOtherContractSourceService`, `HandoverContractSourceService`, `Sale/HandoverProductRecordSourceService` | `type = 1` |
| `DetailContractResource` danh sách phụ lục | `onlyAnnexes()` |

## C. Đọc theo id / join theo chứng từ đã có — không phải danh sách, để nguyên
Quyết định **Chỉ ĐHNT về sau** (Đợt 3/5 xét khi ĐHNT có PXK/thu chi):
`DebtLimitService`, `CustomerDebtAggregator`, `BonusContract/BonusEmployee/BonusMonthReport` (join `hrm_contracts h` theo contractable_id), `SaleByProductReportService` (join theo PXK/gốc), `InstallableContractQtyService`, `InstallDeliveryRepairReportService`, `WrAssignTaskSourceService`, `ContractDeliveredQtyService`, `BorrowSell*`/`BorrowSellRequest*` (đọc mã theo id), `ProductImportRequest*`/`ProductExportRequest` Finance (đọc mã theo emplement_contract_id), `ContractExportProgressService`, `ContractPromotionService`, `ContractHistoryService`, `ContractPrintService`, `ContractNotificationService`, middleware `CheckContractEditable`/`CheckContractNotPlg`, `SystemLogService`, ApprovalCenter demo-data (Settlement/BorrowSell Definitions chỉ lấy 1 dòng mẫu).
Lý do: chỉ chạm khi đã có chứng từ gắn (PXK, phiếu thu…) vào id HĐNT; Đợt 1 chưa tạo được nên không lọt. Tính cả NT khi Đợt 3/5 cho phép.

## D. Không liên quan
`Decision/*`, `Payroll/*`, `Human/*`, `Timesheet/TpContractService` = hợp đồng lao động / khác, không đọc `hrm_contracts`.

## Test
`Modules/Assign/Tests/Feature/PrincipleNoLeakTest.php` (10 ca): index, chờ duyệt, forMeeting, show (404), Trung tâm phê duyệt, picker YCXH, picker thu tiền/ĐNTT, picker điều chỉnh công nợ, picker đề nghị giao hàng + DSTC, báo cáo theo dõi thực hiện HĐ. RED ban đầu 3 ca lọt thật (chờ duyệt, show, Trung tâm phê duyệt) + 1 ca bắt thêm nhánh `visibleQuery` có quyền xem giá.

## E. Cột "type 5" — PLBS HĐNT (Đợt 2, task 10, 04/12)
Nguồn: `git grep -n "onlyAnnexes()\|TYPE_PLBS\b\|isPlbs()\|TYPE_PLG\b"` (Modules app, bỏ Tests) trên HEAD a04999959. Helper mới ở `Contract`: `isPlbsHdnt()`, `isSupplementAnnex()` (type 2|5), `annexTypesOfRoot($root)` (HĐNT ⇒ [5], còn lại ⇒ [2,3]). `onlyAnnexes()` = type IN (2,3) nên **mặc định không nhận 5** (chặn lọt). Quy ước: **Giữ** = không nhận type 5, đúng ý; **Task N** = sẽ đổi ở task đó.

| Nơi | Điều kiện hiện có | Type 5 | Ghi chú |
|---|---|---|---|
| `ContractAnnexController` (index/export/filterOptions/parentOptions, show), `ContractAnnexResource` | `onlyAnnexes()`, types [2,3] | Giữ | PLBS HĐNT xem ở tab Phụ lục của HĐNT, không ở `/assign/contract-annexes` (plan §Đợt 2) |
| `ContractAnnexController` store/update PLG (`assertCanCreateAnnex(..., PLG)`) | PLG cha ∈ {1,2} | Giữ | PLG không lập trên HĐNT / PLBS HĐNT (PLG ĐHNT = Đợt 4); test Task 11 |
| `ContractAnnexValueService` (giá trị sau phụ lục) | `onlyAnnexes()` | Giữ | type 5 không có giá trị sau phụ lục; accessor trả null cho `isPrinciple()` |
| `Contract::scopeWithValueAfterAnnexes`, `familyDocumentIds`, `whereSelectableContractOrPlbs` | type 1 / PLBS(2) | Giữ | đã có ca no-leak (task 10) |
| `ContractService` 1591 `assertNoEffectiveAnnex`, 1608 đóng theo HĐ gốc (`onlyAnnexes()`) | onlyAnnexes | Task 15 | đóng/hết hạn HĐNT phải kéo PLBS HĐNT; `expireChildren` đã xử lý hết hiệu lực |
| `ContractService` ~2197 thanh lý | `isHdnt() ? type 5 : onlyAnnexes()` | Đã nhận 5 (task 9) | |
| `ContractService::createFromQuotation` nhánh `$parent` (180, 235, 339-341) | `TYPE_PLBS` | Task 11 | thêm nhánh cha HĐNT ⇒ `TYPE_PLBS_HDNT` |
| `ContractService` 684, 750 (`isPlbs()` kế thừa gốc, mẫu in) | PLBS | Task 11 | dùng `isSupplementAnnex()` |
| `ContractAnnexService` 81-82 (map mẫu in), 118-124 `assertParentState`, 153 | type 2/3 | Task 11 | PLBS HĐNT chỉ cha type 4; PLBS (2) chỉ cha type 1 (giữ) |
| `ContractAnnexService` 296 (`$parent->isPlbs()` PLG trên PLBS) | PLBS | Giữ | PLG không trên type 5 |
| `ContractController` 1240-1245 (xoá PLBS: nhãn "Đã xoá phụ lục bổ sung") | `isPlbs()` | Task 11 | `isSupplementAnnex()` |
| `ContractController` 216 (tổng PLG âm) | PLG | Giữ | |
| `ContractUpdateRequest` 203 | PLBS | Task 11 | rule sửa PLBS HĐNT |
| `ContractResource` 129-130, `DetailContractResource` 557-558, 572-573 (cờ `is_can_create_plbs`, danh sách phụ lục) | PLBS / onlyAnnexes | Task 11 | màn HĐNT cần danh sách `annexTypesOfRoot` |
| `ContractDefinition::INBOX_TYPES` (Trung tâm phê duyệt) | [1,2,3,4] | Task 12 | thêm 5 khi luồng duyệt PLBS HĐNT mở |
| `ProductExportRequestPickerService` 194, `ProductExportRequestController` 1674 | type IN (1,2) / `isPlbs()` | Giữ | YCXH không xuất theo PLBS HĐNT (Đợt 3 xét) |
| `DeliveryRequestService` 137, `RevenueStandardContract/HrmContractSource` 113-125, `MonitorContractImplement/HrmContractSource` 116-135, `HandoverContractSourceService` 456, `ContractExportProgressService` 232, `ContractPromotionService` 441, `ContractSupportAccountingService` 314, `HrmContractServiceAccountingSource` 63 | `TYPE_PLBS` / `isPlbs()` | Giữ | luồng xuất / thu / bàn giao / KM / HTDV của HĐ bán — HĐNT chưa có |
| `CheckContractNotPlg` (middleware) | `TYPE_PLG` | Giữ | |

Test: `PrincipleNoLeakTest::test_plbs_hdnt_does_not_leak_into_sale_annex_flows` (dòng type 5 Có hiệu lực cùng KH, kể cả 1 dòng trỏ ngược `root_contract_id` = HĐ bán): `/assign/contract-annexes`, `familyDocumentIds`, `whereSelectableContractOrPlbs`, `withValueAfterAnnexes`, picker YCXH — không thấy id type 5.
