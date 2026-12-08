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

## Redmine #12390 — QA 02/12 (5 ý)
1. Ổ khoá xem bản ghi đã khoá ở ô Vùng + Tỉnh/TP · 2. Bộ lọc "Đến cấp" · 3. Đổi tên cột "Khách hàng" theo đúng giá trị trong cột
· 4. Tuỳ chỉnh cột · 5. Xuất Excel cho chọn cột (như In)
### BE
- [x] `filterOptions`: `provinces` qua `LockedCatalogOptions::activeOrUsed` (tỉnh khoá còn khách trỏ tới) kèm `is_locked`
- [x] `report()`: `level=4` ⇒ trả sẵn lượt khách đầu (CUSTOMER_PREVIEW) mỗi tỉnh để bảng bung tới khách không phải gọi N request
- [x] PrintService: `cols` (khoá khoảng) lọc cột khoảng cho In + Excel; Excel nhận `print_mode` summary/detail; tên cột "Phòng ban / Nhân viên / Tỉnh/TP / Khách hàng"
- [x] Test feature bổ sung 3 test (chọn cột In/Excel + Excel tổng hợp, level=4, tỉnh khoá) — 13/13 OK
### FE
- [x] Ô Vùng + Tỉnh/TP: `keepLockedOptions` + `lockToggle` (công tắc 🔒)
- [x] Ô chọn cấp trong tiêu đề cột (Chỉ phòng ban / Đến nhân viên / Đến tỉnh/TP / Đến khách hàng)
- [x] Đổi tên cột · Tuỳ chỉnh cột (`columnCustomizationMixin`, key `cc_report_customer_care_by_employee`)
- [x] In + Xuất Excel chọn cột (`printModes[].columns` = từng khoảng; `ExportModeModal pick-columns`)
- [x] Compile template + babel OK; Nuxt dev trả 200 (chưa mở trình duyệt)
- [x] Vị trí ô "Đến cấp": đặt trong tiêu đề cột cây theo skill report-styles (không đặt trong panel lọc); mặc định "Đến tỉnh/TP" = cách bung cũ
- [ ] User kiểm trên trình duyệt: công tắc 🔒 Vùng/Tỉnh, đổi cấp 1→4 (cấp 4 tải lại kèm khách), ẩn/kéo cột khoảng, In + Xuất Excel bỏ bớt cột

### Checkpoint — 2026-12-03
Vừa hoàn thành: #12390 đủ 5 ý (BE 3 file + test, FE index.vue + CcbeTable.vue)
Đang làm dở: —
Bước tiếp theo: user mở `/customer-care/report/customer-care-by-employee` kiểm UI
Blocked:

## Redmine #12391 — QA 02/12 (4 ý)
1. Thêm ô lọc Khu vực kinh doanh (có 🔒) · 2. Mặc định đưa Công ty / Phòng ban / Bộ phận / Nhân viên lên hàng 1
· 3. Tooltip ý nghĩa + nguồn số cho cột và thẻ số · 4. ERP 4.236 vs HRM 4.419 phiếu (Báo giá · Tất cả · TPE) → check phạm vi
### Điều tra ý 4
- [x] Đối chiếu ERP `CustomerCareIntervalByEmployeeReportService` + blade `customer_care_interval_by_employee/index.blade.php`
  → KHÔNG lệch phạm vi: truy vấn / lọc phạm vi ERP y HRM. Lệch do dòng "Tổng cộng" ERP là `totalNumber` cộng ở JS từ `$scope.data`
  = chỉ các phòng ban của TRANG ĐANG XEM (10 phòng/trang, blade dòng 351–360) và chỉ cộng các cột khoảng (bỏ khách chưa phát sinh).
  HRM "Tổng khách" = mọi phòng ban (lỗi ERP đã ghi trong docblock service). Local cty 1: 17 phòng, trang 1 = 5.936 / toàn bộ 10.835.
  QA kiểm: ERP sang trang 2 thì "Tổng cộng" đổi. Không sửa code HRM.
### BE
- [x] `context()` + `applyFilters()`: `business_area_ids` (KH thuộc KVKD qua `customers.ward_id → business_area_wards`)
- [x] `filterOptions`: `business_areas` đang hoạt động + đã khoá còn KH trỏ tới (kèm `is_locked`, `province_id`)
- [x] `filterLabels`: dòng "Khu vực kinh doanh" trên bản in / Excel · test feature `test_loc_khu_vuc_kinh_doanh` — 14/14 OK
### FE
- [x] Ô "Khu vực kinh doanh" (chọn nhiều, `keepLockedOptions` + `lockToggle`, lọc theo Tỉnh/TP đang chọn)
- [x] Đổi thứ tự ô lọc: khối tổ chức + Nhân viên lên đầu
- [x] Tooltip ⓘ (`ReportInfoTip`) ở tiêu đề cột cây + từng cột khoảng + từng thẻ số khối tổng hợp
- [x] Compile template + babel 4 file OK; Nuxt dev 200 (chưa mở trình duyệt)
- [ ] User kiểm trên trình duyệt: hàng 1 bộ lọc, ô KVKD + 🔒, hover ⓘ ở tiêu đề cột + thẻ số

- [x] User yêu cầu sửa ERP (repo `D:\laragon\www\erp`, nhánh `gop_db`, chưa commit): `ReportController::customerCareIntervalByEmployeeSearchData`
      trả thêm `summary_months` (đếm khách có giá trị theo từng khoảng trên TOÀN BỘ phòng ban, cùng công thức `getTable()`); blade
      `customer_care_interval_by_employee/index.blade.php` dùng nó cho dòng Tổng cộng + các ô tổng cột. Tinker cty 1: trang 1 và 2 đều
      tổng 10.835 (= HRM), trước là theo trang.

### Checkpoint — 2026-12-03 (2)
Vừa hoàn thành: #12391 (KVKD, thứ tự ô lọc, tooltip; ý lệch số = lỗi tổng theo trang của ERP)
Đang làm dở: —
Bước tiếp theo: user kiểm UI #12390 + #12391; trả lời QA ý 4
Blocked:

## Redmine #12392 — QA 02/12 (4 ý)
1. Popup bấm số: bỏ tìm nhanh theo phòng ban, thêm ô chọn Phòng ban · 2. Dòng Tổng cộng lên ngay sau tiêu đề bảng
· 3. Bản in cân đối độ rộng cột · 4. Tách "Các khoảng thời gian chăm sóc" thành từng khoảng ở popup In — ĐÃ làm ở #12390
### BE
- [x] `itemList` trả `department_id`; PrintService `drillList`: lọc `f_department_id`, tìm `q` bỏ Phòng ban, dòng info "Phòng ban"
- [x] Bản in + Excel: dòng TỔNG CỘNG lên đầu (ngay sau tiêu đề); in: colgroup STT hẹp, cột cây rộng, cột khoảng chia đều phần còn lại
- [x] Test: sửa thứ tự dòng Excel + `test_popup_loc_phong_ban_va_tim_bo_phong_ban` — 15/15 OK
### FE
- [x] `CcbeItemModal`: ô tìm chỉ mã/tên khách + nhân viên; `V2BaseSelectInModal` Phòng ban (từ các dòng popup), emit `f_department_id`
- [x] `CcbeTable`: dòng TỔNG lên đầu tbody
- [x] Compile 2 file OK; Nuxt dev 200 (chưa mở trình duyệt)
- [ ] User kiểm: popup ô Phòng ban + In/Excel danh sách theo phòng; TỔNG đầu bảng; bản in cột cân đối

### Checkpoint — 2026-12-03 (3)
Vừa hoàn thành: #12392 (ý 4 đã có từ #12390)
Đang làm dở: —
Bước tiếp theo: user kiểm UI #12390–#12392
Blocked:

### 2026-12-08 — Redmine #12390 phản hồi QA 08/12: "căn lại lề ngày ở phần KH"
- [x] Dòng khách hàng: ngày chăm sóc ở các cột khoảng thời gian đang căn GIỮA, lệch với số "N khách" (căn phải) của dòng nhóm cùng cột
  → `CcbeTable.vue` `.rsum-tb td.ccbe-date` center → right
- [x] Đồng bộ bản In / Excel: `CustomerCareByEmployeePrintService` ô ngày dòng khách `text-align:center` → `right`
- Kiểm: compile template FE OK; `php -l` OK. CHƯA mở trình duyệt, CHƯA commit

### 2026-12-08 — Redmine #12392 phản hồi QA 04/12: popup Xuất Excel "bỏ phần text thừa + cắt bớt khoảng trắng"
- [x] Tiêu đề "Xuất Excel báo cáo khách hàng theo nhân viên kinh doanh" → "Xuất Excel"; bỏ dòng ghi chú dưới danh sách cột; bỏ khoảng trắng dưới "Kiểu xuất"
  → thay popup cũ `ExportModeModal` (của Thẻ kho) bằng `V2BaseReportPrintModal action="export"` (khuôn chuẩn #12179, cùng khuôn popup In của màn):
  ghi chú "cột luôn có" vào tooltip icon (i). KHÔNG sửa component dùng chung (`ExportModeModal` còn 8 màn kho/bán hàng dùng).
- Kiểm: compile template FE. CHƯA mở trình duyệt, CHƯA commit
- [x] User 08/12: bỏ câu "Lấy toàn bộ kết quả đã lọc (không theo trang)." khỏi `FIXED_NOTE` (tooltip (i) popup In + Xuất Excel)
- [x] User 08/12 chốt: popup Xuất Excel KHÔNG có nhãn "Kiểu xuất" (giống popup In chuẩn `V2BaseReportPrintModal`), không thêm lại
