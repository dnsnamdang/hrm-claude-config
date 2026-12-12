# Bổ sung nguồn HĐ HRM (`hrm_contracts`) cho các BC kinh doanh đã port — design

Ngày rà: 11/12/2026 (hrm-api gop_db, đọc code service + số liệu prod read-only).
Danh sách BC đã port: `HRM/docs/checklist-chuyen-doi/BC_kinh_doanh_da_xong.xlsx` (26 BC).

## Hiện trạng
- Prod: 233 HĐ HRM (type 1 HĐ 220 · 4 HĐNT 12 · 6 ĐHNT 1), 2.312 bút toán `account_details.contractable_type = Modules\Assign\Entities\Contract\Contract`
  (có `customer_id` + `contract_created_by`), 1.060 báo giá HRM (`quotations`), 199 dòng `firm_support_accounting_departments` loại HRM.
- `hrm_contracts` KHÔNG có `handover_date` / `over_date` / `payment_overdue_date` (chỉ có `duration_payment_day`, `payment_slow_limit`, `payment_terms`).
- `settlement_contracts`: 0 dòng HĐ HRM — chưa có luồng quyết toán HĐ HRM.

## Đã lấy HĐ HRM (không sửa)
BC chi tiết DSTC theo 1 HĐ · BC theo dõi thực hiện HĐ · BC thưởng theo NV / theo HĐ / năng suất tháng · BC bán hàng theo từng mặt hàng / theo hàng hóa ·
Bảng đối chiếu công nợ 1 KH · BC chi tiết công nợ KH · BC tổng hợp công nợ KH theo NV · BC doanh số theo NVKD (dd8ae56bf, chưa deploy).

## Không áp dụng
BC làm dịch vụ BH-SC-BD, BC số lượt SC-BD (chỉ HĐ dịch vụ; HĐ HRM là HĐ bán) · BC phân chia thị trường (không dùng HĐ) · DS đăng ký KH (đã nối báo giá HRM).

## Thiếu — cần sửa (theo thứ tự ưu tiên ở plan.md)
| # | BC | Service | Thiếu |
|---|---|---|---|
| 1 | BC công nợ quá hạn | `Finance/Services/CustomerDebt/CustomerDebtOverdueReportService.php` (mainRows ~141) | `whereIn contractable_type [FIRM, WR]`, join firm/wr lấy ngày BGNT / hạn TT |
| 2 | Cảnh báo thu nợ đến hạn | `CustomerDebt/CustomerDebtDueWarningReportService.php` (~142–209) | như trên |
| 3 | BC so sánh số liệu BH theo khu vực theo thời gian | `Sale/Services/CompareContractByTimeReportService.php` (contractBase/branch) | chỉ firm_contracts + wr_service_contracts |
| 4 | BC so sánh số liệu BH theo thời gian theo khu vực | `Sale/Services/CompareContractByProvinceReportService.php` | như trên (+ phụ lục `ComparesContractAnnexes`) |
| 5 | BC KH theo thời gian chăm sóc | `CustomerCare/Services/Report/CustomerCareIntervalReportService.php` (SOURCES dòng 37–38) | báo giá thiếu `quotations`, HĐ thiếu `hrm_contracts` |
| 6 | BC KH theo NVKD | `CustomerCareByEmployeeReportService` (lớp con của #5) | sửa #5 là xong, chỉ kiểm lại |
| 7 | BC thị trường theo hàng hóa | `Assign/Services/Report/MarketCommodityReportService.php` (~643/658) | chỉ firm_quotations + wr_service_quotations |
| 8 | BC chi phí vận chuyển theo NVKD | `Finance/Services/TransportCostByStaffReportService.php` tripDocuments (~470) | số tiền đủ; cột HĐ không hiện mã HĐ HRM |
| 9 | BC tổng hợp công nợ KH theo NV — ngày nghiệm thu | `CustomerDebtByEmployeeReportService::handoverDates()` (~190) | HĐ HRM chỉ lấy dự phòng khai đầu kỳ |
| 10 | BC thưởng theo quý | `Finance/Services/BonusQuarter/BonusQuarterReportService.php` | chỉ quyết toán firm/wr — CHỜ luồng quyết toán HĐ HRM |
| 11 | Bảng tổng hợp thu nhập từ bán hàng | `Finance/Services/SalesIncome/SalesIncomeReportService.php` | như #10 |

## Câu hỏi cần user chốt (chặn #1, #2, #9)
- Q1. Ngày bàn giao nghiệm thu của HĐ HRM lấy gì? Đề xuất: theo luật ERP `updateHandoverDate` — HĐ xuất hết + hạch toán hết thì = ngày PXH/xuất cuối; HĐ cần lắp đặt = ngày biên bản BGNT (`handover_acceptance_records`, hiện 0 dòng HRM).
  Lưu cột mới trên `hrm_contracts` (migration) hay tính động trong BC?
- Q2. Hạn thanh toán HĐ HRM = ngày BGNT + `duration_payment_day`? (ERP: `payment_overdue_date = handover + over_date`). "Quy chế" lấy từ cấu hình công ty như HĐ hãng?
- Q3. #10–#11: luồng quyết toán HĐ HRM có trong kế hoạch không? Nếu chưa thì để lại, chỉ ghi chú.

## Quyết định đã chốt (11/12/2026 — user giao Claude tự chốt đề xuất)
- Q1: thêm cột `hrm_contracts.handover_date` + `payment_overdue_date`, cập nhật khi HĐ xuất hết + hạch toán hết (mở rộng `ContractHandoverDateService` thêm `refreshHrmContract`, port luật ERP `updateHandoverDate`); HĐ cần lắp đặt lấy ngày biên bản BGNT. Bù dữ liệu prod phải xin lệnh riêng.
- Q2: hạn TT = ngày BGNT + `duration_payment_day` của HĐ.
- Q3: HRM CHƯA có luồng quyết toán HĐ HRM (chỉ khai hằng trạng thái 22/12/11, 0 HĐ ở các trạng thái đó, `settlement_contracts` 0 dòng HRM, `SettlementContractController` chỉ nhận firm/wr) → đợt 6 treo tới khi có luồng.
- Đợt 2 (so sánh số liệu bán hàng), "khác ERP có chủ đích" (ERP không có bảng này):
  - HĐ HRM tính vào Chỉ tiêu **Hàng hóa** (và Tổng hợp), `kind = hrm` ở popup, link `/assign/contracts/{id}` theo `contract_type`.
  - Trạng thái tính: 6, 19, 20, 21, 22, 12, 11, 10, 8, 9 (bỏ trước hiệu lực và Đóng 18 — như HĐ hãng bỏ Đóng). Phụ lục hợp lệ = tập đó + 18. PLBS 2·5 cộng, PLG 3·7 trừ, gốc = `parent_contract_id`. Loại tính: 1, 4, 6.
  - BC theo thời gian: giá trị = `total_after_vat` + phụ lục (như HĐ hãng), kỳ theo `created_at`.
  - BC theo tỉnh: cần phát sinh 1311 trong kỳ + HTHT đã duyệt (`firm_support_accounting` loại HRM, status 2). Doanh thu = `price_total − price_delivery_cost` + CK trước VAT (chỉ khi âm) − `redundancy_cost` + phụ lục (PL không có HTHT → `total_after_vat − total_vat_amount`). Ngày duyệt = `COALESCE(bgd_approved_at, legal_approved_at, approved_at)`.
  - Kèm theo: join HTHT của HĐ hãng / dịch vụ nay lọc thêm `contractable_type` (bảng `firm_support_accounting` dùng chung HĐ hãng + HĐ HRM, id trùng nhau — trước đây HĐ hãng id ≤ ~200 có thể nhặt nhầm HTHT của HĐ HRM cùng id).

- Đợt 3 (CSKH theo khoảng thời gian + theo NV): báo giá gộp thêm `quotations`, HĐ gộp thêm `hrm_contracts` — MỌI trạng thái, kể cả phụ lục, như cách ERP đang tính `firm_quotations` / `firm_contracts` (không lọc trạng thái).
- Đợt 4 (thị trường theo hàng hóa): nguồn thứ 5 `source = 'hrm'`, `line_table = 4`. Chỉ báo giá trạng thái 4 Đã duyệt + 7 Trúng thầu, bỏ báo giá tổng (`is_summary = 1`). Chỉ dòng GỐC (`parent_id IS NULL` — giá dòng cha đã gồm dòng con) có `erp_product_id` (hàng tạm/dịch vụ không có mã hàng → không xếp được vào cây thương hiệu/nhóm). SL = `qty_needed`, giá = `quoted_price` (trước VAT, như `firm_quotation_tab_products.price`). SĐT = `customer_contact_phone`. Phạm vi cấp bộ phận theo `part_id` như báo giá hãng. Chế độ `erp_parity` (local/testing) bỏ nguồn này. Link popup `/assign/quotations/{id}`.
- Đợt 5 (chi phí vận chuyển theo NV): cột HĐ thêm HĐ HRM gắn YCXH qua `emplement_contract_type/id`, link theo `contract_type`; ô lọc Mã HĐ tìm cả `hrm_contracts`.

## Nguyên tắc chung khi sửa
- Không sửa hàm dùng chung khi chưa hỏi. Mẫu đã có: `BySalesStaffReportService` (hằng HRM_CONTRACT, trước VAT = total_after_vat − total_vat_amount),
  `MonitorContractImplement/Sources/HrmContractSource.php`, `CustomerDebtAggregator` (map class → `hrm_contracts`).
- Phụ lục HĐ HRM: `type` 2/5 = PLBS (cộng), 3/7 = PLG (trừ); gốc = `parent_contract_id` / `root_contract_id`.
- Trạng thái "có hiệu lực" của HĐ HRM phải tra hằng trong `Contract.php`, không đoán số.
