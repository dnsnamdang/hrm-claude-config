# BC thực hiện kế hoạch bán hàng theo NV — HĐ bán hàng chỉ có dịch vụ đi kèm không được tính (05/12/2026)

Báo cáo `admin/reports/plan-department-by-employee`. NV Nguyễn Văn Lâm (44) KD2, HĐ_TPE_HN_KD2_26_1627_TPE-HTF (firm_contracts 32326).

## Nguyên nhân (đã kiểm prod, chỉ SELECT)
- HĐ 32326: status 3, fs.status 2, 1311 = 21.627.000 qua TPE.HTDV.02889 ngày 30/11 → lọt bước lọc account_details (`filterAccountDetailTableV2Combined`).
- HĐ có **0 dòng `firm_contract_tab_products`**, chỉ 1 `firm_contract_costs` (revenue_calculation=1, price 20.025.000, standard 27.234.000).
- Truy vấn HĐ bán hàng **INNER JOIN** subquery tổng tiền hàng (`fctp`) → HĐ không có dòng hàng bị loại → mất SL HĐ, DS theo HĐ, DS tiêu chuẩn (`fs.commission_sale`).
- Cùng lỗi ở popup "Chi tiết hợp đồng" (`ReportController::searchQuantityContractSales`, dùng chung 7 báo cáo), `getAnnexDataForFirmContract` (phụ lục chỉ dịch vụ) và các báo cáo kế hoạch khác. Năm 2026 ~110 HĐ chỉ dịch vụ bị sót.

## Sửa (user duyệt 05/12 "sửa cả đi")
Cách làm: giữ nguyên INNER JOIN, đổi NGUỒN của subquery `fctp` sang helper mới
`App\Services\Reports\FirmContractRevenueLines::query()` = `firm_contract_tab_products` UNION ALL 1 dòng 0đ cho mỗi `firm_contract_costs.revenue_calculation=1`.
→ HĐ chỉ dịch vụ có dòng 0đ nên khớp join; tổng tiền hàng không đổi; HĐ không hàng không chi phí DT vẫn bị loại như cũ.
- [x] Helper `app/Services/Reports/FirmContractRevenueLines.php`.
- [x] Thay `->from('firm_contract_tab_products as fctp')` → `->fromSub(FirmContractRevenueLines::query(), 'fctp')` ở 42 chỗ INNER joinSub (12 file): ReportController (popup ×2), PlanImplementSaleByEmployee ×8, ReportService ×4, CustomerGroupReportService ×4, AreaTime ×5, ByProvince ×4, ReportByGroupCustomer ×4, GetDataSaleImplementService ×4, CompareContractByProvince ×2, GetDataForPlanImplementSaleService ×2 (phụ lục), `_` ×2, SalesPlanDepartmentByCustomerGroupService ×1. Script chỉ thay chỗ subquery dùng đúng 4 cột firm_contract_id/root_quantity/price/standard_price và chỉ lọc `firm_contract_id IN (...)`.
- [x] `php -l` 12 file OK.
- [x] Prod (SELECT): SQL sinh ra chạy 0,13s; tổng SUM(root_quantity*price) toàn bảng mới = cũ (4.418.053.565.083,12); HĐ chỉ dịch vụ (32326, 30515, 11289, 20990) có dòng 0đ. HĐ 32326 theo công thức báo cáo: DS theo HĐ 20.025.000, DS tiêu chuẩn 27.234.000.
- [x] Local tinker popup `searchQuantityContractSales`: 28 HĐ có hàng ra kết quả giống hệt code cũ (md5 khớp); thêm 3 HĐ chỉ dịch vụ (76, 1009, 1440).
- [ ] Chưa chạy toàn bộ báo cáo trên UI (tài khoản test local không đăng nhập được) → kiểm sau deploy với NV Lâm tháng 11.
- [x] 05/12 push: develop_02 `55ee77ea58`, gop_db `1a25d53ee3` (cherry-pick qua worktree tạm, đã xoá). Không cần migrate.
- [ ] Deploy (user) → kiểm BC NV Lâm tháng 11 có HĐ_TPE_HN_KD2_26_1627.

### Checkpoint — 2026-12-05 (wrap up tự động)
Vừa hoàn thành: helper `FirmContractRevenueLines` + thay 42 chỗ INNER joinSub (12 file, gồm popup Chi tiết HĐ dùng chung + phụ lục); ✓push develop_02 `55ee77ea58` + gop_db `1a25d53ee3`. Không cần migrate.
Đang dở: chưa chạy toàn bộ báo cáo trên UI (tài khoản test local không đăng nhập ERP).
Bước tiếp theo: sau deploy mở BC plan-department-by-employee NV Lâm T11 — HĐ_TPE_HN_KD2_26_1627 phải ra DS theo HĐ 20.025.000, DS tiêu chuẩn 27.234.000, popup có HĐ. Lưu ý: ~110 HĐ chỉ dịch vụ 2026 được cộng thêm, cả các tháng đã qua.
