# Plan — bổ sung HĐ HRM vào các BC kinh doanh (xem design.md)

Mỗi đợt: pull gop_db → viết test Feature (HĐ HRM phải lên BC) → sửa service → chạy test riêng từng file (không chạy song song) →
đối chiếu prod read-only (tinker toSql/count, tổng trước/sau) → kiểm Playwright màn → chờ user duyệt commit/push.

## Đợt 0 — chốt nghiệp vụ (chặn đợt 1)
- [x] Q1–Q3 đã chốt 11/12 (design.md mục Quyết định đã chốt)

## Đợt 1 — Công nợ (ưu tiên cao: prod đang sót thật)
- [ ] 1a. Nguồn ngày BGNT + hạn TT cho HĐ HRM theo Q1/Q2 (cột mới + cập nhật lúc xuất/hạch toán, hoặc tính động) + bù dữ liệu prod (xin lệnh)
- [ ] 1b. `CustomerDebtOverdueReportService::mainRows` — thêm nhánh `hrm_contracts` (KH, NV lập, phòng, cty, tổng giá trị, PLG trừ, HĐ gốc), whereIn thêm HRM; nhánh khai đầu kỳ (~227) kiểm lại
- [ ] 1c. `CustomerDebtDueWarningReportService` — như 1b
- [ ] 1d. `CustomerDebtByEmployeeReportService::handoverDates` — thêm nhánh HĐ HRM theo nguồn 1a
- [ ] Test: HĐ HRM quá hạn có dư nợ hiện ở cả 2 BC; PLG trừ đúng; HĐ chưa đến hạn không hiện

## Đợt 2 — So sánh số liệu bán hàng (2 BC)
- [x] 2a. `CompareContractByTimeReportService` — thêm nhánh `hrm_contracts` (HĐ có hiệu lực, tỉnh theo KH, giá trị trước VAT) vào contractBase/branch, cột "Hàng hóa"
- [x] 2b. `CompareContractByProvinceReportService` + `ComparesContractAnnexes` — như 2a, phụ lục PLBS/PLG HRM
- [x] 2c. item-list (popup) + Excel + In cùng nguồn
- [x] Test `Modules/Sale/Tests/Feature/CompareContractHrmSourceTest.php` 2/2 qua; Playwright popup BC thời gian ra HĐ HRM, link `/assign/contracts/15` (11/12)
- [x] Đối chiếu prod (đọc): năm 2026 BC thời gian +150 HĐ HRM / 123 KH / 3,05 tỷ (sau VAT); BC tỉnh +~111 HĐ / 1,46 tỷ (trước VAT)
- Ghi chú: In / Excel 2 BC gọi chung `report()` nên tự có HĐ HRM. CHƯA commit (chờ user).

## Đợt 3 — CSKH (2 BC, 1 service)
- [ ] 3a. `CustomerCareIntervalReportService::SOURCES` — báo giá thêm `quotations`, HĐ thêm `hrm_contracts` (người lập, cty, created_at)
- [ ] 3b. Kiểm lớp con `CustomerCareByEmployeeReportService` + popup province-customers/item-list
- [ ] Test: KH chỉ có báo giá/HĐ HRM gần nhất xếp đúng khoảng tháng

## Đợt 4 — Thị trường theo hàng hóa
- [ ] 4a. `MarketCommodityReportService` — thêm source 'hrm' từ `quotations` + `quotation_products` (SL, giá), link chi tiết báo giá HRM
- [ ] Test + đối chiếu số báo giá/KH

## Đợt 5 — Chi phí vận chuyển (nhỏ)
- [ ] 5a. `TransportCostByStaffReportService::tripDocuments` — cột HĐ thêm mã HĐ HRM (YCXH gắn HĐ HRM) + FE link `/assign/contracts/{id}`

## Đợt 6 — Thưởng quý + Tổng hợp thu nhập (CHỜ Q3)
- [ ] Chỉ làm khi đã có luồng quyết toán HĐ HRM (`settlement_contracts` loại HRM). Khi đó thêm nhánh `hrm_contracts` vào join quyết toán của 2 service.

## Deploy chung
- Đẩy cùng đợt deploy BC doanh số theo NVKD (dd8ae56bf) — đã sửa, chưa lên prod.

### Checkpoint — 2026-12-11 17:20 (wrap up tự động)
Vừa hoàn thành: audit 30 BC kinh doanh → Excel `hrm/docs/checklist-chuyen-doi/BC_kinh_doanh_da_xong.xlsx` (3 cột, 26 BC); BC doanh số theo NVKD tính HĐ HRM (hrm-api `dd8ae56bf`, gop_db, ĐÃ push, 33 test qua; ERP `BySalesStaffService` CHƯA sửa); ẩn menu "Doanh số tiêu chuẩn theo nhân viên" (hrm-client `c7d7e4511`, gop_db, ĐÃ push); Q1–Q3 chốt 17:03–17:13; đợt 2 code + test 2/2 + Playwright.
Đang làm dở: đợt 2 CHƯA commit — hrm-api `Modules/Sale/Services/CompareContractByTimeReportService.php`, `CompareContractByProvinceReportService.php`, `Concerns/ComparesContractAnnexes.php`, `Modules/Sale/Tests/Feature/CompareContractHrmSourceTest.php` (mới); hrm-client `components/sale-compare-contract/CompareContractItemListModal.vue`.
Bước tiếp theo: chờ user duyệt commit/push đợt 2; sau đó đợt 3 (CSKH) — user dặn "làm báo cáo trước", đợt 1a (cột handover/payment_overdue cho hrm_contracts + bù prod) làm sau và phải xin lệnh trước khi bù.
Blocked: đợt 6 chờ luồng quyết toán HĐ HRM.
