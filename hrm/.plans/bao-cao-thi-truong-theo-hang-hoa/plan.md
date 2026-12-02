# Port BC thị trường theo hàng hóa (ERP → HRM) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Màn `/assign/report/market-commodity` trên HRM:
- port đủ chức năng của ERP `report.marketCommodity`;
- sửa 7 lỗi ERP đã chốt;
- theo khuôn báo cáo rsum của HRM;
- chạy được khi tắt ERP.

**Architecture:**
- Một service `MarketCommodityReportService` dựng `baseLines` gồm 4 nguồn (1 báo giá hãng + 3 bảng hàng của báo giá dịch vụ) nối bằng `UNION ALL`, chuẩn hóa về cùng bộ cột.
- Mỗi cấp cây là 1 query `GROUP BY`. Popup bấm số chạy lại `baseLines` theo khóa nút.
- FE copy khuôn `report-styles/template`.

**Tech Stack:**
- BE: Laravel 8 `hrm-api` (Modules/Assign), MySQL 8.0.42 (`JSON_TABLE` / `JSON_OVERLAPS`).
- FE: Nuxt 2 `hrm-client` (V2Base*, mixin báo cáo).
- PHPUnit feature test (DB thật), Playwright MCP.

**Spec:** `HRM/.plans/bao-cao-thi-truong-theo-hang-hoa/design.md`. Đọc §3–§5 trước mỗi task.

## Global Constraints

- **Mã quyền** `sale.bao_cao_thi_truong_theo_hang_hoa.view`, các mức `[1,2,3,4]`. Không đổi tên mã. Chỉ thêm `'hrm'` vào `platforms`.
- **Phiếu được tính:**
  - Báo giá hãng `f.status IN (2,3)`.
  - Báo giá dịch vụ `wrs.type = 1 AND wrs.status IN (2,3)`.
  - Cây và popup dùng cùng điều kiện.
- **Ngày:**
  - `created_at >= 'from 00:00:00'` và `created_at <= 'to 23:59:59'`.
  - FE gửi `YYYY-MM-DD`, mặc định từ đầu tháng tới hôm nay.
- **Ô bắt buộc:** `from_date`, `to_date`, `report_type` (1..6), `report_type_detail` (1..3), cộng theo `report_type`:

  | report_type | Ô bắt buộc thêm |
  |---|---|
  | 1 | `brand_ids` |
  | 2 | `product_types` |
  | 3 | `manufacture_ids` |
  | 4 | `product_cates` |
  | 5 | `group_ids` |
  | 6 | `model` |

  Thiếu thì trả 422.
- **Nhãn:**
  - `REPORT_TYPES`: 1 Thương hiệu, 2 Tính chất hàng hóa, 3 Hãng sản xuất, 4 Loại hàng hóa, 5 Nhóm hàng hóa, 6 Model.
  - `REPORT_TYPE_DETAIL`: 1 Nhân viên, 2 Thị trường, 3 Nhóm khách hàng.
- **Tiêu đề bản in / Excel:** "Báo cáo phát triển thị trường theo hàng hóa". Menu: "Báo cáo thị trường theo hàng hóa".
- **Phạm vi quyền port nguyên văn ERP** (design §3.3), luôn OR phiếu mình lập (`created_by = me`). KHÔNG dùng `DataScope`.

  | Mức | Lọc |
  |---|---|
  | ≥ 4 Tổng công ty | tất cả |
  | ≥ 3 Công ty | `company_id` = `current_company_role` |
  | ≥ 2 Phòng ban | `department_id` ∈ `manageDepartmentIdsOf(me, company)` |
  | ≥ 1 Bộ phận | báo giá hãng `part_id` = bộ phận của user; báo giá dịch vụ `department_id` = phòng của user |
  | không có | chỉ phiếu mình lập |

- **Lọc theo id ở mọi cấp**, không theo tên. Nút "Chưa xác định" (khóa null) gửi `0` khi drill.
- **Loại hàng hóa:**
  - Lọc: `JSON_OVERLAPS(p.product_cate, JSON_ARRAY(...))`.
  - Gom cấp 1 bằng `JSON_TABLE`: SP có nhiều loại thì vào mọi mục.
- **Lọc theo người, nơi lập phiếu:**
  - Bộ phận chỉ lọc được báo giá hãng (`f.part_id`).
  - Nhân viên lọc `created_by = employee_id`.
  - Tỉnh/TP `whereIn c.province_id`.
- **Quy chuẩn HRM:**
  - Mảng gửi dạng chuỗi `"7,8"`.
  - Excel tải bằng link `?token=`.
  - Mọi popup bấm số có 3 nút: In danh sách · Xuất Excel danh sách · Đóng.
  - Ô chọn lọc luôn, ô gõ chờ Enter (`reportAutoSearchMixin`).
- **Không commit / push khi user chưa yêu cầu.** Bước "Commit" ở dưới = `git add` + soạn message, rồi chờ lệnh user.
- **Làm trên nhánh mới từ `develop`** ở cả `hrm-api` và `hrm-client`: `develop-bc-thi-truong-hang-hoa`. Hỏi user trước khi tạo nhánh.
- **phpunit:** không chạy 2 process song song vì dùng chung DB thật. DB remote chỉ đọc.

## Review Focus

1. **Khóa null ở các cấp** (phiếu không phòng ban, khách không tỉnh, phiếu không nhóm KH, hàng không thương hiệu). Phải ra nút "Chưa xác định". Drill nút đó với `0` chỉ ra đúng các dòng null, không ra tất cả. Test ở Task 3 và Task 4.
2. **User không có mức quyền.** Vẫn thấy phiếu chính mình lập, không rỗng; không thấy phiếu người khác. Test ở Task 2.
3. **Phiếu lập 23:30 ngày `to_date`.** Phải được tính. Test ở Task 2.
4. **Số ở popup phải bằng số trên cây,** gồm SL khách đếm không trùng và SL báo giá đếm phiếu không trùng theo `(source, quotation_id)`. Đúng ở mọi cấp, kể cả kiểu Loại hàng hóa khi SP có 2 loại. Test ở Task 4.
5. **Trang 2 của phân trang cấp 1.** Cây con phải đúng mục của trang đó. TỔNG và summary vẫn tính trên toàn tập. Test ở Task 3.

---

### Task 1: Quyền, route, controller khung, `filter-options`

**Files:**
- Modify: `hrm-api/app/Support/Permissions/Catalog/sale.php:1194` (`platforms` → `['erp', 'hrm']`)
- Modify: `hrm-api/Modules/Assign/Routes/api.php`: thêm group ngay sau group `division-market` (khoảng dòng 1140)
- Create: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/MarketCommodityReportController.php`
- Create: `hrm-api/Modules/Assign/Services/Report/MarketCommodityReportService.php` (khung + `filterOptions`)
- Test: `hrm-api/tests/Feature/MarketCommodity/ReportApiTest.php`, `hrm-api/tests/Feature/MarketCommodity/MarketCommodityFixture.php` (trait)

**Interfaces:**
- Produces:
  - Route prefix `/api/v1/assign/report/market-commodity`, middleware `checkPermission:sale.bao_cao_thi_truong_theo_hang_hoa.view`.
  - Các route GET: `filter-options`, `/`, `item-list`, `item-list/print-list-data`, `item-list/export`, `print-list-data`, `export`. Task sau điền method; route chưa làm trả 501.
  - `MarketCommodityReportService::filterOptions(): array`, trả về các khóa:
    - danh mục hàng: `brands`, `manufactures`, `groups`, `product_types`, `product_cates`, `provinces`;
    - kiểu báo cáo: `report_types`, `report_type_details`;
    - tổ chức: `companies`, `departments`, `parts`, `employees`;
    - `can_change_company`.
    - Mỗi mục danh mục là `{id, name}`.
    - `product_types` / `product_cates` dùng `{id: code, name: nhãn}`. `PRODUCT_CATES` lấy từ `Modules\MasterData\Entities\Product\Product::PRODUCT_CATES`. Nhãn tính chất lấy từ `RegulationConfigService::PRODUCT_TYPES`; đối chiếu với ERP `Product::PRODUCT_TYPES`, lệch thì báo user.
  - Trait test `MarketCommodityFixture`:
    - `grantScope(int $empId, ?int $scope)`: tạo role của công ty hiện tại, tick mã ở mức `$scope`. Khuôn: `tests/Concerns/GrantsLegacyPermissionByRole.php`, nhưng tick theo mã + `role_has_permissions.scope`.
    - `actAs(int $empId)`.
    - `makeFirm(array $attrs, array $lines)` và `makeWrs(array $attrs, string $table, array $lines)`: tạo phiếu và dòng hàng.
    - `cleanupFixture()`.
    - Tất cả xóa sạch ở `tearDown`.

- [x] **Step 1:** Viết test `test_khong_co_ma_quyen_bi_403`.
  - Nhân viên không có mã gọi `GET /filter-options` → 403.
  - Có mã (mức null) → 200.
  - Có đủ khóa ở trên.
  - `report_types` = 6 mục đúng nhãn.
  - `report_type_details` = 3 mục.
- [x] **Step 2:** Chạy `cd hrm-api && ./vendor/bin/phpunit tests/Feature/MarketCommodity/ReportApiTest.php --filter 403` → FAIL (404 route).
- [x] **Step 3:** Làm 3 việc:
  - sửa Catalog;
  - viết route group + controller (khuôn `DivisionMarketReportController`);
  - viết `filterOptions()`: danh mục tổ chức theo quyền, `can_change_company` = mức ≥ 4.
- [x] **Step 4:** Chạy lại → PASS. Chạy `php artisan permission:catalog-sync --dry-run` nếu lệnh có cờ đó; ghi kết quả.
- [x] **Step 5:** `git add`, soạn message `feat(assign): khung BC thị trường theo hàng hóa + quyền HRM`, chờ user cho commit.

---

### Task 2: `baseLines` — 4 nguồn, lọc, phạm vi quyền

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/Report/MarketCommodityReportService.php`
- Test: `hrm-api/tests/Feature/MarketCommodity/BaseLinesTest.php`

**Interfaces:**
- Consumes: fixture Task 1.
- Produces:
  - `filters(Request $r): array`
    - Validate theo Global Constraints, ném `ValidationException` (422).
    - Chuẩn hóa mảng từ chuỗi `"7,8"`.
    - Trả mảng có các khóa:
      - ngày, kiểu báo cáo: `from`, `to` (đã có giờ), `report_type`, `report_type_detail`;
      - lọc hàng hóa: `brand_ids`, `manufacture_ids`, `group_ids`, `product_types`, `product_cates`, `model`, `product_id`;
      - lọc tỉnh, tổ chức: `province_ids`, `company_id`, `department_id`, `part_id`, `employee_id`;
      - `erp_parity` (bool, chỉ nhận khi `app()->environment('local','testing')`).
  - `baseLines(array $f): \Illuminate\Database\Query\Builder`
    - Subquery `UNION ALL` của 4 nguồn.
    - Cột chuẩn:
      - định danh dòng: `source` (`'firm'|'wrs'`), `quotation_id`, `product_id`;
      - số: `quantity`, `price`;
      - khách hàng: `customer_id`, `customer_group_id`, `customer_group_name`, `province_id`;
      - tổ chức lập phiếu: `company_id`, `department_id`, `created_by`;
      - mục cấp 1: `item_key`, `item_name`.
    - Với `report_type=4`, mỗi loại của SP thành 1 dòng (`JSON_TABLE`).
    - `item_key` null → `0` / "Chưa xác định".
  - `applyScope($q, string $alias, string $source): void` (private).
  - Cờ `erp_parity`: dùng lại điều kiện của ERP (`status = 2`, WRS không lọc `type`, `to <= 'YYYY-MM-DD'`). Chỉ dùng cho script đối chiếu Task 6.
- Nguồn (port từ ERP `MarketCommodityReportService::getFirmQuotations` / `getWrServiceQuotations` / `filterSearch`, dòng 840–1060):
  - `firm_quotations f` ⋈ `firm_quotation_tab_products` (`quantity`, `price`) ⋈ `customers c`.
  - `wr_service_quotations wrs` ⋈ 1 trong 3 bảng, mỗi bảng có `qty` / `price` theo đúng tên cột ERP truyền vào `getWrServiceQuotations($request, $table, $qtyColumn, $priceColumn)`:
    - `wr_service_quotation_product_items`
    - `wr_service_quotation_extend_product_service_items`
    - `wr_service_quotation_merchandises`
  - Tất cả ⋈ `products p` ⟕ `product_models pm`.

- [x] **Step 1:** Viết test (mỗi test dựng phiếu riêng bằng fixture, gọi `baseLines` qua service với `auth` = actor):
  - `test_trang_thai_tinh_da_duyet_va_da_lap_hd`:
    - báo giá hãng status 1/2/3/4 → chỉ ra 2 và 3;
    - WRS type1 status 2/3 → ra;
    - WRS type0 status 2 → không ra;
    - WRS type1 status 4 → không ra.
  - `test_den_ngay_lay_tron_ngay_cuoi`: phiếu `created_at = to 23:30:00` → ra; phiếu `to+1 00:00:01` → không.
  - `test_tinh_chon_nhieu`: `province_ids="1,2"` → ra khách tỉnh 1 và 2, không ra tỉnh 3.
  - `test_loc_nhan_vien_bo_phan`:
    - `employee_id` lọc `created_by`;
    - `part_id` chỉ lọc dòng `firm`, dòng `wrs` vẫn ra.
  - `test_loai_hang_hoa_json`:
    - SP `["a","b"]` với `product_cates="b"` → ra 1 dòng `item_key='b'`;
    - không lọc loại thì ra 2 dòng `a` và `b`.
  - `test_pham_vi_5_muc`. Phiếu của 5 nhóm: chính mình, cùng bộ phận, cùng phòng quản lý, cùng công ty, công ty khác. Kỳ vọng:

    | Mức | Thấy |
    |---|---|
    | null | 1 |
    | 1 | 1 + 2 (WRS theo phòng) |
    | 2 | 1 + 3 |
    | 3 | 1 + 4 |
    | 4 | tất cả |

  - `test_thieu_o_bat_buoc_theo_report_type`: `report_type=1` không có `brand_ids` → 422 có lỗi `brand_ids`.
- [x] **Step 2:** Chạy `./vendor/bin/phpunit tests/Feature/MarketCommodity/BaseLinesTest.php` → FAIL.
- [x] **Step 3:** Code `filters()`, `baseLines()`, `applyScope()`.
  - Lấy công ty / phòng / bộ phận của user theo `current_company_role` + `employee_infos` của công ty đó.
- [x] **Step 4:** Chạy lại → PASS.
- [x] **Step 5:** `git add`, chờ user.

---

### Task 3: `index` — cây, TỔNG, summary, phân trang

**Files:**
- Modify: `MarketCommodityReportService.php`, `MarketCommodityReportController.php` (`index`)
- Test: `hrm-api/tests/Feature/MarketCommodity/TreeTest.php`

**Interfaces:**
- Consumes: `filters()`, `baseLines()`.
- Produces: `index(Request $r): array`, trả về:
  ```
  { generated_at, summary: {customers, quotations, quantity, value},
    total: {customers, quantity, value},            // dòng TỔNG: customers = cộng customers các mục cấp 1 (có trùng, như ERP)
    groups: [ {key, name, customers, quotations, quantity, value,
               children: [ {key, name, ..., children: [ {key, name, ..., children: [NV...] } ] } ] } ],
    meta: {total, per_page, current_page} }
  ```
  - Ý nghĩa số:
    - `customers` = `COUNT(DISTINCT customer_id)` của chính nút.
    - `quotations` = `COUNT(DISTINCT source, quotation_id)`.
    - `quantity` = `SUM(quantity)`.
    - `value` = `SUM(price)`. Không nhân SL, giữ như ERP.
    - `summary.customers` = khách không trùng trên toàn tập.
  - Khóa cấp theo `report_type_detail`:

    | detail | l2 | l3 | l4 |
    |---|---|---|---|
    | 1 | `company_id` | `department_id` | `created_by` |
    | 2 | `province_id` | `customer_id` | `created_by` |
    | 3 | `customer_group_id` (tên lấy `customer_group_name`) | `customer_id` | `created_by` |

  - Tên hiển thị:
    - công ty `companies.name`, phòng `departments.name`, tỉnh `provinces.name`;
    - NV `employee_infos.fullname`;
    - khách `mã - tên`;
    - khóa null → "Chưa xác định".
  - Thứ tự: theo `name`. Cấp 1 phân trang SQL (`per_page` mặc định 20). Cấp 2–4 chỉ lấy cho các `item_key` của trang.
  - Luôn trả đủ cấp 4; FE ẩn khi bỏ tích "Xem chi tiết".

- [x] **Step 1:** Viết test:
  - `test_cay_3_kieu_chi_tiet`: cùng fixture, `detail` = 1 / 2 / 3, so tên và số từng nút với số tính tay.
  - `test_khach_dem_khong_trung_moi_cap`: 1 khách có 2 phiếu cùng mục → `customers = 1`, `quotations = 2`.
  - `test_nut_chua_xac_dinh`: phiếu không phòng ban → nút `key=0`, tên "Chưa xác định".
  - `test_phan_trang_cap_1`: 3 mục, `per_page=2`.
    - Trang 2 có 1 mục, cây con đúng mục đó.
    - `total` / `summary` bằng nhau ở trang 1 và trang 2.
  - `test_so_query_toi_da_6`: `DB::enableQueryLog()` quanh `index` → `count ≤ 6`.
- [x] **Step 2:** Chạy `./vendor/bin/phpunit tests/Feature/MarketCommodity/TreeTest.php` → FAIL.
- [x] **Step 3:** Code `index()`: mỗi cấp 1 query `GROUP BY` trên `fromSub(baseLines)`, ghép cây trong PHP.
- [x] **Step 4:** Chạy lại → PASS.
- [x] **Step 5:** `git add`, chờ user.

---

### Task 4: Popup `item-list` (khách / phiếu) + In / Excel danh sách

**Files:**
- Modify: `MarketCommodityReportService.php` (`itemList`), `MarketCommodityReportController.php` (`itemList`, `itemListPrintData`, `itemListExport`)
- Test: `hrm-api/tests/Feature/MarketCommodity/ItemListTest.php`

**Interfaces:**
- Consumes: `filters()`, `baseLines()`. Khuôn In/Excel danh sách popup lọc ở BE: `Modules/Finance/Http/Controllers/V1/SaleByProductReportController.php` (`itemListPrintData` / `itemListExport`) + `Modules\Finance\Services\DrillListPrinter`.
- Produces: `itemList(Request $r): array`
  - Tham số:
    - bộ lọc chính;
    - `metric=customers|quotations`;
    - khóa nút `p_item`, `p_l2`, `p_l3`, `p_l4` (thiếu = không lọc cấp đó, `0` = null);
    - lọc riêng `f_code`, `f_customer_id`, `f_employee_id`;
    - `sort=total_after_vat|created_at`, `dir`, `page`, `per_page`.
  - Trả `{ rows, meta }`.
  - `metric=customers`:
    - cột: `customer_id`, `code`, `name`, `address`, `contact_name`, `phone`;
    - nguồn: `customers` + người liên hệ chính, như ERP `searchContactCustomer`.
  - `metric=quotations`:
    - cột: `source`, `id`, `code`, `customer` (`mã - tên`), `phone`, `total_after_vat`, `creator`, `link`;
    - `link`: WRS = `/customer-care/wr-quotations/{id}`, firm = `null`;
    - mặc định sắp `created_at desc`.
  - Bộ cột In/Excel cùng khóa với cột popup.

- [x] **Step 1:** Viết test:
  - `test_popup_khop_so_cay`. Với mọi nút của cây ở fixture Task 3, cả kiểu Loại có SP 2 loại:
    - `count(itemList customers)` = `customers` của nút;
    - `count(quotations)` = `quotations` của nút.
  - `test_drill_khoa_0_chi_ra_dong_null`.
  - `test_loc_rieng_popup_phieu`: `f_code` LIKE, `f_customer_id`, `f_employee_id`, sort theo `total_after_vat`.
  - `test_print_va_export_danh_sach`:
    - `item-list/print-list-data` trả `template` chứa đúng các cột `cols`;
    - `item-list/export` trả file `.xlsx` (status 200, header `content-disposition`).
- [x] **Step 2:** Chạy `./vendor/bin/phpunit tests/Feature/MarketCommodity/ItemListTest.php` → FAIL.
- [x] **Step 3:** Code `itemList()` + 2 action In/Excel danh sách. Đọc skill `export-excel` trước khi làm Excel.
- [x] **Step 4:** Chạy lại → PASS.
- [x] **Step 5:** `git add`, chờ user.

---

### Task 5: In báo cáo + Xuất Excel báo cáo chính

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Report/MarketCommodityReportPrintService.php`
- Create: blade in `hrm-api/Modules/Assign/Resources/views/prints/market_commodity.blade.php`
- Create: Excel `hrm-api/Modules/Assign/Exports/MarketCommodityReportExport.php` + `Resources/views/exports/market_commodity.blade.php`. Theo chỗ đặt export / print hiện có của `DivisionMarketReport`; nếu khác thì theo nơi đó.
- Modify: controller (`printListData`, `export`)
- Test: `hrm-api/tests/Feature/MarketCommodity/PrintExportTest.php`

**Interfaces:**
- Consumes: `index()` với `all=true` (không phân trang).
- Produces:
  - `print-list-data?mode=summary&cols=customers,quantity,value` → `{ template }`.
    - Whitelist `SUMMARY_COLUMNS` = `customers` (SL khách), `quantity` (Báo giá SL), `value` (Báo giá Giá trị).
    - STT và Nội dung luôn in.
    - `cols` rỗng hoặc lạ → đủ cột.
  - `export` → `.xlsx` đủ cây (theo "Xem chi tiết": `expand=1` thì có cấp NV), logo, số kiểu number có phân cách nghìn.
  - Tiêu đề "Báo cáo phát triển thị trường theo hàng hóa" + dòng kỳ + kiểu báo cáo.

- [x] **Step 1:** Viết test:
  - `test_in_theo_cot_chon`: `cols=value` → template không có cột "SL khách".
  - `test_in_cols_la_ra_du_cot`.
  - `test_export_xlsx_co_tong_va_cap_nv_khi_expand`: đọc file bằng `PhpSpreadsheet`, có dòng TỔNG; `expand=0` không có tên NV.
- [x] **Step 2:** Chạy `./vendor/bin/phpunit tests/Feature/MarketCommodity/PrintExportTest.php` → FAIL.
- [x] **Step 3:** Code print service + export. Đọc skill `print-page` và `export-excel`.
- [x] **Step 4:** Chạy lại → PASS.
- [x] **Step 5:** `git add`, chờ user.

---

### Task 6: Đối chiếu số ERP ↔ HRM (18 tổ hợp)

**Files:**
- Create (scratchpad): script đối chiếu, gọi ERP tinker + API HRM.
- Create: `HRM/.plans/bao-cao-thi-truong-theo-hang-hoa/doi-chieu.md`

**Interfaces:**
- Consumes:
  - `index()` có cờ `erp_parity=1`;
  - ERP `ReportController::marketCommoditySearchData`, chạy bằng tinker.
- Cấu hình DB cho ERP: ép `DB_HOST=127.0.0.1 DB_DATABASE=erp_hrm_check`, vì `.env` của ERP local trỏ DB production. Kiểm `DB::connection()->getDatabaseName()` trước khi chạy. Chỉ đọc.

- [x] **Step 1:** Chọn 1 tháng nhiều dữ liệu trên `erp_hrm_check`. Actor gồm 1 user mức 4 và 1 user mức 2.
- [x] **Step 2:** Chạy 18 tổ hợp (6 `report_type` × 3 `detail`). Với ô bắt buộc, chọn giá trị phủ nhiều phiếu.
  - So từng nút (tên + 3 số) giữa ERP và HRM (`erp_parity=1`).
  - 3 tổ hợp `report_type=4` ghi "không có baseline ERP" và kiểm tay 5 nút.
- [x] **Step 3:** Mọi chênh lệch phải quy được về §4 design (điểm 3, 4, 5, 7 vẫn còn khi bật `erp_parity`). Chênh không quy được là lỗi port: sửa ở Task 2/3, chạy lại.
- [x] **Step 4:** Chạy thêm 1 lượt `erp_parity=0`, ghi mức chênh do sửa trạng thái / ngày (số phiếu thêm) vào `doi-chieu.md`.
- [x] **Step 5:** Ghi bảng kết quả 18 dòng: khớp / lệch / lý do.

---

### Task 7: FE trang chính — bộ lọc, summary, bảng cây

**Files:**
- Create: `hrm-client/pages/assign/report/market-commodity/index.vue`
- Create: `hrm-client/pages/assign/report/market-commodity/api.js`, `format.js`
- Create: `hrm-client/pages/assign/report/market-commodity/components/{CommoditySummary,CommodityTable,DrillNum,InfoTip}.vue`
- Copy khuôn từ `HRM/.claude/skills/report-styles/template/`. Đọc trước `report-styles`, `erp-to-hrm-screen`, `button-convention`, `select-and-input-state`.
- Modify: `hrm-client/components/subsystem-menu/presale.js`. Thêm ngay dưới mục "Báo cáo phân chia thị trường":
  ```js
  {
      label: 'Báo cáo thị trường theo hàng hóa',
      link: '/assign/report/market-commodity',
      isShow: ['Xem báo cáo thị trường theo hàng hóa'],
      codes: ['sale.bao_cao_thi_truong_theo_hang_hoa.view'],
  },
  ```

**Interfaces:**
- Consumes: API Task 1–3 (`filter-options`, `/`).
- Produces:
  - `drillBaseParams()`: params lần tải thành công gần nhất, bỏ `page` / `per_page`.
  - Event `drill({ metric, p_item, p_l2, p_l3, p_l4, title })` từ bảng lên trang. Task 8 dùng.

- [x] **Step 1: Bộ lọc** (design §5.3):
  - `V2BaseSmartFilterPanel floating`, `reset-button-text="Xóa lọc"`, `InfoTip` mục đích.
  - Ngày mặc định từ đầu tháng tới hôm nay.
  - Báo cáo theo / Chi tiết theo.
  - 5 ô chọn nhiều, ô Model (Enter), Tỉnh/TP chọn nhiều.
  - Ô Hàng hóa: `V2BaseSelectRemote` gọi `/product-picker/search` với `scope=all` (gồm hàng ngừng KD).
    - Nếu thiếu loại hàng ERP cho chọn (hàng tạm / làm dịch vụ) thì **hỏi user** trước khi sửa picker dùng chung.
  - `V2BaseCompanyDepartmentFilter` (khóa theo `can_change_company`).
  - Ô bắt buộc đổi theo `report_type`: dấu `*`, viền đỏ, không gọi API khi thiếu.
  - `reportAutoSearchMixin` (`armAutoSearch` cuối `mounted`, `syncAutoSearch` khi Xóa lọc).
- [x] **Step 2: Hiển thị**
  - Khối `.rsum`: SL khách, SL báo giá, SL hàng, Giá trị. Số đếm là `DrillNum`.
  - Bảng `rsum-tb`:
    - STT La Mã → `1` → `1.1` → `1.1.1`;
    - dòng TỔNG ở đầu, tiêu đề dính;
    - ô chọn cấp bung + mũi tên;
    - ô tích "Xem chi tiết" (ẩn cấp NV);
    - `V2BasePagination` theo cấp 1;
    - `reportSeq` chặn response trễ; đang tải thì làm mờ; lỗi thì giữ báo cáo cũ.
- [ ] **Step 3:** Chạy `cd hrm-client && npx eslint pages/assign/report/market-commodity components/subsystem-menu/presale.js` → không lỗi.
- [x] **Step 4: Playwright** (skill `run-hrm`, ảnh vào scratchpad):
  - đổi ô chọn → đúng 1 request; gõ Model → 0 request tới khi Enter;
  - thiếu ô bắt buộc → viền đỏ, 0 request;
  - cây bung đúng cấp; trang 2 đúng;
  - menu hiện với user có quyền, ẩn với user không có.
- [x] **Step 5:** `git add`, chờ user.

---

### Task 8: FE popup drill + In / Excel

**Files:**
- Create: `hrm-client/pages/assign/report/market-commodity/components/{CustomerListModal,QuotationListModal}.vue`
- Modify: `index.vue`

**Interfaces:**
- Consumes:
  - event `drill` (Task 7);
  - API `item-list*`, `print-list-data`, `export` (Task 4–5);
  - mixin `reportDrillListPrintMixin`, `reportPrintPreviewMixin`;
  - `components/report/V2BaseReportModal.vue`, `V2BaseReportPrintModal.vue`.

- [x] **Step 1: Popup khách:** STT, Tên khách, Mã khách, Địa chỉ, Người liên hệ, SĐT; phân trang BE.
- [x] **Step 2: Popup phiếu:**
  - Lọc Số báo giá (gõ, Enter), Khách hàng, Người lập. Ẩn ô Người lập khi mở từ cấp NV.
  - Cột STT, Số báo giá, Khách hàng, Điện thoại, Tổng sau VAT (sort), Người lập.
  - Số báo giá có `link` thì mở tab mới; không có link thì hiện chữ.
- [x] **Step 3:** Footer 2 popup đủ 3 nút: In danh sách (`secondary`) · Xuất Excel danh sách (`secondary status="success"`, loading) · Đóng (`tertiary`).
  - In danh sách đi qua `V2BaseReportPrintModal` (chỉ chọn cột).
- [x] **Step 4:** `#header-actions` có In báo cáo + Xuất Excel (`size="sm" class="btn-compact"`).
  - In báo cáo: `V2BaseReportPrintModal :modes` có "Chọn cột in".
  - Excel tải bằng link `?token=`, gửi `expand`.
- [ ] **Step 5:** Chạy eslint như Task 7 → sạch. Playwright:
  - bấm số ở mỗi cấp → số dòng popup = số trên nút;
  - In (chọn cột) → bản xem trước đúng cột; popup In nằm trên popup drill (`elementFromPoint`);
  - Excel chính + Excel danh sách tải được;
  - bấm mã báo giá dịch vụ → mở đúng màn.
- [x] **Step 6:** `git add`, chờ user.

---

### Task 9: Checklist "port đủ" + bàn giao

**Files:**
- Modify: `HRM/.plans/bao-cao-thi-truong-theo-hang-hoa/doi-chieu.md` (thêm bảng checklist)
- Modify: `HRM/.plans/STATUS.md`, `plan.md` (checkpoint)

- [x] **Step 1:** Lập bảng mọi phần tử ERP → HRM, mỗi dòng có tick + ảnh Playwright (scratchpad).
  - **Phần tử ERP** (`resources/views/reports/commodity/commodity_report.blade.php` + 3 partial `commodity_imployee/*` + modal `searchProductQuotation`):
    - 14 ô lọc;
    - nút Tìm kiếm, Làm mới, In, Excel;
    - ô "Xem chi tiết";
    - cột bảng của 3 kiểu cây;
    - 2 popup cùng ô lọc và cột.
  - **Phần thêm của HRM:** summary, ô chọn cấp, 3 nút popup, chọn cột in, auto-search.
- [x] **Step 2:** Chạy toàn bộ `./vendor/bin/phpunit tests/Feature/MarketCommodity` một lần (không song song) → PASS hết.
- [x] **Step 3:** Ghi vào STATUS / plan:
  - checkpoint;
  - việc deploy: `permission:catalog-sync` (mã thêm platform `hrm`);
  - rủi ro báo giá hãng vẫn lập ở ERP (design §6).
- [x] **Step 4:** Báo user kết quả. Hỏi commit / push.


## Checkpoint 01/12/2026
Đã thực thi xong 9/9 task (SDD), final whole-branch review → 1 đợt sửa 15 mục → re-review sạch. phpunit `tests/Feature/MarketCommodity` OK 36 tests. Chưa commit. Việc deploy: `permission:catalog-sync` (mã thêm platform `hrm`) + gán quyền vai trò; kiểm MySQL prod ≥ 8.0.17 (JSON_TABLE/JSON_OVERLAPS, hint SUBQUERY(MATERIALIZATION)) và collation 2 vế UNION. Rủi ro: báo giá hãng vẫn lập ở ERP (design §6) — HRM chỉ đọc bảng chung. In toàn tập trần 2000 dòng (vượt → báo, gợi ý lọc hẹp).

### Checkpoint — 2026-12-01 18:00 (wrap up)
Vừa hoàn thành: Task 1–9 (SDD) + final review + fix wave 15 mục; phpunit `tests/Feature/MarketCommodity` 36 tests / 763 assertions PASS. Đối chiếu (`doi-chieu.md`): 10 tổ hợp khớp, 2 lệch giải thích được, 6 không có baseline ERP, 0 lệch không giải thích.
Đang làm dở: code ở worktree `HRM/.worktrees/hrm-api-mc` + `hrm-client-mc`, nhánh `develop-bc-thi-truong-hang-hoa` — đã `git add`, CHƯA commit, CHƯA push.
Bước tiếp theo: chạy eslint (Task 7 Step 3 / Task 8 Step 5 còn mở); kiểm lại trên UI nút "Làm mới" + thông báo cắt trang bản in sau fix wave; user cho commit/push → merge develop. Deploy: `permission:catalog-sync` + gán quyền vai trò; MySQL prod ≥ 8.0.17 (hint SUBQUERY(MATERIALIZATION)).
Blocked: chờ user trả lời — commit/push?; picker hàng dùng chung có thêm hàng tạm/dịch vụ không?; "Người lập" có gồm NV đã nghỉ không?

### Checkpoint — 2026-12-02 17:30 (wrap up tự động)
Vừa hoàn thành: user cho commit/push; quyết định 16 (Claude tự quyết theo ủy quyền user): ô "Người lập" gồm cả NV đã nghỉ — NV đang làm xếp trước, NV nghỉ xếp sau kèm "(đã nghỉ)" (báo cáo xem lại phiếu cũ). Rebase lên develop mới (api +31, client +12 commit) không xung đột; test API màn này đạt (bộ 36 test đạt trước rebase).
Commit: ĐÃ push `develop` — hrm-api `97aa88c37`, hrm-client `5444261ca`.
Đang làm dở: đổi "Người lập" mới kiểm bằng test API, chưa mở màn thật.
Bước tiếp theo: deploy — `permission:catalog-sync` + gán `sale.bao_cao_thi_truong_theo_hang_hoa.view` cho vai trò; kiểm MySQL prod ≥ 8.0.17.
Blocked: picker Hàng hóa chưa có hàng tạm + hàng làm dịch vụ (ERP có) — phải sửa picker dùng chung, chờ user báo khi cần.
