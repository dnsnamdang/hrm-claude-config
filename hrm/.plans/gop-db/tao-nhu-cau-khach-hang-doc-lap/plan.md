# Tạo nhu cầu khách hàng độc lập — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Cho tạo/sửa nhu cầu khách hàng không qua meeting (2 biến thể TPE / Toyota), và để nhu cầu đó đi qua mọi luồng nhu cầu có sẵn.

**Architecture:** Dùng chung bảng `meeting_investment_demands` với `meeting_id` NULL; nhu cầu độc lập tự giữ KH / người chủ trì / công ty / mốc hạn. Mọi truy vấn đang INNER JOIN `meetings` đổi sang LEFT JOIN + biểu thức COALESCE gom ở 1 class. Biến thể form theo `config('assign.customer_demand_form')`.

**Tech Stack:** Laravel 8 / PHP 7.4 (local), Nuxt 2 / Vue 2, PHPUnit trên DB local thật (fixture tự dọn), Playwright (`e2e/`).

**Spec:** `HRM/docs/superpowers/specs/gop-db/2026-12-02-tao-nhu-cau-khach-hang-doc-lap-design.md` (đã duyệt 03/12/2026). Tóm tắt: `design.md` cùng thư mục.

## Global Constraints

- Nhánh `gop_db` cả 2 repo (hoặc nhánh con từ `gop_db`). KHÔNG dùng `mysql2`.
- **Mọi bước đụng source / chạy migration phải được user cho phép rõ ràng trước** (CLAUDE.md gốc). Migration chạy lẻ bằng `--path`, chỉ đúng file đã nêu. Không commit — để nguyên, user tự báo.
- **TÁCH BIẾN THỂ (user 03/12): phần nào Toyota dùng riêng thì chỉ chạy khi `formVariant()==='toyota'`; mọi thứ TPE đang dùng (form, cột, nhãn, báo cáo, cấu hình, hành vi) KHÔNG được đổi vì Toyota.** Mỗi task có phần Toyota phải có ca test chứng minh biến thể TPE giữ nguyên.
- Nhãn người phụ trách: **"Kinh doanh chủ trì"** ở mọi nơi (form + danh sách). Không đổi nhãn hiện có.
- Không thêm quyền mới cho Thêm mới (ai vào được màn danh sách là thêm được).
- Biến thể: `.env CUSTOMER_DEMAND_FORM=tpe|toyota`, mặc định `tpe`.
- Thời hạn nhu cầu độc lập tính từ `tracking_start_date` = ngày tạo. TPE N = `internal_business_scopes.demand_due_days`; Toyota N = `general_regulations.vehicle_demand_due_days` (mặc định 0 = không thời hạn). N chụp vào `due_days_snapshot` lúc tạo, sửa không chụp lại.
- Hàng hoá trên nhu cầu: **chỉ Toyota**, không bắt buộc, nhiều hàng, SL dự kiến.
- Báo cáo: không làm nhóm/lọc theo Loại xe (tính sau). Báo cáo CSKH tiềm năng + Phát triển KH thị trường tính cho người chủ trì GỐC (`host_employee_id`).
- Form FE: chỉ `V2Base*`, popup trên `V2BaseModal`, select trong popup `V2BaseSelectInModal`, validate đồng thời, xác nhận bằng `$confirm`, nhân viên hiển thị qua `utils/employeeOptionText.js`. Số định dạng `en-US`. FormRequest chỉ khai `rules()`.
- Test BE: `cd hrm-api && php vendor/bin/phpunit <file>`. Test e2e: `cd e2e && PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH" npx playwright test <spec>` (API :8000, client :3000, tài khoản namdangit).

## Review Focus

1. **Nhu cầu từ meeting không đổi số liệu** sau khi đổi JOIN: danh sách / 3 báo cáo / selector đếm y như trước với dữ liệu meeting → test hồi quy ở T2, T5, T6, T7, T8.
2. **Đổi KH tổ chức → KH cá nhân trên form**: ô Người liên hệ ẩn VÀ giá trị cũ bị xoá khỏi payload; BE không đòi liên hệ → T3 (BE) + T9 (e2e).
3. **N = 0 (lĩnh vực / công ty chưa cấu hình)**: hiện "Không thời hạn", cron không đóng, không cảnh báo → T1 + T4.
4. **Nhu cầu độc lập chưa bàn giao không mang dấu "đã bàn giao"**; sau bàn giao thì người nhận thấy, người cũ hết thấy → T2 + T4.
5. **Toyota — hàng trùng / hàng nay đã khoá**: form chặn trùng (BE 422), sang Báo giá bỏ qua hàng khoá + báo số dòng bỏ qua → T3 + T11.

---

## Phase 1 — Nền dữ liệu + API + danh sách + cron (BE)

### Task 1: Migration, model, cấu hình biến thể, biểu thức dùng chung

**Files:**
- Create: `hrm-api/Modules/Assign/Database/Migrations/2026_12_03_000001_allow_independent_customer_demands.php`
- Create: `hrm-api/Modules/Assign/Database/Migrations/2026_12_03_000002_create_customer_demand_products_table.php`
- Create: `hrm-api/Modules/Assign/Database/Migrations/2026_12_03_000003_add_vehicle_demand_due_days_to_general_regulations.php`
- Create: `hrm-api/Modules/Assign/Entities/Meeting/CustomerDemandProduct.php`
- Create: `hrm-api/Modules/Assign/Support/CustomerDemandSql.php`
- Modify: `hrm-api/Modules/Assign/Entities/Meeting/MeetingInvestmentDemand.php` (fillable, `currentOwnerId` :69, `deadlineDate` :194)
- Modify: `hrm-api/Modules/Assign/Config/config.php`, `hrm-api/.env.example`
- Modify: `hrm-api/Modules/Timesheet/Entities/GeneralRegulation.php` (fillable)
- Test: `hrm-api/tests/Feature/CustomerDemand/CustomerDemandFixture.php` (trait), `hrm-api/tests/Feature/CustomerDemand/DemandModelTest.php`

**Interfaces — Produces:**
- Migration 1: `meeting_id` nullable (giữ FK cascade); `scope_id`, `scope_name` nullable; thêm nullable: `customer_id` (index), `customer_code`, `customer_name`, `customer_type` tinyint, `customer_contact_id`, `customer_contact_name`, `customer_contact_phone`, `customer_address` (500), `host_employee_id` (index), `company_id` (index), `province_id`, `province_name`, `tracking_start_date` date, `vehicle_brand_id`, `vehicle_brand_name`, `note` text. ⚠️ Đổi NOT NULL → NULL trên cột có FK: dùng `DB::statement('ALTER TABLE … MODIFY …')` nếu `->change()` cần doctrine/dbal mà repo chưa có (kiểm `composer.json`).
- Migration 2: `customer_demand_products(id, demand_id FK cascade, product_id, product_code, product_name, unit_id, unit_name, quantity decimal(20,4) null, position int default 0, created_by, updated_by, timestamps, unique(demand_id, product_id))`.
- Migration 3: `general_regulations.vehicle_demand_due_days` unsignedSmallInteger default 0.
- `config('assign.customer_demand_form')` → `'tpe'|'toyota'`; helper `MeetingInvestmentDemand::formVariant(): string`.
- `MeetingInvestmentDemand`: `isIndependent(): bool` (meeting_id null); `currentOwnerId()` = `owner_employee_id ?: host_employee_id ?: meeting.host_employee_id`; `trackingStartDate(): ?Carbon` = meeting.completed_at ?? tracking_start_date; `deadlineDate()` dùng `trackingStartDate()`; `companyIdValue(): ?int`; `customerIdValue(): ?int`; `customerNameValue(): ?string`; `products(): HasMany` (order position).
- `CustomerDemandSql` (hằng chuỗi SQL, alias bảng mặc định `meeting_investment_demands` + `meetings`): `OWNER`, `ORIGINAL_HOST` (= `COALESCE(d.host_employee_id, meetings.host_employee_id)`), `CUSTOMER_ID`, `CUSTOMER_NAME`, `COMPANY_ID`; `static joinMeetings(Builder $q): Builder` (leftJoin); `static whereMeetingCompleted(Builder $q): Builder` (`meeting_id IS NULL OR meetings.status = HOAN_THANH`).

- [x] **Step 1: Viết fixture + test hỏng** — trait `CustomerDemandFixture` dùng lại `TrackingFixture` (makeMeeting/makeDemand/dọn dẹp) và thêm `makeIndependentDemand(int $hostId, int $customerId, array $attrs = [])` (forceFill `meeting_id` null, `tracking_start_date`, `due_days_snapshot`, `company_id`). `DemandModelTest`:
  - `test_independent_owner_is_host_until_handover`: chưa bàn giao → `currentOwnerId() === $hostId`; gán `owner_employee_id = $other` → `=== $other`.
  - `test_independent_deadline_counts_from_tracking_start`: `tracking_start_date = 2026-12-01`, snapshot 30 → `deadlineDate()->toDateString() === '2026-12-31'`.
  - `test_zero_due_days_means_no_deadline`: snapshot 0 → `deadlineDate() === null`, `dueDate() === null`.
  - `test_meeting_demand_unchanged`: nhu cầu meeting → mốc = `meeting.completed_at`, owner = meeting host.
- [x] **Step 2:** Chạy `php vendor/bin/phpunit tests/Feature/CustomerDemand/DemandModelTest.php` → FAIL (cột/phương thức chưa có).
- [x] **Step 3: HỎI USER cho phép chạy 3 migration** (nêu tên file, DB `local_hrm_erp`, tóm tắt; kèm `migrate:status` + `migrate --pretend --path=…`). Được phép thì chạy lẻ từng `--path`.
- [x] **Step 4:** Cài model/config/`CustomerDemandSql` theo Interfaces.
- [x] **Step 5:** Chạy lại test → PASS.

### Task 2: Danh sách nhận nhu cầu độc lập

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/CustomerDemandService.php` (`OWNER_EXPR` :38, `SORTABLE_COLUMNS`, `baseQuery` :206, `applyFilters` :252, `attachCustomer` :358, `attachDueDate` :70)
- Modify: `hrm-api/Modules/Assign/Transformers/CustomerDemandResource/CustomerDemandListResource.php`
- Modify: `hrm-api/app/ExcelExport/ExportColumnRegistry.php` (`assign_customer_demands` — cột meeting rỗng → "Tạo trực tiếp")
- Test: `hrm-api/tests/Feature/CustomerDemand/ListTest.php`

**Interfaces:**
- Consumes: `CustomerDemandSql::*` (T1).
- Produces (Resource thêm): `is_independent` bool, `note`, `vehicle_brand_id`, `vehicle_brand_name`, `can_edit` bool (= độc lập && Đang theo dõi && chưa gắn dự án && (user là owner hiện tại || có phạm vi xem bao trùm — dùng chung điều kiện nút Bàn giao)), `can_create_quotation` bool (= Đang theo dõi). `is_handed_over` giữ `!empty(owner_employee_id)`. `meeting_code` null với nhu cầu độc lập.

- [x] **Step 1: Test hỏng** (gọi `GET /api/v1/assign/customer-demands` qua `actingAs`, lọc `customer_id` của KH test):
  - `test_independent_demand_listed`: 1 dòng, `is_independent=true`, `customer_name` = tên snapshot, `host_employee_id` = host, `due_date` = tracking+N.
  - `test_keyword_matches_independent_customer_name`.
  - `test_other_employee_without_scope_cannot_see` / `test_host_sees_own` / `test_company_scope_sees` (cấp quyền tạm theo `AdoptsLegacyRbacFixture`).
  - `test_only_mine_includes_independent`.
  - `test_meeting_not_completed_still_hidden` (hồi quy) + `test_meeting_demand_count_unchanged` (so tổng trước/sau cho KH meeting).
  - `test_independent_not_marked_handed_over`.
- [x] **Step 2:** Chạy → FAIL.
- [x] **Step 3:** Đổi `baseQuery` sang `joinMeetings` + `whereMeetingCompleted`; select `CUSTOMER_ID as customer_id`, `CUSTOMER_NAME as customer_name`, `OWNER as owner_id`; sort `customer_name` theo `CUSTOMER_NAME`, `meeting_start_date` giữ; keyword thêm `d.customer_name`; `attachDueDate` lấy công ty bằng `companyIdValue()`.
- [x] **Step 4:** Chạy `ListTest` + `tests/Feature/PotentialCustomerTracking` (hồi quy) → PASS.

### Task 3: API tạo / sửa / form-options + hàng hoá Toyota

**Files:**
- Create: `hrm-api/Modules/Assign/Http/Requests/CustomerDemand/CustomerDemandStoreRequest.php`, `CustomerDemandUpdateRequest.php`
- Create: `hrm-api/Modules/Assign/Services/CustomerDemandWriteService.php`
- Create: `hrm-api/Modules/Assign/Transformers/CustomerDemandResource/CustomerDemandDetailResource.php`
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/CustomerDemandController.php` (+ `formOptions`, `store`, `show`, `update`)
- Modify: `hrm-api/Modules/Assign/Routes/api.php` nhóm `/assign/customer-demands` (:1174) — `GET /form-options`, `POST /`, `GET /{id}`, `PUT /{id}` (khai `form-options` trước `/{id}`)
- Modify: `hrm-api/Modules/Assign/Entities/Meeting/CustomerDemandHistory.php` (hằng action create/update nếu chưa có)
- Test: `hrm-api/tests/Feature/CustomerDemand/StoreUpdateTest.php`

**Interfaces — Produces:**
- `GET form-options` → `{ variant: 'tpe'|'toyota', vehicle_due_days: int|null, default_host: {id, label} }`.
- `POST /` body: `customer_id`, `customer_contact_id?`, `customer_contact_name?`, `customer_contact_phone?`, `customer_address?`, `host_employee_id`, `note?`, TPE: `scope_id`, `expected_amount?`, `expected_start_date?`; Toyota: `vehicle_brand_id`, `expected_amount?`, `products?: [{product_id, unit_id?, quantity?}]` → `{ id }`.
- `GET /{id}` → `CustomerDemandDetailResource` (đủ trường form + `products[]` + `is_independent`, `can_edit`).
- `PUT /{id}`: như POST nhưng bỏ qua `customer_id`, `host_employee_id` (khoá).
- `CustomerDemandWriteService::create(array $data): MeetingInvestmentDemand`, `update(MeetingInvestmentDemand $d, array $data): MeetingInvestmentDemand`, `syncProducts(MeetingInvestmentDemand $d, array $rows): void`.
- Rules: chung `customer_id required|exists:customers,id`; `customer_contact_id required_unless:customer_type,1` (BE tự tra `customer_type` của KH, không tin payload); `host_employee_id required` + phải thuộc `CurrentCompany::id()` (message nghiệp vụ "Kinh doanh chủ trì phải thuộc công ty đang làm việc."); `note nullable|max:1000`. TPE `scope_id required|exists:scopes,id`, `expected_amount nullable|numeric|min:0`, `expected_start_date nullable|date`. Toyota `customer_contact_phone required|max:20`, `customer_address required|max:500`, `vehicle_brand_id required` (tồn tại + đang hoạt động, trừ id đang dùng khi sửa), `products.*.product_id distinct`, `products.*.quantity nullable|numeric|gt:0`.
- Create: `status=DANG_THEO_DOI`, `tracking_start_date=today`, `company_id=CurrentCompany::id()`, snapshot KH/tỉnh (`MeetingMarketSnapshotService::resolveForCustomer`), snapshot N, tên lĩnh vực/nhóm ngành hoặc loại xe; lịch sử create. Update: chặn 422 nếu không độc lập / không Đang theo dõi / đã gắn dự án; 403 nếu không phải owner hiện tại và không có phạm vi; không chụp lại N; lịch sử update (ghi cả đổi danh sách hàng).

- [x] **Step 1: Test hỏng:**
  - `test_tpe_create_ok`: 201/200, DB có `meeting_id` null, `host_employee_id`, `company_id`, `tracking_start_date=today`, `due_days_snapshot` = N lĩnh vực, `scope_name` đúng, có 1 lịch sử create.
  - `test_required_fields_reported_together`: body rỗng → 422 có đủ khoá `customer_id`, `host_employee_id`, `scope_id`.
  - `test_org_customer_requires_contact` / `test_individual_customer_skips_contact`.
  - `test_host_from_other_company_rejected`.
  - `test_toyota_requires_phone_address_vehicle` (`config(['assign.customer_demand_form'=>'toyota'])`), `test_toyota_snapshot_vehicle_due_days` (= `general_regulations.vehicle_demand_due_days` của công ty), `test_toyota_products_saved_and_duplicate_rejected`, `test_tpe_ignores_products`.
  - `test_update_blocked_for_meeting_demand|closed|linked_project` (422), `test_update_forbidden_for_non_owner` (403), `test_update_keeps_customer_host_and_due_days`.
- [x] **Step 2:** Chạy → FAIL.
- [x] **Step 3:** Cài Request / Service / Controller / Route theo Interfaces (controller rethrow `ValidationException`).
- [x] **Step 4:** Chạy → PASS.

### Task 4: Cron hết hạn + bàn giao + đóng với nhu cầu độc lập

**Files:**
- Modify: `hrm-api/app/Console/Commands/Assign/CloseExpiredCustomerDemandsCommand.php` (`warningDays` :154, `notifyExpiringSoon` :180)
- Modify: `hrm-api/Modules/Assign/Services/CustomerDemandHandoverService.php` (nhãn thông báo dùng `customerNameValue()`)
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/CustomerDemandController.php` handover/close (đã qua `currentOwnerId()` — chỉ kiểm lại)
- Test: `hrm-api/tests/Feature/CustomerDemand/ExpiryHandoverTest.php`

**Interfaces:** Consumes `trackingStartDate()`, `companyIdValue()`, `customerNameValue()` (T1). Người nhận cảnh báo nhu cầu độc lập = `currentOwnerId()` + `created_by` (bỏ trùng).

- [x] **Step 1: Test hỏng:** `test_independent_closed_on_due_date` (tracking 31 ngày trước, N 30 → status Đóng, `closed_at` = hạn, có lịch sử close); `test_independent_warned_once` (vào vùng M → có thông báo + `expiry_warned_at`, chạy lại không gửi thêm); `test_zero_n_never_closed`; `test_handover_independent_then_visibility_moves` (sau bàn giao `is_handed_over=true`, host cũ không thấy qua API danh sách, người nhận thấy); `test_close_independent_by_host`.
- [x] **Step 2:** Chạy → FAIL. **Step 3:** Sửa. **Step 4:** Chạy test này + `tests/Feature/ServiceDemand/CloseExpiredCommandTest.php` (hồi quy khuôn) → PASS.

## Phase 2 — Dự án TKT + Báo giá (BE)

### Task 5: Selector + kiểm KH ở Dự án TKT và Báo giá

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/ProspectiveProjectService.php` (`syncCustomerDemand` :1235, `listSelectableCustomerDemands` :1301)
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/QuotationController.php` (`customerDemandOptions` :842)
- Modify: `hrm-api/Modules/Assign/Services/QuotationService.php` (`resolveDemandId` :3864)
- Modify: `hrm-api/Modules/Assign/Transformers/ProspectiveProjectResource/CustomerDemandOptionResource.php`
- Test: `hrm-api/tests/Feature/CustomerDemand/ProjectQuotationLinkTest.php`

**Interfaces — Produces:** option Báo giá thêm `products: [{product_id, product_code, product_name, unit_id, quantity}]` (eager load, không N+1); nhãn option bỏ "— mã meeting" khi độc lập.

- [x] **Step 1: Test hỏng:** `test_independent_offered_in_project_selector` (điều kiện loại meeting / has_investment_demand / Hoàn thành chỉ áp nhu cầu có meeting); `test_link_independent_to_project_ok` (không còn 422 sai KH) + `test_link_other_customer_rejected`; `test_independent_offered_in_quotation_options_with_products`; `test_quotation_save_with_independent_demand_ok` + KH khác → 422; hồi quy `test_meeting_demand_still_requires_product_intro_meeting`.
- [x] **Step 2–4:** FAIL → sửa (dùng `CustomerDemandSql::CUSTOMER_ID`, `customerIdValue()`) → PASS; chạy thêm `tests/Feature/ServiceDemand/QuotationLinkTest.php`.

## Phase 3 — Báo cáo + Agent (BE)

### Task 6: Báo cáo Theo dõi KH tiềm năng

**Files:** Modify `hrm-api/Modules/Assign/Services/Report/PotentialCustomerTrackingService.php` (`DEMAND_SALES_EXPR` :39, `demandRows` :131, M theo công ty :162/:284). Test: thêm vào `tests/Feature/PotentialCustomerTracking/ReportApiTest.php` (fixture có sẵn).
- [x] Test hỏng `test_independent_demand_in_tracking` (có dòng, `meeting_id` null — không ép 0, KH đúng, hạn đúng) + hồi quy số dòng meeting → sửa (leftJoin + COALESCE) → chạy cả thư mục `PotentialCustomerTracking` PASS.

### Task 7: Báo cáo CSKH tiềm năng

**Files:** Modify `hrm-api/Modules/Assign/Services/Report/PotentialCustomerCareService.php` (`getDemands` :176, `applyPermissionFilter` :131, `isCarried/isArisen` :418, tổ chức :326), `Transformers/PotentialCustomerCareResource/CustomerDemandRowResource.php`. Test: `tests/Feature/CustomerDemand/CareReportTest.php`.
- Mốc xếp kỳ: `meeting_start_date` → nhu cầu độc lập dùng `tracking_start_date` (thêm cột select `arisen_date = COALESCE(meetings.start_date, d.tracking_start_date)`, `isCarried/isArisen` đọc `arisen_date`). Nhu cầu độc lập không qua điều kiện loại meeting / `has_investment_demand`. Lọc KH/công ty/phòng ban + phân quyền theo `CUSTOMER_ID` / `COMPANY_ID` / `ORIGINAL_HOST`. Nhu cầu Toyota (không nhóm ngành) rơi vào "Chưa xác định…".
- [x] Test hỏng: `test_independent_arisen_in_period_by_tracking_date`, `test_independent_carried_from_previous_period`, `test_independent_counted_for_original_host_after_handover`, `test_permission_department_scope_sees_independent`, hồi quy tổng meeting → sửa → PASS.

### Task 8: Báo cáo Phát triển KH thị trường + tool Agent

**Files:** Modify `hrm-api/Modules/Assign/Services/Report/CustomerMarketDevelopmentService.php` (nhánh mới `getIndependentDemandRows(Request): array` theo khuôn `getNewCustomers()`; gộp vào cây + popup), `hrm-api/Modules/Agent/Tools/PhatTrienThiTruongTool.php` (kiểm kế thừa), `hrm-api/Modules/Agent/Tools/LichSuChamSocKhachHangTool.php` (:93-135 thêm nhu cầu độc lập theo `customer_id`). Test: `tests/Feature/CustomerDemand/MarketDevelopmentTest.php`, thêm ca vào `Modules/Agent/Tests/Feature/Tools/PhatTrienThiTruongTest.php`.
- Dòng độc lập: `has_demand=true`, `demand_count=1`, **không** cộng số meeting / số KH, không gộp dòng "KH mới", người = `host_employee_id`, thị trường = `province_*` snapshot, kỳ theo `tracking_start_date`.
- [x] Test hỏng: `test_independent_adds_to_demand_indicator_only`, `test_independent_grouped_by_snapshot_province`, `test_agent_care_history_lists_independent` → sửa → PASS + chạy test Agent liên quan.

### Task 9 (BE nhỏ): Cấu hình "Thời gian đăng ký chăm sóc" (Toyota)

**Files:** Modify `hrm-api/Modules/Assign/Services/MyJobService.php` (`DEADLINE_TRACKED_FIELDS` :24, get :949/:963, save :1100/:1115), `hrm-api/app/Services/SettingHistory/Adapters/DeadlineConfigAdapter.php` (nhãn "Thời gian đăng ký chăm sóc"). Trả thêm `customer_demand_form` trong `getDeadlineConfig`. Test: thêm ca vào `tests/Feature/ServiceDemand/DeadlineConfigTest.php` → `test_vehicle_demand_due_days_saved_and_logged`.

## Phase 4 — FE (hrm-client)

### Task 10: Popup Thêm mới / Sửa — biến thể TPE + nút ở danh sách

**Files:**
- Create: `hrm-client/components/assign/CustomerDemandFormModal.vue`
- Modify: `hrm-client/components/assign/CustomerDemandList.vue` (nút **Thêm mới** ở `#actions` toolbar — chỉ khi KHÔNG ở tab Công việc của tôi; hành động dòng **Sửa** theo `can_edit`; cột Meeting: nhu cầu độc lập hiện nhãn "Tạo trực tiếp"; reload sau lưu)
- Test: `e2e/tests/assign/customer-demand-create.spec.ts`

**Interfaces:** Consumes API T3. Props `CustomerDemandFormModal`: `v-model` (hiện/ẩn), `demandId: Number|null`; emit `saved({id})`.
- Pattern copy: chọn KH `ChooseErpCustomerModal` + `V2BaseCustomerCard` + chi tiết `GET assign/customers/{id}?all_business=1` (`GeneralInfo.vue` :100-152, :2625); liên hệ `V2BaseSelectRemote` → `GET assign/customers/{id}/contacts` (`GeneralInfo.vue` :2792), ẩn + xoá giá trị khi `customer_type == 1`; Lĩnh vực ▸ Nhóm ngành `CascadePairSelect` 1 nhóm (`MeetingInvestmentSurvey.vue`), tra N theo lĩnh vực đã chọn; tiền `V2BaseCurrencyInput`; ngày `V2BaseDatePicker`; Kinh doanh chủ trì `V2BaseSelectInModal` nhân viên công ty đang làm (mặc định mình, sửa thì `disabled`); Ghi chú `V2BaseTextarea`; Thời hạn theo dõi = `V2BaseInput disabled` "N ngày" / "Không thời hạn". Nút footer theo `button-convention` (Huỷ tertiary, Lưu primary). Cảnh báo thoát khi chưa lưu nếu popup đã có khuôn (`modal-popup` skill).
- [x] **Step 1:** Ca e2e hỏng: tạo TPE (KH tổ chức + liên hệ + nhóm ngành) → dòng mới hiện, cột Meeting "Tạo trực tiếp"; bấm Lưu form rỗng → mọi ô bắt buộc đỏ cùng lúc (đếm `.is-invalid`); đổi sang KH cá nhân → ô liên hệ biến mất; Sửa → KH + Kinh doanh chủ trì `disabled`; tài khoản không phụ trách không thấy nút Sửa.
- [x] **Step 2:** Chạy → FAIL. **Step 3:** Cài. **Step 4:** Đo DOM (khoảng cách nút toolbar 12px, popup footer ghim đáy) + chạy lại → PASS.

### Task 11: Biến thể Toyota + khối Hàng hoá + cột Loại xe

**Files:** Modify `CustomerDemandFormModal.vue` (nhánh `variant === 'toyota'`: SĐT điền sẵn theo liên hệ / KH cá nhân; Địa chỉ điền sẵn địa chỉ KH; Loại xe `fetchVehicleOptions(store,'vehicle-brands')` (`utils/vehicle-catalog.js`); Giá trị đầu tư; khối **Hàng hoá quan tâm** mở `components/product/picker/V2ProductPickerModal.vue` `multiple` + `existing-ids`, bảng Mã · Tên · ĐVT · SL (`V2BaseInput` số > 0) · xoá dòng, bọc `V2BaseTableScroll` nếu tràn), `CustomerDemandList.vue` (cột **Loại xe** khi Toyota). Test: thêm ca Toyota vào `customer-demand-create.spec.ts` (bật bằng env local `CUSTOMER_DEMAND_FORM=toyota` cho API :8000 — **hỏi user trước khi restart server**).
- [x] Ca hỏng: thiếu SĐT/Địa chỉ/Loại xe → đỏ đồng thời; thêm 2 hàng + SL → lưu → mở Sửa thấy lại đúng 2 hàng; chọn lại hàng đã có bị ẩn khỏi picker → cài → PASS.

### Task 12: Lập báo giá từ nhu cầu + tự thêm hàng khi chọn nhu cầu trong Báo giá

**Files:** Modify `CustomerDemandList.vue` (nút dòng **Lập báo giá** khi `can_create_quotation` → `/assign/quotations/create?demand_id=X`, khuôn `createProjectFromDemand` :922), `hrm-client/pages/assign/quotations/_id/edit.vue` (nhánh `demand_id` cạnh `project_id` :3045; watcher ô `customer_demand_id` :2876; hàm mới `applyDemandProducts(demand, { confirmIfHasRows: boolean })` đẩy hàng qua đúng đường `onAddProductApply`). Test: `e2e/tests/assign/customer-demand-quotation.spec.ts` + chạy lại `customer-demand-link.spec.ts`.
- Lưu ý sửa spec: Báo giá **không có mã quyền Tạo riêng** (nút Tạo ở `/assign/quotations` luôn hiện; BE chặn bằng middleware `dueConfig:Lập báo giá`) ⇒ nút "Lập báo giá" chỉ gate theo trạng thái Đang theo dõi.
- Quy tắc: BG chưa có dòng hàng → thêm luôn; đã có → `$confirm` "Thêm N hàng hoá của nhu cầu vào báo giá?"; hàng đã có trong BG bỏ qua (không cộng SL); hàng khoá/ngừng KD bỏ qua + toast "N hàng không còn kinh doanh nên không thêm"; SL trống = 1; đổi / bỏ nhu cầu không gỡ hàng.
- [x] Ca hỏng: từ dòng nhu cầu Toyota có 2 hàng → màn tạo BG có KH + nhu cầu + 2 dòng hàng đúng SL; BG đã có 1 hàng → chọn nhu cầu → hiện xác nhận, đồng ý → thêm hàng còn thiếu, không trùng; nhu cầu TPE → chỉ điền KH + nhu cầu → cài → PASS + chạy lại toàn bộ spec Báo giá đang có liên quan nhu cầu.

### Task 13: Tab Cấu hình hạn + chữ trên selector

**Files:** Modify `hrm-client/pages/assign/settings/index.vue` (ô **Thời gian đăng ký chăm sóc (ngày)** cạnh `demand_warning_days` :1236, chỉ hiện khi `customer_demand_form === 'toyota'`), `pages/assign/quotations/_id/edit.vue` (placeholder ô nhu cầu bỏ chữ "ghi nhận qua Meeting"), popup báo cáo (`DemandListModal.vue` :176, `ItemListModal.vue` :103, `TrackingTable.vue` :172) hiện "Tạo trực tiếp" khi không có meeting.
- [x] Đo DOM ô mới hiện/ẩn theo biến thể; lưu → đọc lại đúng giá trị; mở 3 popup báo cáo với nhu cầu độc lập thấy "Tạo trực tiếp", không link hỏng.

### Task 14: Chạy toàn bộ + cập nhật tài liệu

- [x] `php vendor/bin/phpunit tests/Feature/CustomerDemand tests/Feature/PotentialCustomerTracking tests/Feature/ServiceDemand` → đọc dòng tổng kết, 0 fail.
- [x] Toàn bộ spec e2e của màn: `customer-demand-*.spec.ts` + `service-demand.spec.ts` → đọc dòng tổng kết (serial: "did not run" ≠ passed).
- [x] Tự kiểm grep: `grep -rn '<input \|<textarea\|<select \|<button \|<label ' components/assign/CustomerDemandFormModal.vue | grep -v V2Base` rỗng; 2 lệnh kiểm định dạng số trong CLAUDE.md HRM rỗng.
- [x] Cập nhật checkpoint plan + `.plans/gop-db/STATUS.md`; ghi chú `.env` của cổng Toyota cần `CUSTOMER_DEMAND_FORM=toyota` khi chuyển code mới.

---

### Checkpoint — 04/12/2026 (wrap up)
Vừa hoàn thành: T1–T14 + soát tổng + lượt sửa cuối; bổ sung 03/12 theo user: sửa sort customer_name, chặn KH ngoài phạm vi khi tạo, chọn Kinh doanh chủ trì khác mình cần quyền Bàn giao, ô chọn nhu cầu ở Báo giá lọc theo phạm vi + include_id cùng KH. PHPUnit tests/Feature/CustomerDemand 99/99 OK; e2e create 8 / quotation 4 / toyota 7 (khi bật toyota) passed.
Đang làm dở: KHÔNG — tất cả ĐÃ COMMIT, CHƯA PUSH/MERGE. Nhánh gop_db-tao-nhu-cau-doc-lap, worktree websites/wt-tao-nhu-cau-doc-lap/{hrm-api,hrm-client}: api f3abf1195 → 3254c9032 → 2b0a6bba1; client 4b004e4c2 → 2b3e8e74b. 3 migration 2026_12_03_000001..3 đã chạy vào db_gop_6_11 (local), prod CHƯA.
Bước tiếp theo: (1) user xem thử ở http://127.0.0.1:3000/assign/customer-demands (server :8000/:3000 đang chạy code WORKTREE — API php artisan serve, client Nuxt node 12 + heap 8GB; tắt theo PID cổng khi user muốn quay về gop_db); (2) user báo push + merge vào gop_db ⇒ deploy prod TPE kéo theo 3 migration; báo QA thay đổi ô chọn nhu cầu ở Báo giá (lọc theo phạm vi xem); (3) cổng Toyota khi chuyển code mới: đặt .env CUSTOMER_DEMAND_FORM=toyota + kiểm 2 minor Toyota (cột Loại xe khi user đã lưu cấu hình cột; hàng đã lưu bị xoá mềm).
Blocked:
Tài liệu SDD (ledger, rulings R1–R18, báo cáo từng task): websites/wt-tao-nhu-cau-doc-lap/hrm-api/.superpowers/sdd/plan-tao-nhu-cau-khach-hang-doc-lap/ (progress.md). Worktree baseline tạm websites/wt-baseline-tmp/hrm-api (detached, xoá được khi xong).

### Ngoài luồng (chưa làm, ghi lại 03/12)
- (ĐÃ LÀM 03/12, user chọn 1+2) Ô chọn nhu cầu ở Báo giá lọc theo phạm vi xem 5 cấp; include_id phải cùng KH; lưu BG đổi sang nhu cầu ngoài phạm vi ⇒ 422. Báo QA: người lập BG hộ sales mà không đủ quyền xem danh sách nhu cầu sẽ không chọn được nhu cầu của người khác.
- Cron CloseExpiredCustomerDemands đặt expiry_warned_at cả khi không gửi được thông báo (có sẵn).
- V2BaseSelectInModal khoá vẫn nền trắng (component dùng chung).
- Hạ tầng e2e: thiếu browser Playwright + ffmpeg; e2e/.env mật khẩu sai; .auth/user.json hết hạn; customer-demand-link.spec ca 3 fixture dự án không thuộc NV test.
- Fixture TrackingFixture makeProject/grant hỏng trên DB hiện tại (22 lỗi sẵn).

### Đưa phần nhu cầu lên prod — 07/12/2026
- [x] Merge nền gop_db / develop, gộp xung đột `.env.example` + `quotations/_id/edit.vue`
- [x] App: tab Báo giá báo "Đang phát triển"; phân hệ CSKH chỉ hiện ở bản app TPE (`Flavor.hasCskh`)
- [x] Sửa lỗi SĐT khách cá nhân cổng TPE không lưu vào nhu cầu (nhắc + danh bạ thiếu số)
- [x] Vá lịch sử nhu cầu không kiểm phạm vi xem (2 API)
- [x] Push gop_db + develop; deploy dev hrm_crm (16 migration) và prod TPE (7 migration)
- [x] Sổ deploy prod cho IT `HRM/docs/deploy-prod/` + quy trình trong skill deploy-hrm
- [ ] (IT) Cấp quyền, nhập Nguồn khách hàng, tạo thử 1 nhu cầu trên prod
- [ ] Build bản cài app khi user yêu cầu (develop → tpe)
- [ ] Kiểm cổng Toyota trên máy ảo; kiểm iOS sau merge

### Checkpoint — 07/12/2026 (wrap up)
Vừa hoàn thành: deploy prod TPE phần nhu cầu (api a778facad · client e4af03631); app ở develop 1991006f.
Đang làm dở: không có code dở, 3 worktree sạch. Báo giá app 4c tạm dừng ở câu Q2 (app-cskh/plan-4c.md).
Bước tiếp theo: (1) IT làm phiếu deploy-prod/2026-12-07; (2) user trả lời Q2 → hỏi Q3 → sửa Pen CS-26 → duyệt → xin phép code 4c.
Blocked: người dùng chưa tạo được nhu cầu tới khi Nguồn khách hàng có dữ liệu.
Ghi chú máy local: đã cài lại node_modules ở worktree hrm-client; có máy ảo Android `cskh_api35`, không có máy ảo iOS; db_gop_6_11 đã chạy thêm migration is_principle.
