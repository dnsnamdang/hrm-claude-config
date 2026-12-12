# Plan — bổ sung HĐ HRM vào các BC kinh doanh (xem design.md)

Mỗi đợt: pull gop_db → viết test Feature (HĐ HRM phải lên BC) → sửa service → chạy test riêng từng file (không chạy song song) →
đối chiếu prod read-only (tinker toSql/count, tổng trước/sau) → kiểm Playwright màn → chờ user duyệt commit/push.

## Đợt 0 — chốt nghiệp vụ (chặn đợt 1)
- [x] Q1–Q3 đã chốt 11/12 (design.md mục Quyết định đã chốt)

## Đợt 1 — Công nợ (ưu tiên cao: prod đang sót thật)
- [x] 1a. Nguồn ngày BGNT + hạn TT cho HĐ HRM: migration thêm 2 cột `handover_date`/`payment_overdue_date` (datetime null) vào `hrm_contracts` (`2026_12_12_000001_...`). `ContractHandoverDateService::refreshHrmContract()` + `hrmExportedAndAccounted()` (dùng `HrmContractIssuedQtyService::pendingProductIds` để biết "đã xuất hết"; need_install → biên bản nghiệm thu; datesNow dùng `duration_payment_day`; quy phụ lục về gốc). Hook `ProductExportService::refreshContractHandoverDate` thêm nhánh PXH loại 20/21 (qua `emplement_contract_*`).
- [x] 1b. `CustomerDebtOverdueReportService::mainRows` — thêm nhánh `hrm_contracts` (KH, NV lập, phòng, cty, tổng giá trị, PLG type 3/7 trừ, HĐ gốc), whereIn thêm HRM; `normalize()` nhánh 'hrm'; declaredRows giữ nguyên (prod xác nhận đầu kỳ không có HĐ HRM)
- [x] 1c. `CustomerDebtDueWarningReportService` — `dueRows` + `contractValues` (root `hrm_contracts` + annex PLBS/PLG theo `root_contract_id` status 6) + `normalizeDue` nhánh 'hrm'
- [x] 1d. `CustomerDebtByEmployeeReportService::handoverDates` — nhánh HĐ HRM: need_install → biên bản nghiệm thu, còn lại → PXH loại 21 (approved_time) / bán mượn; `CustomerDebtAggregator::HRM_CONTRACT` + contractTables map `hrm_contracts`
- [x] Test: ContractHandoverDateServiceTest 4 ca HRM (done/chưa xuất hết/need_install/hook PXH) + full 12/12 ✓; Overdue 3 ca HRM + full 16/16 ✓; DueWarning 3 ca HRM (số liệu cột/phụ lục cộng/phụ lục giảm); ByEmployee smoke tinker (2 đường) PASS
- [ ] 1e. **Bù dữ liệu prod** `hrm_contracts.handover_date`/`payment_overdue_date` cho HĐ cũ — CHỜ LỆNH USER
- ĐÃ commit + push gop_db: hrm-api `e27aaad77` (12/12 11:25, 10 file, gồm migration `2026_12_12_000001`). CHƯA deploy.

## Đợt 2 — So sánh số liệu bán hàng (2 BC)
- [x] 2a. `CompareContractByTimeReportService` — thêm nhánh `hrm_contracts` (HĐ có hiệu lực, tỉnh theo KH, giá trị trước VAT) vào contractBase/branch, cột "Hàng hóa"
- [x] 2b. `CompareContractByProvinceReportService` + `ComparesContractAnnexes` — như 2a, phụ lục PLBS/PLG HRM
- [x] 2c. item-list (popup) + Excel + In cùng nguồn
- [x] Test `Modules/Sale/Tests/Feature/CompareContractHrmSourceTest.php` 2/2 qua; Playwright popup BC thời gian ra HĐ HRM, link `/assign/contracts/15` (11/12)
- [x] Đối chiếu prod (đọc): năm 2026 BC thời gian +150 HĐ HRM / 123 KH / 3,05 tỷ (sau VAT); BC tỉnh +~111 HĐ / 1,46 tỷ (trước VAT)
- Ghi chú: In / Excel 2 BC gọi chung `report()` nên tự có HĐ HRM. CHƯA commit (chờ user).

## Đợt 3 — CSKH (2 BC, 1 service)
- [x] 3a. `CustomerCareIntervalReportService::TARGETS` — báo giá thêm `quotations`, HĐ thêm `hrm_contracts` (người lập, cty, created_at)
- [x] 3b. Kiểm lớp con `CustomerCareByEmployeeReportService` + popup province-customers/item-list
- [x] Test: KH chỉ có báo giá/HĐ HRM gần nhất xếp đúng khoảng tháng — `Modules/CustomerCare/Tests/Feature/CustomerCareIntervalHrmSourceTest.php` (2 test, red check ✓). Prod: báo giá +662 KH có BG HRM (82 KH chỉ có HRM); HĐ +177 KH (25 chỉ có HRM)

## Đợt 4 — Thị trường theo hàng hóa
- [x] 4a. `MarketCommodityReportService` — thêm source 'hrm' (line_table 4) từ `quotations` + `quotation_product_prices` (SL, giá), link chi tiết báo giá HRM
- [x] Test `tests/Feature/MarketCommodity/HrmQuotationSourceTest.php` + fixture `makeHrm`. Prod 2026: BG HRM đã duyệt 455 phiếu/4.070 dòng/344 KH, trúng thầu 295/1.812/206

## Đợt 5 — Chi phí vận chuyển (nhỏ)
- [x] 5a. `TransportCostByStaffReportService::tripDocuments` — cột HĐ thêm mã HĐ HRM (YCXH gắn HĐ HRM) + FE link `/assign/contracts/{id}` (qua `contractLink(type,id,contract_type)`), lọc Mã HĐ thêm `hrm_contracts`. Kiểm tinker (rollback). Prod hiện 0 chuyến gắn YCXH của HĐ HRM

## Đợt 6 — Thưởng quý + Tổng hợp thu nhập (CHỜ Q3)
- [ ] Chỉ làm khi đã có luồng quyết toán HĐ HRM (`settlement_contracts` loại HRM). Khi đó thêm nhánh `hrm_contracts` vào join quyết toán của 2 service.

## Deploy chung
- Đẩy cùng đợt deploy BC doanh số theo NVKD (dd8ae56bf) — đã sửa, chưa lên prod.

### Checkpoint — 2026-12-11 17:20 (wrap up tự động)
Vừa hoàn thành: audit 30 BC kinh doanh → Excel `hrm/docs/checklist-chuyen-doi/BC_kinh_doanh_da_xong.xlsx` (3 cột, 26 BC); BC doanh số theo NVKD tính HĐ HRM (hrm-api `dd8ae56bf`, gop_db, ĐÃ push, 33 test qua; ERP `BySalesStaffService` CHƯA sửa); ẩn menu "Doanh số tiêu chuẩn theo nhân viên" (hrm-client `c7d7e4511`, gop_db, ĐÃ push); Q1–Q3 chốt 17:03–17:13; đợt 2 code + test 2/2 + Playwright.
Đang làm dở: đợt 2 CHƯA commit — hrm-api `Modules/Sale/Services/CompareContractByTimeReportService.php`, `CompareContractByProvinceReportService.php`, `Concerns/ComparesContractAnnexes.php`, `Modules/Sale/Tests/Feature/CompareContractHrmSourceTest.php` (mới); hrm-client `components/sale-compare-contract/CompareContractItemListModal.vue`.
Bước tiếp theo: chờ user duyệt commit/push đợt 2; sau đó đợt 3 (CSKH) — user dặn "làm báo cáo trước", đợt 1a (cột handover/payment_overdue cho hrm_contracts + bù prod) làm sau và phải xin lệnh trước khi bù.
Blocked: đợt 6 chờ luồng quyết toán HĐ HRM.

### Checkpoint — 2026-12-12 17:30 (wrap up tự động)
Vừa hoàn thành: đợt 2–5 commit + push gop_db — hrm-api `2dbefc683` (đợt 2 so sánh HĐ), `5db08394e` (đợt 3 CSKH), `618416eae` (đợt 4 thị trường theo hàng hóa), `5c57b231a` (đợt 5 chi phí vận chuyển); hrm-client `915346664` (link HĐ HRM đợt 2+5). Đợt 1 công nợ (1a–1d): migration 2 cột `handover_date`/`payment_overdue_date` vào `hrm_contracts`, `ContractHandoverDateService::refreshHrmContract`, hook PXH loại 20/21, 3 BC công nợ + aggregator — hrm-api `e27aaad77`, gop_db, ĐÃ push. Test: ContractHandoverDate 12/12, Overdue 16/16, DueWarning 19/19, ByEmployee smoke tinker PASS. Regression MarketCommodity: 9 errors do rác fixture ZZMC sót lại (đã dọn local), 1 fail `TreeTest::test_api_index_tra_cay` (kỳ vọng 422) là lỗi test có sẵn từ commit port `97aa88c370` (HRM đã bỏ bắt buộc brand_ids theo #12430), không do đợt này; lần chạy lại trên DB sạch bị dừng giữa chừng để chạy test đợt 1.
Đang làm dở: không còn code chưa commit. CHƯA deploy (gộp chung đợt deploy với BC doanh số theo NVKD `dd8ae56bf`; deploy cần chạy migration `2026_12_12_000001`).
Bước tiếp theo: 1e bù dữ liệu prod `hrm_contracts.handover_date`/`payment_overdue_date` cho HĐ HRM cũ — CHỜ LỆNH user (khảo sát read-only + trình script trước). Đợt 6 vẫn chờ luồng quyết toán HĐ HRM. Có thể sửa assertion 422 của TreeTest nếu user đồng ý.
