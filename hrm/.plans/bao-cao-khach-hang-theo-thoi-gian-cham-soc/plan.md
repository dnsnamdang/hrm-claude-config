# Báo cáo khách hàng theo thời gian chăm sóc (ERP → HRM) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Màn `/customer-care/report/customer-care-interval` trên HRM cho ra cùng số liệu với ERP `report/customer-care-interval` (trừ 3 lỗi đã chốt sửa), theo đúng khuôn báo cáo HRM (bảng cây, popup drill đủ In/Excel, In, Xuất Excel).

**Architecture:** BE tách 2 lớp: `CustomerCareIntervalCalculator` (thuần PHP, không DB — xếp khoảng + gom tỉnh, test bằng unit test) và `CustomerCareIntervalReportService` (tham số + phạm vi + truy vấn UNION 2 bảng chứng từ + cache). Controller dùng `LimitsPrintListRows` + `ServesDrillListPrint` y màn anh em `Modules/Sale/Http/Controllers/V1/WarrantyRepairServiceReportController.php`. FE copy khuôn `pages/sale/warranty-repair-service-report/` (cùng bộ drill + print dùng chung).

**Tech Stack:** Laravel 8 modules (`Modules/CustomerCare`), PHPUnit (DB thật `erp_hrm_check`), Nuxt 2 / Vue 2, Playwright (`e2e/`).

**Spec:** `HRM/.plans/bao-cao-khach-hang-theo-thoi-gian-cham-soc/design.md` (đọc trước, mục 3 = logic ERP, mục 6 = 3 lỗi sửa).

## Global Constraints

- Mã quyền: `customer_care.bao_cao_khach_hang_theo_thoi_gian_cham_soc.view` (dùng lại, KHÔNG tạo mã mới).
- API prefix: `customer-care/report/customer-care-interval` (module CustomerCare). FE route: `/customer-care/report/customer-care-interval`.
- Menu label giữ nguyên: `Báo cáo khách hàng theo thời gian chăm sóc`.
- "Công ty hiện tại" = `\App\Support\CurrentCompany::id()`; null ⇒ `whereRaw('1 = 0')`.
- Nguồn: Báo giá = `firm_quotations` ∪ `wr_service_quotations`; Hợp đồng = `firm_contracts` ∪ `wr_service_contracts`. Không lọc trạng thái, không có soft delete (đã kiểm model ERP — boot chỉ có hook `created`).
- Cấu hình: bảng `company_interval_customer_cares` (`company_id`, `month`), CHỈ ĐỌC, sắp `month` tăng dần.
- Nhãn khoảng (m1<…<mk): `< m1 tháng` · `Từ m(i-1) đến < mi tháng`. Không có nhãn `> mk`.
- Mốc khoảng N: `Carbon::today()->subMonths(N)` (cùng cách trừ tháng của ERP), điều kiện `last_at >= mốc`, KHÔNG cận trên.
- Số kiểu `1,234` (`number_format`/`toLocaleString('en-US')`); ô Excel số thật `#,##0`; `.text-muted` cấm dùng (đỏ) → `#6b7280`.
- Nhân viên hiển thị bằng `employeeOptionLabel()` (BE) = `Tên - Mã phòng - Mã NV`.
- Không commit/push (CLAUDE.md HRM) — bước "Commit" trong plan đổi thành "dừng cho user review diff".
- phpunit KHÔNG chạy 2 process song song (DB thật dùng chung).

## Review Focus

1. **Khách có chứng từ của nhiều người lập** → ô khoảng hiện người lập của chứng từ MỚI NHẤT; hoà ngày giờ ⇒ chọn `created_by` nhỏ hơn (cố định, test ở Task 1).
2. **Công ty chưa có cấu hình** → `intervals: []`, bảng hiện dòng xám "Công ty chưa cấu hình khoảng thời gian chăm sóc", không 500 (test Task 2).
3. **Người phạm vi Công ty gửi `company_id` khác** → bị bỏ qua, chỉ thấy công ty hiện tại (fail-closed; test Task 2).
4. **Chứng từ lập hôm nay** → vào khoảng nhỏ nhất (lỗi 2 ERP; test Task 1 + Task 2).
5. **Khách không có tỉnh / người lập không có phòng ban** → ERP INNER JOIN nên bị loại; HRM giữ y (khớp số), test Task 2 khẳng định khách đó KHÔNG xuất hiện.

---

### Task 1: Bộ tính khoảng thuần (Calculator)

**Files:**
- Create: `hrm-api/Modules/CustomerCare/Services/Report/CustomerCareIntervalCalculator.php`
- Test: `hrm-api/tests/Unit/CustomerCare/CustomerCareIntervalCalculatorTest.php`

**Interfaces:**
- Produces:
  - `CustomerCareIntervalCalculator::intervals(array $months): array` → `[['key'=>'m2','month'=>2,'label'=>'< 2 tháng'], ['key'=>'m6','month'=>6,'label'=>'Từ 2 đến < 6 tháng'], …]` (đã sort tăng, bỏ trùng).
  - `CustomerCareIntervalCalculator::classify(iterable $rows, array $months, Carbon $today): array` — `$rows` mỗi phần tử có `customer_id, customer_name, province_id, province_name, created_by, employee_label, last_at` (chuỗi datetime). Trả danh sách khách đã gom: `[['customer_id','customer_name','province_id','province_name','created_by','employee_label','last_at','interval'=> 'm6'|null]]` — 1 dòng/khách.
  - `CustomerCareIntervalCalculator::groupByProvince(array $customers, array $intervals, int $condition): array` — `$condition` 1 Tất cả · 2 Có phát sinh · 3 Không phát sinh. Trả `[['province_id','province_name','total','total_none','counts'=>['m2'=>n,…],'customers'=>[…]]]`.

- [x] **Step 1: Viết test thất bại** — các case, `$today = Carbon::parse('2026-12-01')`, months `[24, 2, 6, 9, 12]`:
  - `test_intervals_nhan_dung_va_sap_tang`: labels = `['< 2 tháng','Từ 2 đến < 6 tháng','Từ 6 đến < 9 tháng','Từ 9 đến < 12 tháng','Từ 12 đến < 24 tháng']`.
  - `test_chung_tu_hom_nay_vao_khoang_nho_nhat`: last_at `2026-12-01 15:30:00` ⇒ `m2`.
  - `test_bien_moc_bao_gom_ngay_moc`: `2026-10-01 00:00:00` ⇒ `m2`; `2026-09-30 23:59:59` ⇒ `m6`.
  - `test_cu_hon_moc_lon_nhat_la_chua_phat_sinh`: `2024-11-30 10:00:00` ⇒ `null`; `2024-12-01 00:00:00` ⇒ `m24`.
  - `test_khach_lay_nguoi_lap_chung_tu_moi_nhat`: 2 dòng cùng khách (created_by 5 ngày 2026-11-01, created_by 9 ngày 2026-11-20) ⇒ `created_by` 9; hoà giờ ⇒ created_by nhỏ hơn.
  - `test_group_dem_va_loc_dieu_kien`: 3 khách cùng tỉnh (m2, m6, null) ⇒ `total=3,total_none=1,counts=['m2'=>1,'m6'=>1,'m9'=>0,'m12'=>0,'m24'=>0]`; condition 2 ⇒ 2 khách, total 2; condition 3 ⇒ 1 khách.
  - `test_thu_tu`: tỉnh sắp theo tên (collation tiếng Việt: dùng `Collator('vi_VN')` nếu có, không thì `strcmp` của chuỗi bỏ dấu); trong tỉnh: có phát sinh trước, `last_at` mới trước; chưa phát sinh sau, `last_at` mới trước.
- [x] **Step 2: Chạy, thấy FAIL** — `cd hrm-api && vendor/bin/phpunit tests/Unit/CustomerCare/CustomerCareIntervalCalculatorTest.php` → "Class … not found".
- [x] **Step 3: Cài 3 hàm static** trong file trên. Mốc của tháng N = `$today->copy()->startOfDay()->subMonths(N)`; khách xếp vào khoảng N nhỏ nhất có `last_at >= mốc`.
- [x] **Step 4: Chạy lại, PASS.**
- [x] **Step 5: Dừng cho user review diff.**

### Task 2: Service báo cáo + API index/filter-options + quyền

**Files:**
- Create: `hrm-api/Modules/CustomerCare/Services/Report/CustomerCareIntervalReportService.php`
- Create: `hrm-api/Modules/CustomerCare/Http/Controllers/V1/CustomerCareIntervalReportController.php`
- Modify: `hrm-api/Modules/CustomerCare/Routes/api.php` (nhóm mới cạnh `/report/install-delivery-repair`, ~L568)
- Modify: `hrm-api/app/Support/Permissions/Catalog/customer_care.php` (~L710: `platforms => ['erp','hrm']`)
- Test: `hrm-api/tests/Feature/CustomerCareInterval/ReportApiTest.php` + `CustomerCareIntervalFixture.php` (trait, khuôn `tests/Feature/PotentialCustomerTracking/TrackingFixture.php`: `actAs`, `grant`, `moveEmployee`, dọn dữ liệu ở `tearDown`)

**Interfaces:**
- Consumes: Task 1.
- Produces (service):
  - `const PERMISSION = 'customer_care.bao_cao_khach_hang_theo_thoi_gian_cham_soc.view'`
  - `scopeLevel(): string` → `all|company|department|part|own` (từ `CurrentPermission::scope(PERMISSION)`, khuôn `WarrantyRepairServiceReportService::scopeLevel`).
  - `context(Request $r): array` → `scope, target ('quotation'|'contract', mặc định quotation, sai ⇒ 422), condition (1|2|3, mặc định 1), company_id (chỉ nhận khi scope all; còn lại = CurrentCompany::id()), department_id (all|company), part_id (≠ own), area_ids[], province_ids[], customer_id, config_company_id`. Mảng nhận dạng `"7,8"` (dùng `WarehouseStockReportService::ids`).
  - `months(int $companyId): array` — đọc `company_interval_customer_cares`.
  - `customers(array $ctx): array` — kết quả `classify` (cache `Cache::remember` 5 phút, khoá = md5(ctx + auth id + ngày)).
  - `report(Request $r, bool $paginate = true): array` → `{generated_at, intervals, summary:{total, active, none, counts}, groups, meta:{total, per_page:10, current_page}}`; `summary` + dòng TỔNG tính trên TOÀN BỘ nhóm, `groups` cắt theo trang.
  - `filterOptions(): array` → `{scope, org:{is_all_company,is_company,is_department,is_part, can_change_company}, areas:[{id,name}], provinces:[{id,name,area_id}], intervals (của CurrentCompany)}`.
- Phạm vi (y ERP `filter()`, KHÔNG cộng OR "của tôi"): all ⇒ không lọc; company ⇒ `ep.company_id = CurrentCompany::id()`; department ⇒ `ep.department_id = <info người xem>.department_id`; part ⇒ `ep.part_id = <info>.part_id`; own ⇒ `x.created_by = auth()->id()`.
- Truy vấn mỗi bảng: `JOIN customers c ON x.customer_id=c.id JOIN provinces p ON c.province_id=p.id JOIN employees e ON x.created_by=e.id JOIN employee_infos ep ON e.employee_info_id=ep.id JOIN departments d ON ep.department_id=d.id`, `SELECT c.id customer_id, CONCAT(c.code,' - ',c.fullname) customer_name, p.id province_id, p.name province_name, x.created_by, MAX(x.created_at) last_at, ep.fullname, d.code dept_code, e.code emp_code`, `GROUP BY c.id, p.id, x.created_by`; 2 bảng `unionAll`. Lọc org/khu vực/tỉnh/khách như ERP (`ep.*`, `c.province_id`, `c.id`).
- Route: nhóm prefix `/report/customer-care-interval`, `middleware => 'checkPermission:customer_care.bao_cao_khach_hang_theo_thoi_gian_cham_soc.view'`, `GET /` → index, `GET /filter-options` → filterOptions (các route còn lại thêm ở Task 3–4).

- [x] **Step 1: Viết test thất bại** (`ReportApiTest`, dữ liệu tự dựng: 2 khách mới, 1 tỉnh, NV lập ở cty 1):
  - `test_khong_quyen_bi_chan_403`.
  - `test_bao_gia_hom_nay_vao_cot_dau`: firm_quotation `created_at = now()` ⇒ group tỉnh có `counts.m2 = 1` (cty 1 cấu hình 2,6,9,12,24).
  - `test_union_hai_bang_lay_moi_nhat`: firm_quotation 400 ngày trước + wr_service_quotation 20 ngày trước cùng khách ⇒ khoảng `m2`, người lập = người lập wr.
  - `test_chi_tieu_hop_dong_doc_bang_hop_dong`: target=contract chỉ thấy firm_contracts/wr_service_contracts.
  - `test_pham_vi_cong_ty_bo_qua_company_id_khac`: người scope 3 gửi `company_id=2` ⇒ chỉ dữ liệu `CurrentCompany::id()`.
  - `test_pham_vi_phong_ban_theo_phong_cua_nguoi_lap`: người scope 2 chỉ thấy chứng từ do NV cùng `department_id` lập.
  - `test_tong_cty_chon_cong_ty_khac_dung_cau_hinh_cong_ty_do`: scope 4 chọn cty 2 ⇒ `intervals[0].label = '< 3 tháng'` (lỗi 3).
  - `test_cong_ty_chua_cau_hinh_tra_intervals_rong`: cty không có dòng cấu hình ⇒ 200, `intervals = []`, `groups = []`.
  - `test_khach_khong_tinh_bi_loai`: khách `province_id NULL` không xuất hiện.
  - `test_phan_trang_theo_tinh_summary_toan_bo`: 11 tỉnh ⇒ trang 1 có 10 group, `meta.total = 11`, `summary.total` = tổng cả 11.
- [x] **Step 2: Chạy, FAIL** — `vendor/bin/phpunit tests/Feature/CustomerCareInterval/ReportApiTest.php`.
- [x] **Step 3: Catalog** thêm `'hrm'` vào `platforms`; chạy `php artisan permission:catalog-sync`.
- [x] **Step 4: Cài service + controller (`run()` bọc lỗi y `WarrantyRepairServiceReportController::run`) + route.** Ô khoảng của khách trả `cells: {m2: {date:'dd/mm/yyyy', employee: employeeOptionLabel(...)}}`.
- [x] **Step 5: PASS. Đo thời gian `GET /` không lọc trên DB local (Báo giá, cty 1, scope 4) bằng `curl -w '%{time_total}'`; ghi số vào STATUS phần ghi chú.** > 2s ⇒ báo user trước khi tiếp (đề xuất index `firm_quotations(customer_id, created_by, created_at)` — bảng ERP, KHÔNG tự thêm migration).
- [x] **Step 6: Dừng cho user review diff.**

### Task 3: Popup drill — item-list + In/Excel danh sách

**Files:**
- Modify: service + controller Task 2; routes thêm `GET /item-list`, `/item-list/print-list-data` (→ `itemListPrintData`), `/item-list/export` (→ `itemListExport`).
- Test: `hrm-api/tests/Feature/CustomerCareInterval/DrillListTest.php`

**Interfaces:**
- Consumes: `customers(ctx)` Task 2; trait `Modules\Finance\Http\Controllers\Concerns\ServesDrillListPrint` + `Modules\CustomerCare\Services\Concerns\LimitsPrintListRows` + `Modules\Finance\Services\DrillListPrinter` (đọc docblock trait trước khi dùng).
- Produces: `itemList(Request $r): array` → `{rows, meta, context}`; tham số ô: `province_id` (tuỳ chọn) + `bucket` = `m<N>` | `none` | `active` | `all`. Cột (khoá chung FE/BE): `customer` (Khách hàng), `province` (Tỉnh/TP), `last_at` (Ngày chứng từ gần nhất, dd/mm/yyyy), `employee` (Người lập), `bucket_label` (Khoảng; `Chưa phát sinh` khi null). Trần 500/trang. Controller `drillListData()` trả `[$doc, $columns, $rows]`, `drillListFileName()` = `danh-sach-khach-hang-theo-thoi-gian-cham-soc`; `itemList` `unset($data['context'])` trước khi trả.

- [x] **Step 1: Test thất bại**: `test_item_list_dung_tap_da_dem` (số `rows` của `province_id=X&bucket=m2` = `counts.m2` của tỉnh X ở `GET /`); `test_bucket_none_chi_khach_chua_phat_sinh`; `test_item_list_export_la_xlsx_co_cot_khach_hang`; `test_item_list_print_tra_template`.
- [x] **Step 2: FAIL.**  - [x] **Step 3: Cài.**  - [x] **Step 4: PASS.**  - [x] **Step 5: Dừng cho user review diff.**

### Task 4: In báo cáo chính + Xuất Excel

**Files:**
- Create: `hrm-api/Modules/CustomerCare/Services/Report/CustomerCareIntervalPrintService.php` (khuôn `Modules/Sale/Services/WarrantyRepairServiceReportPrintService.php`: whitelist tham số, letterhead theo công ty đang xem — `BillIncomePrintService::headerUrl()`)
- Create: `hrm-api/Modules/CustomerCare/Exports/CustomerCareIntervalReportExport.php` (khuôn `Modules/Sale/Exports/WarrantyRepairServiceReportExport.php`)
- Modify: controller + routes `GET /print-list-data`, `GET /export`.
- Test: `hrm-api/tests/Feature/CustomerCareInterval/ExportPrintTest.php` (khuôn `tests/Feature/PotentialCustomerTracking/ExportPrintTest.php` — dựng file thật rồi đọc lại)

**Interfaces:**
- Consumes: `report($r, false)` Task 2.
- Produces: `printListData` → `{template}`; `print_mode` = `summary` (chỉ dòng tỉnh + TỔNG) | `detail` (tỉnh + khách, áp `LimitsPrintListRows`, vượt trần ⇒ 422 "Danh sách quá dài để in — vui lòng lọc hẹp lại hoặc dùng Xuất Excel"). Khổ ngang. Tiêu đề `BÁO CÁO KHÁCH HÀNG THEO THỜI GIAN CHĂM SÓC`, dòng mô tả bộ lọc (Chỉ tiêu · Điều kiện · Công ty · Khu vực · Tỉnh · Khách hàng). Excel: toàn bộ (không phân trang), cây tỉnh → khách, ô "N khách" là SỐ thật `#,##0` (nhãn "khách" đặt ở tiêu đề cột hoặc cột riêng, builder chọn), nhãn cột khoảng giống màn.

- [x] **Step 1: Test thất bại**: `test_excel_o_dem_la_so_that`; `test_excel_nhan_cot_cuoi_khong_co_dau_lon_hon` (không chứa `> 24`; chứa `Từ 12 đến < 24 tháng`); `test_print_summary_khong_co_dong_khach`; `test_print_detail_vuot_tran_422`.
- [x] **Step 2: FAIL.**  - [x] **Step 3: Cài.**  - [x] **Step 4: PASS.**
- [x] **Step 5: Đo `GET /export` không lọc** — > 2s thì chuyển sang `export-rows` + `listExportFile.js` (design 5.6) và báo user.
- [x] **Step 6: Dừng cho user review diff.**

### Task 5: FE trang báo cáo + menu

**Files:**
- Create: `hrm-client/pages/customer-care/report/customer-care-interval/index.vue`, `api.js` (`export const API = 'customer-care/report/customer-care-interval'`), `components/CciSummary.vue`, `components/CciTable.vue` (copy khuôn `pages/sale/warranty-repair-service-report/` — `WrsSummary.vue`, `WrsTable.vue`, cùng mixin drill/print; `DrillNum`/`InfoTip` copy từ `pages/assign/report/potential-customer-tracking/components/`)
- Modify: `hrm-client/components/subsystem-menu/customer-care.js` L159-171 — thêm `link: '/customer-care/report/customer-care-interval'`, `codes: ['customer_care.bao_cao_khach_hang_theo_thoi_gian_cham_soc.view']`, KHÔNG đổi label.
- Test: `e2e/tests/customer-care-interval-report.spec.ts` (khuôn spec báo cáo có sẵn trong `e2e/`)

**Interfaces:**
- Consumes: API Task 2–4.
- Bộ lọc (`V2BaseSmartFilterPanel floating`, `reportAutoSearchMixin`): `V2BaseCompanyDepartmentFilter` (theo `org` của filter-options) · Chỉ tiêu (`quotation` Báo giá / `contract` Hợp đồng, mặc định Báo giá) · Điều kiện lọc KH (1 Tất cả / 2 Có phát sinh / 3 Không phát sinh) · Khu vực (nhiều) · Tỉnh/TP (nhiều, lọc theo khu vực đã chọn) · Khách hàng (select tìm server có sẵn của HRM — grep `customers/search` trong `pages/` rồi dùng đúng component đó). Không placeholder trùng nhãn.
- Bảng `table.rsum-tb`: STT (`reportSeq`: tỉnh `i`, khách `i.j`) · Khách hàng · 1 cột/khoảng. Dòng tỉnh: `Tên tỉnh (N khách - M khách chưa phát sinh)` (N, M là `DrillNum` bucket `all`/`none`), ô khoảng `DrillNum` (bucket `m<N>`) + " khách". Dòng khách: ô khoảng `dd/mm/yyyy - <employee>`. Dòng TỔNG cuối. `intervals = []` ⇒ dòng xám `#6b7280` "Công ty chưa cấu hình khoảng thời gian chăm sóc". `V2BasePagination` 10 tỉnh/trang.
- `.rsum`: Tổng khách (`all`) · Có phát sinh (`active`) · Chưa phát sinh (`none`) + 1 ô/khoảng; chỉ tiêu 0 ẩn trừ ô tổng.
- Header-actions: In (`V2BaseReportPrintModal`, `printModes` summary/detail) + Xuất Excel (`secondary status="success"` size sm `btn-compact`, link `?token=`).

- [x] **Step 1: Viết spec e2e thất bại**: mở trang, thấy cột `< 2 tháng` … `Từ 12 đến < 24 tháng`; bấm 1 `DrillNum` ⇒ popup có đúng 3 nút `In danh sách`, `Xuất Excel danh sách`, `Đóng`; đổi Chỉ tiêu ⇒ tự gọi lại API; menu CSKH sau bán → Báo cáo có link tới trang.
- [x] **Step 2: Chạy FAIL** — `cd e2e && PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH" npx playwright test customer-care-interval-report` (API :8000, client :3000 đang chạy).
- [x] **Step 3: Cài trang + menu.**
- [x] **Step 4: PASS.**
- [x] **Step 5: Tự kiểm grep** (đều phải RỖNG):
  - `grep -rn '<input \|<textarea\|<select \|<button \|<label \|class="btn \|class="form-control' pages/customer-care/report/customer-care-interval/ | grep -v V2Base`
  - `grep -rnE "toLocaleString\(\s*'vi-VN'" pages/customer-care/report/customer-care-interval/`
  - `grep -rn "text-muted\|can[A-Za-z]*\s*=\s*true" pages/customer-care/report/customer-care-interval/`
- [x] **Step 6: Dừng cho user review diff.**

### Task 6: Đối chiếu số với ERP + bàn giao

- [x] **Step 1:** Chạy ERP local và HRM cùng DB, cùng bộ lọc (Tổng cty, cty 1, Báo giá, 2 tỉnh có nhiều khách; lặp với Hợp đồng). Đối chiếu từng tỉnh: tổng khách, số chưa phát sinh, số mỗi cột. Chênh lệch CHỈ được phép ở cột cuối (đổi nhãn, cùng số) và khách có chứng từ lập hôm nay. Ghi bảng đối chiếu vào `HRM/.plans/bao-cao-khach-hang-theo-thoi-gian-cham-soc/doi-chieu-erp.md`.
- [x] **Step 2:** Lặp 1 lần với tài khoản phạm vi Phòng ban (cấp quyền tạm qua fixture/`/admin/roles` local, gỡ sau).
- [x] **Step 3:** Chạy cả bộ test (tuần tự): `vendor/bin/phpunit tests/Unit/CustomerCare tests/Feature/CustomerCareInterval`.
- [x] **Step 4:** Cập nhật `HRM/.plans/STATUS.md` (dòng đang làm → xong, ghi "CHƯA catalog-sync prod — chạy `~/build_tpe.sh`" + "phải cấp mã cho vai trò ở `/admin/roles` nếu vai trò ERP chưa có"), ghi chú QA: popup drill là tính năng HRM thêm so với ERP; 3 lỗi ERP đã sửa (design mục 6).

### Checkpoint — 2026-12-01 18:00 (wrap up)
Vừa hoàn thành: Task 1–6 xong; review sửa I1 (cache key gồm số tháng), I2 (cty mặc định), M1–M6 (M7 giữ nguyên có chủ ý). Test unit 8 + feature 28 + e2e 2 xanh. Đối chiếu ERP 0 tỉnh lệch (`doi-chieu-erp.md`). Commit develop đã push: hrm-api `69529dc93`, hrm-client `ea0e62036` (e2e `4af6904` chỉ local, repo e2e không có remote).
Đang làm dở: —
Bước tiếp theo: deploy prod chạy `~/build_tpe.sh` (catalog-sync mã `customer_care.bao_cao_khach_hang_theo_thoi_gian_cham_soc.view` thêm `hrm`); cấp mã ở `/admin/roles` nếu vai trò chưa có. Chưa cherry-pick gop_db.
Blocked: —
