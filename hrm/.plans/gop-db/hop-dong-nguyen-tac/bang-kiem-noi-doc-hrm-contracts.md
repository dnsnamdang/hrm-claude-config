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

## F. Cột "type 6" — ĐHNT (Đợt 3, task 17, 05/12)
Nguồn: `git grep -n "isAnnex()" -- Modules app ':!*Tests*'` (35 dòng = 34 chỗ gọi + định nghĩa) + `onlyContracts()` / `TYPE_CONTRACT` / `type IN (1,2)` / `SALE_TYPES`
trong luồng xuất, lệnh lịch, HTHT, in — trên HEAD `1c2f2a37d`. Kiểm DB rehearsal 05/12: `hrm_contracts` chỉ có type 1/2/3 (0 dòng type 6) và
chưa có đường lập type 6 (Task 19) ⇒ đổi `isAnnex()` không chạm dữ liệu thật trước Task 19.

Helper đổi ở `Contract` (task 17): `isAnnex()` = type ∈ {2, 3, 5, 7} (trước: mọi loại trừ 1, 4 ⇒ 6 bị coi là phụ lục); `usesAllocatedPrice()` gồm 6;
`detailUrl()` 6 ⇒ `/assign/principle-orders/{id}`; `annexTypesOfRoot(ĐHNT)` ⇒ `[]` (Đợt 4 ⇒ `[7]`); mới `principleRoot()` (4 ⇒ chính nó, 5 ⇒ root, 6 ⇒ parent).

Quy ước: **Như HĐ gốc** = sau khi đổi helper, ĐHNT đi nhánh HĐ gốc và đó là hành vi đúng · **Giữ chặn** = ĐHNT vẫn không vào (lọc dương / điều kiện
khác chặn) · **Task N** = task sau sửa/chốt; hiện tại vô hại vì chưa có ĐHNT nào.

### F1. Chỗ gọi `isAnnex()` (34)
| Nơi | Trước (6 = phụ lục) | Sau task 17 (6 = gốc) | Quyết định |
|---|---|---|---|
| `Contract::getCanExportAttribute` 119 (`!$root->isAnnex()` của PLBS) | — | — | Không liên quan (gốc của PLBS bán luôn type 1). ĐHNT rơi nhánh chung: xuất được khi 6/19 + `effective_date` |
| `Contract::getValueAfterAnnexesAttribute` 248 | null | null (vế `isPrinciple()`) | Giữ chặn |
| `ContractController::printData` 552 / 555 (mode annex/contract) | in mode annex, chặn mode contract | in mode contract (lời văn mẫu HĐNT chép sang), chặn mode annex | Như HĐ gốc (in mở) — FE `isContractAnnex(6)` = false khớp |
| `ContractController::confirmSigned` 1702 (câu báo) | "phụ lục" | "hợp đồng" | Như HĐ gốc; ĐHNT không có bước KH ký (Task 20) nên không tới |
| `ContractAnnexService::destroyAnnex` 443 | xoá như phụ lục (ghi `annex_deleted` lên HĐNT) | 404 "Không tìm thấy phụ lục" | Giữ chặn — ĐHNT không xoá qua lối phụ lục |
| `ContractExportProgressService::effectivePlbs` 227 | rỗng | truy PLBS (type 2) theo root = ĐHNT ⇒ rỗng | Như HĐ gốc — **Task 22 đã xét: không đổi** (PLBS rỗng đúng; `_price` = `unit_price_after_discount` = giá HĐNT) |
| `ContractNotificationService` 171 / 181 (câu Đóng / Có hiệu lực), 354 `typeOf` | "phụ lục", `contract_annex_*` | "hợp đồng", `contract_*` | **Task 20** (`prefixOf` `[DHNT]`, nhãn "Đơn hàng nguyên tắc", type thông báo) |
| `ContractPaymentScheduleService::scheduleTotal` 79 | `total_after_vat` | `valueAfterAnnexes(ĐHNT)` = tổng ĐHNT (không có PLBS/PLG type 2/3) | Như HĐ gốc (câu 5: ĐHNT có tiến độ TT) |
| `ContractPaymentScheduleService::collected` 87 | luôn 0 | đọc bút toán thu theo id ĐHNT | Như HĐ gốc; thu tiền ĐHNT mở ở **Đợt 5** (picker thu tiền vẫn giữ chặn — ca NoLeak) |
| `ContractPrintService::render` 90 / 92 / 137 (SO_PHU_LUC, SO_HOP_DONG = mã gốc, biến phụ lục) | biến phụ lục; SO_HOP_DONG = mã chính ĐHNT (`rootContract()` = chính nó khi root NULL) | biến HĐ | Như HĐ gốc (in mở) |
| `ContractPromotionService::liquidateBlockMessage` 439 | chỉ quà chính nó | + quà PLBS (type 2) root = ĐHNT ⇒ không có | Như HĐ gốc — **Task 22 đã xét: không đổi** (ĐHNT không có PLBS type 2; quà ĐHNT chặn thanh lý như HĐ bán) |
| `ContractService::destroy` 132 | `destroyAnnex` (sai: ghi `annex_deleted` lên HĐNT) | `deleteRows` (xoá hẳn như HĐ bán) | Như HĐ gốc — đúng Task 19 "xoá hẳn như HĐ bán (`destroy` nhánh HĐ gốc sau Task 17)" |
| `ContractService::submit` 1284 (`assertImplementsComplete`) | bỏ kiểm | kiểm % phòng thực hiện | Như HĐ gốc (HTHT phòng/NV chép HĐNT — Task 19) |
| `ContractService::submit` 1297 (`executionTermsErrors` + KHGH + TĐTT) | bỏ thời hạn thực hiện | kiểm cả thời hạn thực hiện | **Task 20** (ĐHNT: KHGH + TĐTT như HĐ bán, KHÔNG thời hạn thực hiện) |
| `ContractService::submit` 1314 (`assertSubmittable` phụ lục) | kiểm luật phụ lục trên HĐNT | bỏ | Như HĐ gốc; Task 20 thêm `PrincipleOrderService::assertParentActive` (HĐNT của đơn còn Có hiệu lực, khoá dòng HĐNT trong transaction) — KHÔNG phải `assertCanCreate` (cập nhật theo final review M6) |
| `ContractService::assertNoEffectiveAnnex` 1615 | return | truy `annexTypesOfRoot(ĐHNT)` = [] ⇒ không chặn | Như HĐ gốc (Đợt 4 ⇒ [7]) |
| `ContractService::closeOpenAnnexes` 1633 | return | `annexTypesOfRoot` = [] ⇒ không đóng gì | Như HĐ gốc; **Task 21** (`close` ĐHNT) |
| `ContractService::confirmCustomerSigned` 1903 | `confirmAnnexSigned` | luồng HĐ (Chờ KH ký) | Giữ chặn thực tế: ĐHNT không vào 16 (Task 20) |
| `ContractService::activateIfEffective` 1965 | return | chỉ xử lý status 17 ⇒ ĐHNT không tới | **Task 20** (hiệu lực = ngày duyệt, ngay trong `approve`) |
| `ContractService::markInProgress` 2074 | return | 6 ⇒ 19 | Như HĐ gốc; **Task 21** (test) |
| `ContractService::expireIfOverdue` 2151 | return | xét `execution_end_date` | Giữ chặn thực tế: lệnh `assign:activate-signed-contracts` chỉ quét type 1/4 ⇒ không gọi cho ĐHNT. **Task 21**: ĐHNT hết hiệu lực theo HĐNT (`expireUnexportedOrders`), không theo ngày. **Task 22**: thêm `isDhnt()` vào guard return sớm (chặn cả khi gọi trực tiếp) |
| `ContractService::liquidate` 2222 | throw "Phụ lục không thanh lý riêng" | luật HĐ bán (người lập, 6, không phụ lục mở, hết quà) | **Task 21** (`liquidate` ĐHNT + TODO chặn thanh lý HĐNT còn ĐHNT mở ~2240) |
| `ProductExportPostingService` 135 / 207 (bút toán PXH / PN cha về HĐ gốc) | về `root` = NULL ⇒ bút toán không gắn HĐ | gắn chính ĐHNT | Như HĐ gốc (xuất 21/22 mở ở Task 22; chi tiết YCXH ĐHNT giá = `allocated_price`, giảm giá 0 ⇒ doanh thu = giá HĐNT) |
| `WarehouseExportService` 496 (PXK gửi ⇒ Đang thực hiện) | root NULL ⇒ bỏ qua | `markInProgress(ĐHNT)` | Như HĐ gốc; **Task 21/22** |
| `ContractResource::canLiquidate` 44 | false | theo quyền + trạng thái + người lập | **Task 21** (khớp `liquidate`) |
| `BorrowSellPostingService` 88 | về root (NULL ⇒ giữ ĐHNT) | giữ ĐHNT | Như HĐ gốc; mượn bán ĐHNT = **Đợt 5** (picker vẫn giữ chặn — ca NoLeak) |
| `ProductImportService::postingContract` 3869 | về root (NULL ⇒ giữ ĐHNT) | giữ ĐHNT | Như HĐ gốc |
| `ServiceAccountingService` 373 | `$contract->root` = NULL ⇒ lỗi | ĐHNT | Như HĐ gốc; HTDV trên ĐHNT vẫn chặn ở `HrmContractServiceAccountingSource::assertBase` (`isPrinciple()`) — Đợt 5 |

### F2. Lọc dương theo loại (luồng xuất, lệnh lịch, HTHT, in, KM)
| Nơi | Điều kiện | Type 6 | Ghi chú |
|---|---|---|---|
| `ProductExportRequestPickerService::hrmContracts` 194-199 | `c.type IN (1,2)`, `g.type = 1` | **Đã mở (Task 22)** | ĐHNT 6/19 + `effective_date` + root NULL; không xét `execution_deadline_days` / `execution_end_date` |
| `ProductExportRequestController` rule `emplement_contract_id` 1863 | `SALE_TYPES` | **Đã mở (Task 22)** | `Contract::EXPORT_REQUEST_TYPES` = [1,2,3,6] |
| `ProductExportRequestController::contractMissingBaseOnSubmit` 1674 | `isPlbs()` ⇒ root | — | **Task 22**: `is_missing_execution_base` ĐHNT luôn false (rẽ `isDhnt()` ở accessor) ⇒ không 409 |
| `ContractController::storeExportRequest` 621 / 647 (câu báo khi `!can_export`) | `isPrinciple()` ⇒ "HĐNT không xuất trực tiếp" | **Đã sửa (Task 22)** | ĐHNT: "Đơn hàng nguyên tắc chưa có hiệu lực nên chưa xuất hàng được." |
| `ActivateSignedContractsCommand` 49 (KH đã ký ⇒ hiệu lực), 87 + 102 (`onlyContracts` Đang thực hiện), 136 (hết hiệu lực type 1/4) | type 1/4 (+ 6 ở lượt Đang thực hiện) | **Một phần đã mở (Task 21)** | Lượt Đang thực hiện (87 + 102) đã nhận 6 qua `IN_PROGRESS_TYPES`; KH đã ký ⇒ hiệu lực (49) và hết hiệu lực theo ngày (136) vẫn giữ chặn — ĐHNT hết hiệu lực theo HĐNT (`expireUnexportedOrders`) |
| `ContractService` 2193 nhắc sắp hết hiệu lực, `ContractDeliveryPlanService` 269, `ContractPaymentScheduleService` 307 (`onlyContracts`) | type 1 | Giữ chặn | nhắc KHGH / TĐTT ĐHNT: chưa có task — ghi tồn cho Task 20/24 nếu user muốn |
| `ContractSupportAccountingService::rootSupportAccounting` / `inheritedDepartments` | theo root / type | — | **Task 20** — kế thừa HĐNT bằng cách đọc thẳng `parent_contract_id` của ĐHNT (không qua `principleRoot()`) |
| `ContractPrintService` + `print-data` | không lọc type (theo id qua `viewTypes`) | — | **Task 23** (`viewTypes` nhận `?type=6`) |
| `ContractViewScope` mặc định `SALE_TYPES`, `ContractController::viewTypes` (`?type=4` ⇒ [4,5]) | type 1-3 / 4-5 | Giữ chặn | **Task 19/23** (`?type=6`) |
| `ContractDefinition::INBOX_TYPES` [1,2,3,4,5,6] | gồm 6 | **Đã mở (Task 20)** | v5 thêm ĐHNT; v6 (final fix I3): HĐNT không còn Có hiệu lực ⇒ `approvable = false` + lý do, `truth` = false. Đổi trạng thái HĐNT không tự làm mới dòng ĐHNT con ⇒ chạy backfill khi deploy |
| `Contract::whereSelectableContractOrPlbs`, `familyDocumentIds`, `scopeWithValueAfterAnnexes`, pickers thu tiền / ĐNTT / điều chỉnh công nợ / mượn bán / đề nghị giao hàng / DSTC / theo dõi thực hiện | type 1 (+ PLBS 2) | Giữ chặn | thu tiền / mượn bán / công nợ ĐHNT = **Đợt 5** |
| `ContractAnnexController` / `onlyAnnexes()` (type 2,3) | 2,3 | Giữ chặn | ĐHNT không phải phụ lục bán |
| `HrmContractServiceAccountingSource::assertBase` (`isPrinciple()`) | chặn 4-7 | Giữ chặn | Đợt 5 |
| Route `GET /assign/contracts/pending-approval` + `/export` — middleware `checkPermissionUnlessDhnt` (`CheckContractPendingApproval`) + `ContractService::applyPendingApprovalScope` | `?type=6` ⇒ không đòi mã; dòng lọc theo `canActOnApprovalStep` | **Đã mở (Task 23)** | Nhánh tự duyệt: phòng cờ 0 ⇒ chỉ đơn `created_by` = mình; nhánh TP loại đơn phòng tự duyệt; nhánh BGĐ loại 6. Middleware chỉ dùng cho đúng 2 route này (docblock — final fix M7) |
| `ContractPrintService` `byAllocated` (`usesAllocatedPrice()` = [4,5,6]) | in giá allocated | **Đã mở (Task 20)** | ĐHNT in giá HĐNT |
| `ProductExportRequestService::writeContractLines` | ép giá `lineUnitPrice` = `allocated_price` khi chứng từ là 6 | **Đã mở (Task 22)** | 1 hàm cho cả lối tắt màn đơn lẫn `store` / `update` YCXH |
| `ContractController::filterOptions` — `scopes` | `hrm_contracts.type` = 6 khi `?type=6` (`isPrincipleOrderRequest`), còn lại = 1 | **Đã mở (Task 23)** | Nhóm ngành theo dự án của ĐHNT (chép từ HĐNT); không lọc theo phạm vi xem; `implement_departments` không lọc loại (như cũ) |
| `ContractResource::actionFlags` — `canCancelApprove` cho MỌI dòng danh sách | mọi loại | **Task 23** | Cờ Hủy duyệt ở danh sách (trước chỉ ở chi tiết); `currentEmployeeId` đệm theo request (final fix I4) ⇒ không thêm truy vấn mỗi dòng |

Test (task 17): `PrincipleContractModelTest` — `test_dhnt_is_not_annex`, `test_dhnt_uses_allocated_price`, `test_dhnt_detail_url`, `test_principle_root_of_each_type`,
`test_annex_types_of_dhnt_empty`. `PrincipleNoLeakTest::test_dhnt_does_not_leak_into_sale_flows` — ĐHNT Có hiệu lực (parent = HĐNT, root NULL) + ĐHNT
chờ Pháp chế + 1 ĐHNT trỏ ngược về HĐ bán: không có ở `/assign/contracts`, `/assign/contracts/pending-approval`, `/assign/contract-annexes`,
`familyDocumentIds` / `withValueAfterAnnexes` của HĐ bán, picker thu tiền (4 usage) / ĐNTT / điều chỉnh công nợ + chọn nhanh / bán hàng mượn.

Test (task 22): `PrincipleOrderExportTest` (12 ca) — picker 20/21, YCXH 21 qua `store` + lối tắt màn đơn, giá = allocated, không 409, SL còn lại,
đơn xuất dở dưới HĐNT 20 vẫn lập YCXH, `expireIfOverdue` bỏ qua ĐHNT, YCXH 22 + KM `sync`/`submitErrors` trên ĐHNT, HĐNT/PLBS HĐNT không vào picker.

FE (`hrm-client/utils/contract-link.js`): `HRM_CONTRACT_TYPE_DHNT = 6`, `isContractAnnex(6)` = false (in mode contract, khớp BE), `isPrincipleContract` giữ [4,5]
(= vỏ màn HĐNT), mới `isPrincipleOrder`, `contractBasePath(6)` / `hrmContractPath(id, 6)` ⇒ `/assign/principle-orders`. `withContractType` chưa gắn `type=6` — Task 23/24.

## G. Cột "type 7" — PLG ĐHNT (Đợt 4, task 25, 07/12)
Nhánh `gop_db-plg-don-hang-nguyen-tac`, số dòng sau khi sửa task 25. Dữ liệu: `type = 7`, `parent_contract_id = root_contract_id = id ĐHNT`, `total_after_vat` số DƯƠNG, dòng giảm ở `hrm_contract_annex_decreases`.
Chưa luồng nào tạo type 7 (lập = Task 26) nên các dòng "Task 26 / 27 / 28" chưa chạm tới được từ màn / API.

Hằng / hàm mới ở `Contract`: `PLG_TYPES = [3, 7]`, `isPlg()` = {3, 7}, `isPlgDhnt()` = 7, `decreaseTypeFor($parent)` (ĐHNT ⇒ 7, còn lại ⇒ 3). `annexTypesOfRoot(ĐHNT)` từ `[]` thành `[7]` (thay các ghi chú "= []" ở mục F).

### G1. Chỗ gọi `isPlg()` (type 3 giữ nguyên; cột phải là hành vi type 7)
| Nơi | Đổi / giữ | Type 7 sau khi mở rộng |
|---|---|---|
| `Contract::getCanExportAttribute` 109 | Giữ code | false. Trước đó type 7 Có hiệu lực rơi nhánh chung ⇒ true (sai) |
| `Contract::detailUrl` 218 | Giữ code | `/assign/contract-annexes/decrease/{id}` (dùng chung màn PLG) |
| `ContractController::show` 502, `update` 1356, `destroy` 1392 | Giữ code | 404, PLG đi API `contract-annexes` |
| `ContractController::printData` 601 | Giữ code | chỉ in `mode=annex` |
| `ContractController::flowResource` 1446 | Giữ code | trả `ContractAnnexDecreaseResource` |
| `ContractController::approve` 1500, 1535; `transferBgd` 1649 | Giữ code | không ghi / xét HTHT (đúng chốt "Không ghi HTHT") |
| `ContractService::printTemplateErrors` 1106 | Giữ code | không đòi mẫu phụ lục hàng hoá |
| `ContractService::submit` 1319 | Giữ code | chỉ kiểm mẫu in + `assertSubmittable` |
| `ContractService::composeBgdReasons` | **Đổi** (Task 27) | `[]`: không điều kiện nào buộc qua BGĐ. Type 3 giữ lý do "Trưởng phòng không được duyệt" |
| `ContractNotificationService::urlOf` 358 | Giữ code | về màn PLG. `typeOf` ⇒ `principle_order_annex_*`, `prefixOf` ⇒ `DHNT` (**đã đổi**, Task 27) |
| `ContractPrintService::adjustmentValues` 367, `annexVariables` 381 | Giữ code | trừ giá trị, bảng dòng giảm. Đơn giá in = `unit_price ?? quoted_price` (**đã đổi**, Task 26) |
| `ContractAnnexValueService::snapshotOnActivate` 41 | Giữ code | trước / sau = giá trị đơn − PLG (có test) |
| `ContractAnnexValueService::compute` 75 | **Đổi** `TYPE_PLG` ⇒ `isPlg()` | trừ |
| `ContractAnnexService::updateDecrease` 400, `assertSubmittable` 486, `onActivated` 511 | Giữ code | đi nhánh PLG (kiểm giới hạn, ghi phần giảm vào đơn) |
| `ContractResource::canPrint` 55, `is_can_view_support_accounting` 166 | Giữ code | ẩn giá ⇒ không in; không có màn HTHT |
| `DetailContractResource::resolveAnnexes` 632 | Giữ code | `[]` (phụ lục không có phụ lục con) |
| `HrmContractServiceAccountingSource::assertBase` 63 | Giữ code | đã bị `isPrinciple()` chặn ngay trước đó |

### G2. Chỗ dùng hằng `TYPE_PLG` / `TYPE_PLG_DHNT`
| Nơi | Đổi / giữ | Lý do |
|---|---|---|
| `CheckContractNotPlg` 22 | **Đổi** ⇒ `PLG_TYPES` | PUT / DELETE `/assign/contracts/{id}` của type 7 trả 404 trước validate (trước: 422 ở FormRequest) |
| `ContractAnnexDecreaseLimitService::heldByOpenAnnexes` 174 | **Đổi** ⇒ `decreaseTypeFor($parent)` | PLG ĐHNT mở giữ chỗ trên đơn |
| `ContractController::downloadList` 248 | **Đổi** ⇒ `PLG_TYPES` | file "ĐHNT chờ duyệt" sẽ có type 7 khi Task 28 mở `?type=6` ⇒ [6, 7]; số ÂM như PLG HĐ bán, cột Hợp đồng nguyên tắc ghi HĐNT của đơn (Task 28, có test) |
| `Contract::nextAnnexCode` 473, 484 | **Đổi** | nhận 7, nhãn `PLG`, đếm riêng type 7 + số đã xoá |
| `Contract::scopeWithValueAfterAnnexes` 282 | **Đổi** | type 1: + PLBS − PLG (2, 3) như cũ; type 6: − PLG ĐHNT (7); còn lại NULL |
| `ContractAnnexController::exportRows` 152 | Giữ | query đi qua `onlyAnnexes()` ⇒ chỉ có 2, 3 |
| `ContractAnnexController::filterOptions` 98, `buildListQuery` 204 | Giữ | danh sách phụ lục của HĐ bán; `?type=7` ⇒ 0 dòng (có test) |
| `ContractAnnexController::decreaseForm` 40, `storeDecrease` 54, `findPlg` 296 | **Đổi** (Task 26) | loại = `decreaseTypeFor($parent)`; `findPlg` nhận `PLG_TYPES`. `showDecrease` truyền loại theo phụ lục ⇒ type 7 xem được, cùng phạm vi với đơn (Task 28) |
| `ContractAnnexService` 95, 145, 217, 294, 356, 360, 367, 414 | **Đổi** (Task 26) | lập theo `decreaseTypeFor`, sửa theo loại của phụ lục; `assertParentState(cha, 7)` đòi cha là ĐHNT status 6 / 19, type 3 trên ĐHNT vẫn 422 |
| `ContractResource` 175, `DetailContractResource` 572 (`is_can_create_plg`) | **Đổi** (Task 28) ⇒ `decreaseTypeFor` | ĐHNT: người lập + đơn 6 / 19 ⇒ true |
| `ContractAnnexResource` 52 (`is_can_create_plg`) | Giữ | dòng của danh sách phụ lục HĐ bán |
| `ContractService::dhntCancelBlockers` 1756 | Giữ | đã đọc type 7 từ Đợt 3 (hủy duyệt đơn bị chặn khi có PLG chưa Đóng) |
| `RevenueStandardContract/HrmContractSource::reductionAnnexes` 125 | Giữ | chỉ đọc họ HĐ gốc type 1; DSTC theo ĐHNT thuộc Đợt 5 |
| `MonitorContractImplement/Sources/HrmContractSource::effectivePlg` 135 | Giữ | báo cáo chỉ HĐ gốc type 1; ĐHNT thuộc Đợt 5 |
| `ContractDefinition::INBOX_TYPES` | **Đổi** (Task 27) | gồm 7; version 11 (Task 28): đơn không còn 6 / 19 ⇒ không duyệt được + lý do; phụ lục bị Đóng khi đang chờ ⇒ kết quả Đã đóng |
| `Contract::EXPORT_REQUEST_TYPES` | Giữ | không có 7: YCXH không nhận phụ lục giảm của đơn |

### G3. `onlyAnnexes()` và `annexTypesOfRoot()`
| Nơi | Đổi / giữ | Lý do |
|---|---|---|
| `scopeOnlyAnnexes` {2, 3}, `SALE_TYPES` {1, 2, 3} | Giữ | nghĩa = phụ lục / chứng từ của HĐ BÁN |
| `ContractAnnexController` 93, 198 (danh sách, ô lọc, xuất file) | Giữ | type 7 không lọt |
| `ContractAnnexController::destroy` 284 | **Đổi** (Task 26) | nhận {2, 3, 7}; PLBS HĐNT (5) vẫn 404 ở route này |
| `ContractAnnexValueService::compute` 55 | **Đổi** ⇒ `annexTypesOfRoot($root)`, riêng gốc HĐNT trả thẳng giá trị HĐNT | HĐNT ⇒ [5]: nếu không rẽ thì "giá trị trước điều chỉnh" trên bản in PLBS HĐNT từ phụ lục thứ 2 cộng thêm PLBS trước, khác bản đang chạy (có test) |
| `ContractService::assertNoEffectiveAnnex` 1808, `closeOpenAnnexes` 1825 | Giữ code, ĐHNT nay quét type 7 | thực tế ĐHNT không tới: không qua Chờ KH ký (đóng), hủy duyệt dùng `assertDhntCancellable` |
| `ContractService::liquidate` 2445 | Giữ code, ĐHNT nay quét type 7 | còn PLG mở ⇒ chặn thanh lý đơn (có test) |
| `DetailContractResource::resolveAnnexes` 636 | Giữ code, ĐHNT nay quét type 7 | tab "Phụ lục" của đơn (có test) |

### G4. Chỗ gọi `isAnnex()` (đã gồm 7 từ Đợt 3, task 25 không đổi hàm)
| Nhóm | Type 7 |
|---|---|
| `ContractService` 133 `destroy`, 1324 / 1344 / 1361 `submit`, 2097 `confirmCustomerSigned`, 2159 `activateIfEffective`, 2268 `markInProgress`, 2347 `expireIfOverdue`, 2427 `liquidate`, `assertNoEffectiveAnnex`, `closeOpenAnnexes` | Giữ: là phụ lục. Type 7 duyệt xong sang thẳng 6 (`approvePlgDhnt`, Task 27); `transition` chặn mọi lối sang 16 / 17 |
| `ContractAnnexService::destroyAnnex` 443; `Contract::getCanExportAttribute` 120 (gốc của PLBS bán) | Giữ: xoá ghi `annex_deleted` meta type 7 lên đơn (nextAnnexCode đọc); nhánh PLBS không liên quan type 7 |
| `ContractPaymentScheduleService` 79, 87 | Giữ: phụ lục = giá trị của nó, đã thu 0. Phải thu của ĐHNT đọc `valueAfterAnnexes` ⇒ tự theo giá trị sau giảm (có test) |
| `ContractController` 595, 598, 1879; `ContractPrintService` 91, 93, 138 | Giữ: in theo mẫu phụ lục, gốc = ĐHNT. Đơn không có ngày ký ⇒ biến ngày ký hợp đồng gốc in ngày hiệu lực của đơn (**đổi**, Task 28) |
| `ContractNotificationService` `closed`, `activated`, `typeOf` | **Đổi** `typeOf` / `prefixOf` / `approved` (Task 27); `closed` giữ câu "Đã đóng phụ lục" |
| `ContractResource::canLiquidate` 44 | Giữ: phụ lục không thanh lý |
| `ContractExportProgressService` 227, `ContractPromotionService` 439 | Giữ: chỉ gom PLBS (2) của gốc |
| `ProductExportPostingService` 135 / 207, `WarehouseExportService` 496, `ServiceAccountingService` 373, `ProductImportService` 3869, `BorrowSellPostingService` 88 | Giữ: PLG không có phiếu xuất / nhập / hạch toán dịch vụ / mượn bán ⇒ không tới |
| `Contract::getValueAfterAnnexesAttribute` | **Đổi**: ĐHNT (6) có giá trị, phụ lục + HĐNT (4) vẫn null |

Hệ quả nhìn thấy với type 6: API danh sách / chi tiết ĐHNT trả `value_after_annexes` = tổng đơn (trước là null). Màn chi tiết ĐHNT (`contracts/_id/index.vue` `showValueAfterAnnexes`) hiện dòng "Giá trị sau phụ lục" khi trường này khác null.

Test (task 25): `PrincipleContractModelTest` — `test_plg_dhnt_type_helpers`, `test_next_code_plg_dhnt_skips_deleted`; `ContractAnnexValueServiceTest` — `test_dhnt_value_after_effective_plg`,
`test_sale_contract_value_unchanged`, `test_hdnt_value_before_ignores_plbs_hdnt`; `ContractAnnexDecreaseLimitTest::test_open_plg_dhnt_holds_order_line`; `PrincipleNoLeakTest` — `test_plg_dhnt_not_in_sale_annex_list_and_export_picker`,
`test_contract_put_delete_rejects_plg_dhnt`.

### G5. Bước riêng của HĐ bán với type 7 (Task 27)
| Lối | Kết quả |
|---|---|
| `approve` (bước TP / Pháp chế / BGĐ) | sang 6 + `onActivated` trong 1 transaction; không ghi HTHT |
| `transfer-bgd` | được, tuỳ chọn, chỉ ở bước cuối trước BGĐ |
| `customer-signed`, `guarantee-approved`, `close` | không tới (không có 16 / 17); `transition` chặn thêm |
| `cancel-approve` sau hiệu lực, `liquidate`, `submit` lại | 422 |
| `delivery-plan`, `payment-events` | 422 (`canUpdate` / `canUpdateEvent` loại type 7) |
| `support-accounting`, `profit-analysis`, `export-progress` | 404 (Task 28: `?type=6` ⇒ [6, 7], các API này đi `findViewableNotPlgDhnt`) |
| Lệnh `assign:activate-signed-contracts` | không quét type 7 |

Test (task 27): `PrincipleOrderAnnexTest` (16 ca duyệt / thông báo), `ContractDefinitionTest` (`test_inbox_plg_dhnt_*`).

### G6. `?type=6` ⇒ [6, 7] (Task 28)
| Nơi | Type 7 |
|---|---|
| `GET contracts`, `export`, `filter-options` | không (lọc cứng type 6) |
| `pending-approval`, `pending-approval/export` | có |
| `system-logs/contract/{id}`, `/filter-options`, `print-data` (chỉ `mode=annex`), `print-variables`, 6 route `legal-notes` | có |
| `GET contracts/{id}` | 404, xem ở `contract-annexes/decrease/{id}` (không cần `type`) |
| `support-accounting`, `profit-analysis`, `export-progress`, `export-progress/documents`, `print-variables/payments` | 404 |
| `PrincipleContractActivationService::expireUnexportedOrders` | đơn Hết hiệu lực theo HĐNT ⇒ phụ lục đang mở (gồm nháp) Đóng 18 + lịch sử `close`; khoá đơn → phụ lục |
| `ContractHistoryService::stripPriceFields` (type 3 và 7) | ẩn giá: bỏ "Giá trị phụ lục", che số tiền dòng vận chuyển trong "Dòng giảm" |
