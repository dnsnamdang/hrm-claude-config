# Plan — Báo cáo khách hàng theo nhân viên kinh doanh (@khoipv)

Nhánh: hrm-api `develop` · hrm-client `develop` (cả 2 checkout từ `gop_db`). CHƯA commit.
Nguồn ERP: `ReportController::customerCareIntervalByEmployee*` + `App\Services\Reports\CustomerCareIntervalByEmployeeReportService`
+ `resources/views/reports/customer_care_interval_by_employee/index.blade.php`. Menu ERP: Báo cáo CSKH.
Khuôn HRM: màn anh em `pages/customer-care/report/customer-care-interval` (nguyentrancu97, 01/12 — đã `git pull` client để có FE).

## Phase 1 — Port màn
### BE
- [x] Mở `CustomerCareIntervalReportService` cho kế thừa (private→protected `rows/sourceQuery/applyFilters`, hook `sourceSelect()`,
      `self::PERMISSION`→`static::`) + tách `CustomerCareIntervalCalculator::cutoffs()/intervalOf()` — user đồng ý 01/12; test màn cũ 36/36 OK
- [x] Catalog: mã `customer_care.bao_cao_khach_hang_theo_nhan_vien_kinh_doanh.view` thêm platform `hrm`
- [x] `CustomerCareByEmployeeCalculator` (1 dòng / cặp NV–khách như ERP; cây Phòng ban ▸ NV ▸ Tỉnh ▸ Khách)
- [x] `CustomerCareByEmployeeReportService` (kế thừa; ô lọc Nhân viên; danh sách NV theo phạm vi ở filter-options; bảng chính không trả khách)
- [x] `CustomerCareByEmployeePrintService` (In tổng hợp/chi tiết, export-rows, drill list) + controller + 8 route `/report/customer-care-by-employee`
- [x] Test feature `tests/Feature/CustomerCareByEmployee/ReportApiTest.php` 9/9 OK
### FE
- [x] Trang `pages/customer-care/report/customer-care-by-employee` (index + CcbeTable 4 cấp + CcbeSummary + CcbeItemModal + DrillNum)
- [x] Menu CSKH sau bán › Báo cáo: gắn link + codes (`components/subsystem-menu/customer-care.js`)
- [x] Compile (vue-template-compiler + babel) OK; Nuxt dev trả 200
- [ ] User kiểm trên trình duyệt

### Phản hồi user 01/12
- [x] Cấp quyền local: `on_hrm=1` cho mã + grant vai trò "Quản trị (local)" (100216, cty 1, scope 4) — role Super admin 18 có company_id NULL nên PermissionChecker bỏ qua
- [x] "Khu vực" → "Vùng" (danh mục `areas` đã đổi tên ở Dữ liệu gốc). Logic lọc giữ nguyên (`provinces.area_id`); sửa nhãn ô lọc FE + dòng mô tả bản in/Excel
      (đè `filterLabels()` ở lớp con), ô Vùng có 🔒 cho vùng đã khoá còn tỉnh gắn vào (`LockedCatalogOptions::activeOrUsed`, #11736). Test 10/10.
      Chưa sửa màn anh em (vẫn ghi "Khu vực") — báo user. DB local: bảng `areas` RỖNG, 45 tỉnh trỏ `area_id` tới vùng không tồn tại ⇒ ô Vùng local trống.
- [x] E2E Playwright `e2e/tests/customer-care/customer-care-by-employee-report.spec.ts` — 11/11 đạt (user 13, cty 1). Fixture: 2 dòng `areas`
      tạm (id = area_id tỉnh đang trỏ tới), dọn theo id ở afterAll (đã kiểm còn 0). Không phát hiện lỗi màn; 3 lỗi gặp đều do test
      (chữ TỔNG CỘNG in hoa bằng CSS, so chuỗi có xuống dòng, bộ đệm python 1MB khi đọc Excel 12k dòng).

### Checkpoint — 2026-12-01
Vừa hoàn thành: port BE + FE, test BE 9/9 (màn anh em 36/36 sau khi sửa dùng chung).
Đang làm dở: —
Bước tiếp theo: user mở `/customer-care/report/customer-care-by-employee` kiểm UI; deploy chạy `php artisan permission:catalog-sync` rồi cấp mã ở `/admin/roles`.
Blocked:
