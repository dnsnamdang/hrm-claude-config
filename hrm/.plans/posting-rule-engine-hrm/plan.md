# Cấu hình hạch toán HRM — Đợt 1 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Đưa engine công thức hạch toán của ERP sang HRM, chạy shadow cho PXH loại 21 (xuất bán HĐ) và loại 20 (xuất sản xuất HĐ), kèm màn cấu hình và nút Bật/Tắt có quyền riêng.

**Architecture:** Engine (bảng `posting_*`, `PostingEngine`, registry, provider) nằm trong `hrm-api/Modules/Finance`. `ProductExportPostingService::postAccounting` vẫn tính bút toán cũ. Sau đó nó gọi `PostingRuntime` để chạy engine và so sánh. Nếu loại phiếu đang Bật, runtime trả bút toán của engine để lưu. Provider loại 21/20 tái dùng các hàm tính có sẵn của HRM, chỉ đổi đầu ra thành biến và collection.

**Tech Stack:** Laravel 8.83 (PHP 7.4 local / 8.1 Docker), `symfony/expression-language` ^5.4, Nuxt 2 + `vuedraggable` + `v-select2-component`, PHPUnit với `DatabaseTransactions` trên DB local `erp_hrm_check`.

**Spec:** `HRM/.plans/posting-rule-engine-hrm/design.md` (duyệt 04/12/2026)

**Nguồn port (chỉ đọc, không sửa):** worktree `ERP/TanPhatDev-wt-posting`, nhánh `gop_db-cau-hinh-hach-toan`:
- `app/Services/Posting/{PostingEngine,PostingShadowComparer,SafeExpressionLanguage,PostingVariableProviderRegistry,DynamicAccountResolverRegistry}.php`
- `app/Services/Posting/Contracts/*`, `app/Services/Posting/Providers/ProductExportVariableProvider.php`
- `app/Model/Accounting/Posting/*`, `database/migrations/2026_07_24_00000{1,2}_*.php`
- `app/Http/Controllers/Accounting/PostingRuleController.php`, `resources/views/.../posting_rules/{index,_script}.blade.php`

## Global Constraints

- ERP không sửa gì. Nhánh ERP `gop_db-cau-hinh-hach-toan` không push.
- Đợt 1 chỉ có 2 mã loại phiếu: `product_export.xuat_ban_hop_dong` (PXH type 21) và `product_export.xuat_san_xuat_hop_dong` (PXH type 20). Không có loại 14.
- Tên bảng giữ `posting_doc_types`, `posting_groups`, `posting_lines`, `posting_config_histories`, `posting_shadow_logs`. Trên `erp_hrm_check` các bảng này đã có từ ERP: migration HRM phải `dropIfExists` rồi tạo lại. Trước khi chạy migrate, xem các dòng `DB_` trong `.env`. Không bao giờ chạy lên `hrm_erp_gop` (production chỉ đọc).
- `posting_doc_types` thêm 3 cột: `engine_enabled` (bool, mặc định 0), `engine_toggled_by` (int, nullable), `engine_toggled_at` (datetime, nullable). Không có cờ env hay `config/posting.php`.
- Đầu ra engine phải đúng định dạng của `AccountDetail::createDataSaveDept`: `['number','value','type','ref','note', ...khoá cột thô]`. `type`: 1 là Nợ, 2 là Có. Khoá đối tượng là tên cột thô (`customer_id`, `employee_id`, `employee_department_id`, `obj_department_id`, `obj_part_id`, `obj_company_id`, `product_id`, `work_id`, `group`), không dùng `::class`.
- Khi loại phiếu đang Tắt: lưu bút toán cũ. Engine lỗi thì nuốt lỗi và ghi log, không bao giờ chặn hoàn tất phiếu.
- Khi loại phiếu đang Bật: guard chỉ gồm (1) có dòng, (2) cân Nợ=Có ±1đ, (3) mọi TK có trong `accounts`. Nếu không đạt thì không lưu bút toán nào, phiếu vẫn hoàn tất, và ghi `posting_shadow_logs` với `status='blocked'` kèm lý do.
- Quyền: `accounting.cau_hinh_hach_toan.manage` (xem + sửa) và `accounting.cau_hinh_hach_toan.toggle` (Bật/Tắt, `depends_on` `.manage`). Cả hai `platforms ['hrm']`. Khai trong Catalog, đồng bộ bằng `permission:catalog-sync`. Không dùng PermissionsTableSeeder.
- Cấu hình dùng chung toàn hệ, không theo công ty.
- Các test hồi quy hiện có phải vẫn xanh: `ProductExportPostingRegressionTest`, `PxkPhase2PostingType3And19Test`, `PxkPhase2PostingContractableNullTest`, `PxkPhase3Posting12_18_99Test`, `Phase4Type14PostingTest`.
- Không chạy 2 tiến trình phpunit cùng lúc (DB thật, dùng chung).
- Không commit hoặc push khi user chưa bảo.

## Review Focus

1. **Bật nhưng cấu hình hỏng** (công thức lỗi cú pháp, TK không tồn tại, lệch Nợ/Có). Phiếu vẫn phải hoàn tất, không có bút toán nào được lưu, và log `blocked` phải ghi rõ lý do. → test `test_enabled_but_unbalanced_saves_nothing_and_logs_blocked` (Task 3).
2. **Lưu cấu hình trong lúc phiếu đang ghi sổ.** Engine đọc cấu hình một lần cho mỗi lần `generate`, không đọc giữa chừng. Lưu cấu hình phải là một transaction gồm xoá group/line cũ, tạo mới, version++ và ghi snapshot. → test `test_save_is_atomic_and_bumps_version` (Task 6).
3. **Phiếu 21 thiếu HTHT hoặc thiếu trưởng phòng.** Luồng cũ trả lỗi và không hoàn tất phiếu. Engine không được đổi hành vi đó: runtime chỉ chạy sau khi luồng cũ `ok=true`. → test `test_legacy_error_short_circuits_engine` (Task 3).
4. **Người có `.manage` nhưng không có `.toggle` gọi thẳng API toggle.** Phải trả 403. → test `test_toggle_requires_toggle_permission` (Task 6).
5. **Giá trị lẻ khi chia thưởng/hoa hồng.** Collection phải mang sẵn số tiền đã làm tròn đúng như luồng cũ (`round` ở từng người), để khớp đến từng đồng. → test `test_type21_shadow_matches_legacy_exactly` (Task 4).

---

## File Structure

`hrm-api/`:
- `composer.json`: thêm `symfony/expression-language: ^5.4`
- `Modules/Finance/Database/Migrations/2026_12_05_000001_create_posting_rule_tables.php`: 5 bảng gộp từ 2 migration ERP, thêm 3 cột engine_*, thêm `posting_shadow_logs.status`
- `Modules/Finance/Entities/Posting/{PostingDocType,PostingGroup,PostingLine,PostingConfigHistory,PostingShadowLog}.php`
- `Modules/Finance/Services/Posting/{PostingEngine,PostingShadowComparer,SafeExpressionLanguage,PostingVariableProviderRegistry,DynamicAccountResolverRegistry,PostingRuntime}.php`
- `Modules/Finance/Services/Posting/Contracts/{PostingVariableProvider,DynamicAccountResolver}.php`
- `Modules/Finance/Services/Posting/Providers/{ContractSaleExportProvider,ContractProductionExportProvider}.php`
- `Modules/Finance/Services/Posting/PostingConfigService.php`: đọc, lưu, ghi lịch sử, bật/tắt (controller và command dùng chung)
- `Modules/Finance/Console/PostingSeedConfig.php`: lệnh `posting:seed-config {doc}`
- `Modules/Finance/Http/Controllers/V1/PostingRuleController.php`, `Modules/Finance/Routes/api.php`
- `Modules/Finance/Providers/FinanceServiceProvider.php`: đăng ký provider, resolver, command
- `Modules/Assign/Services/ProductExportPostingService.php`: móc runtime vào `postAccounting`
- `Modules/Assign/Services/Accounting/SupportAccountingTrait.php`: tách phần tính số khỏi phần ghi dòng (Task 5)
- `app/Support/Permissions/Catalog/accounting.php`
- Test: `Modules/Finance/Tests/Unit/Posting/*`, `Modules/Finance/Tests/Feature/Posting/*`

`hrm-client/`:
- `pages/finance/posting-rules/index.vue`
- `components/finance/posting-rules/{DocTypeList,GroupCard,FormulaModal,HistoryModal,ShadowLogModal}.vue`
- `components/subsystem-menu/finance.js`: thêm mục menu

`HRM/.plans/posting-rule-engine-hrm/`:
- `shadow_prod.php`: script đối chiếu shadow chỉ đọc (Task 8). Tài liệu nên nằm trong .plans, không để trong repo code.

---

### Task 1: Nền dữ liệu — composer, migration, model

**Files:**
- Modify: `hrm-api/composer.json`
- Create: `Modules/Finance/Database/Migrations/2026_12_05_000001_create_posting_rule_tables.php`
- Create: `Modules/Finance/Entities/Posting/*.php` (5 model)
- Test: `Modules/Finance/Tests/Unit/Posting/PostingModelsTest.php`

**Interfaces:**
- Produces:
  - `PostingDocType` (fillable như ERP, thêm `engine_enabled`, `engine_toggled_by`, `engine_toggled_at`), `groups(): HasMany` sắp theo `sort_order`, `scopeCode($q, string $code)`
  - `PostingGroup::lines(): HasMany`
  - `PostingLine::SIDE_NO = 1`, `PostingLine::SIDE_CO = 2`
  - `PostingConfigHistory` (cột `action` gồm `save` | `enable` | `disable`)
  - `PostingShadowLog` (cột `status` gồm `shadow` | `applied` | `blocked`, `reason` nullable, `matched`, `diff` json)

- [ ] **Step 1:** `composer require symfony/expression-language:^5.4`. Kiểm `composer show symfony/expression-language` ra 5.4.x.
- [ ] **Step 2: Viết test lỗi.** `test_doc_type_has_engine_flags_and_ordered_groups`: tạo doc type, 2 group `sort_order` 2 rồi 1, mỗi group 1 line. Assert `engine_enabled === false` mặc định, `groups->pluck('sort_order') == [1,2]`, `lines` đếm được 1. `test_shadow_log_casts_diff_json`.
- [ ] **Step 3:** Chạy `vendor/bin/phpunit Modules/Finance/Tests/Unit/Posting/PostingModelsTest.php`. Kỳ vọng FAIL (chưa có class).
- [ ] **Step 4: Viết migration và model.** Schema chép từ 2 migration ERP rồi gộp `loop_source` vào `posting_groups`. `up()` gọi `Schema::dropIfExists` 5 bảng trước (theo thứ tự con trước cha), sau đó mới tạo. Model chép từ `app/Model/Accounting/Posting/*`, namespace `Modules\Finance\Entities\Posting`.
- [ ] **Step 5:** Kiểm các dòng `DB_` trong `.env` trỏ `erp_hrm_check`. Sau đó chạy `php artisan module:migrate Finance`, rồi chạy lại test. Kỳ vọng PASS.

### Task 2: Engine thuần — expression, registry, PostingEngine, comparer

**Files:**
- Create: `Modules/Finance/Services/Posting/{SafeExpressionLanguage,PostingVariableProviderRegistry,DynamicAccountResolverRegistry,PostingEngine,PostingShadowComparer}.php`, `Contracts/*`
- Test: `Modules/Finance/Tests/Unit/Posting/PostingEngineTest.php`, `PostingShadowComparerTest.php`

**Interfaces:**
- Consumes: model Task 1.
- Produces (giữ chữ ký ERP):
  - `PostingEngine::generate(string $docTypeCode, $record): array`. Trả mảng dòng định dạng `createDataSaveDept`; `ref` = mảng `identify_number` của các dòng phía đối ứng cùng group (ERP để `[]`, HRM điền để khớp luồng cũ).
  - `PostingEngine::validateFormula(string $formula, array $allowedNames): ?string`. Trả `null` nếu hợp lệ, ngược lại trả chuỗi lỗi. Màn hình (Task 6) dùng hàm này.
  - `PostingShadowComparer::compare(array $legacy, array $engine): array{matched: bool, diff: array}`, `isBalanced(array $lines): bool`
  - `PostingVariableProviderRegistry::register(string $code, string $class)`, `for(string $code): ?PostingVariableProvider`, `has(string $code): bool`, `codes(): array`
  - `DynamicAccountResolverRegistry` giống ERP.

- [ ] **Step 1: Viết test lỗi** bằng một provider giả (class trong file test) đăng ký cho mã `test.doc`:
  - `test_fixed_lines_produce_createDataSaveDept_rows`: group 1 có Nợ 1311 `{A}+{B}` obj customer, Có 5111 `{A}`, Có 33311 `{B}`. Với A=100, B=10, assert 3 dòng: `['number'=>'1311','type'=>1,'value'=>110,'customer_id'=>7,'group'=>1,'ref'=>['5111','33311']]`, …
  - `test_zero_value_lines_dropped`
  - `test_loop_per_item_group_increments_group_per_item` (2 item → group 1, 2)
  - `test_loop_shared_group_when_item_free_line` (có dòng không dùng item: chỉ 1 group)
  - `test_unknown_fixed_account_skipped_and_logged`
  - `test_formula_rejects_function_calls` (`validateFormula('system(1)', …)` khác null)
  - Comparer: `test_compare_ignores_group_and_zero_rows`, `test_is_balanced_tolerates_1d`
- [ ] **Step 2:** Chạy 2 file test. Kỳ vọng FAIL.
- [ ] **Step 3: Port từ ERP.** Đổi namespace và model. Thay `Account` ERP bằng `Modules\Finance\Entities\Account\Account`. Chuẩn hoá khoá đối tượng về cột thô (`supplier_id` vẫn để riêng, `saveAccountDetail` tự xử lý). Điền `ref` theo chữ ký trên.
- [ ] **Step 4:** Chạy lại 2 file test. Kỳ vọng PASS.

### Task 3: Provider loại 20 + PostingRuntime + móc vào postAccounting

Làm loại 20 trước vì đơn giản: chỉ 1 cụm giá vốn. Việc này chứng minh toàn bộ đường ống chạy được trước khi làm loại 21.

**Files:**
- Create: `Modules/Finance/Services/Posting/Providers/ContractProductionExportProvider.php`, `Modules/Finance/Services/Posting/PostingRuntime.php`
- Modify: `Modules/Assign/Services/ProductExportPostingService.php` (`postAccounting` :65), `Modules/Finance/Providers/FinanceServiceProvider.php`
- Test: `Modules/Finance/Tests/Feature/Posting/Type20ShadowTest.php`

**Interfaces:**
- Consumes: `PostingEngine::generate`, `PostingShadowComparer`.
- Produces:
  - Mã `product_export.xuat_san_xuat_hop_dong`. Biến `GIA_VON` (tổng `round(export_price × qty × unit_coefficient)` của các dòng). Collection `products` có `product_id` và `line_total`. Object `@item` → `['product_id'=>…]`.
  - `PostingRuntime::choose(string $docTypeCode, $record, array $legacy): array{accounts: array, log: ?array}`. `accounts` là mảng sẽ được lưu; `[]` nghĩa là không lưu gì (bị chặn). `log` chứa dữ liệu shadow log đang chờ ghi.
  - `PostingRuntime::writeLog(?array $log, $record): void` gọi SAU khi `saveAccountDetail` thành công. Lỗi ở đây được nuốt.
  - `ProductExportPostingService::DOC_CODE_BY_TYPE = [21 => 'product_export.xuat_ban_hop_dong', 20 => 'product_export.xuat_san_xuat_hop_dong']`
- Thứ tự trong `choose`: nếu `!PostingVariableProviderRegistry::has($code)` hoặc doc type không có trong DB thì trả `accounts=$legacy`, `log=null`. Còn lại: chạy engine trong try/catch, so sánh. Nếu Tắt thì `accounts=$legacy`, `status=shadow`. Nếu Bật và đạt guard thì `accounts=$engine`, `status=applied`. Nếu Bật mà không đạt thì `accounts=[]`, `status=blocked`, `reason` = một trong `engine_rong` | `lech_no_co` | `tk_khong_ton_tai:<số TK>` | `loi_engine:<message>`.

- [ ] **Step 1: Viết test lỗi** trên PXH type 20 thật mới nhất có `getDataProductExportAccounting` ok (mẫu chọn phiếu giống `ProductExportPostingRegressionTest`; không có phiếu nào thì skip). Cấu hình test tạo trong test: group 1 loop `products`, Có 1561 `{item.line_total}` obj `@item`, Nợ 1541 `{GIA_VON}`.
  - `test_type20_shadow_matches_legacy`: `compare(legacy, PostingEngine::generate(...))['matched'] === true`
  - `test_disabled_saves_legacy_and_logs_shadow`: gọi `postAccounting` trên bản sao trạng thái 1 sau khi xoá `account_details` của phiếu (trong transaction). Assert có `posting_shadow_logs` `status='shadow'` và số dòng `account_details` bằng số dòng legacy có value>0.
  - `test_enabled_but_unbalanced_saves_nothing_and_logs_blocked`: Bật, sửa Nợ 1541 thành `{GIA_VON}+1000`. Assert `postAccounting` trả `[true, …]`, phiếu có 0 dòng `account_details`, log `status='blocked'`, `reason='lech_no_co'`.
  - `test_enabled_and_balanced_saves_engine_rows`: Bật, cấu hình đúng. Assert log `status='applied'`.
  - `test_legacy_error_short_circuits_engine`: PXH type 21 có HĐ thiếu HTHT (tạo trong transaction). Assert `postAccounting` vẫn trả lỗi như cũ và không có shadow log.
- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3: Implement provider, runtime và móc.** Provider tái dùng công thức của `costAccountingProduction`. Đăng ký provider ở `FinanceServiceProvider::boot()`. Móc vào `postAccounting` giữa bước lấy `$accounts` và `saveAccountDetail`: `$code = self::DOC_CODE_BY_TYPE[$pxh->type] ?? null`. Nếu `$code` có thì gọi `choose`. Nếu `accounts` rỗng thì bỏ qua bước save nhưng vẫn trả thành công.
- [ ] **Step 4:** Chạy test mới, rồi chạy lần lượt (không song song) 5 test hồi quy trong Global Constraints. Kỳ vọng tất cả PASS.

### Task 4: Provider loại 21 (8 cụm)

**Files:**
- Create: `Modules/Finance/Services/Posting/Providers/ContractSaleExportProvider.php`
- Modify: `Modules/Assign/Services/Accounting/SupportAccountingTrait.php`, `ProductExportPostingService.php` (`prepareData` :831, `costAccountingContractSale` :921)
- Test: `Modules/Finance/Tests/Feature/Posting/Type21ShadowTest.php`

**Interfaces:**
- Consumes: Task 2, Task 3 (`PostingRuntime`, `DOC_CODE_BY_TYPE`).
- Produces: mã `product_export.xuat_ban_hop_dong`. Catalog biến giữ tên ERP: `TIEN_HANG`, `THUE_TIEN_HANG`, `GIAM_TRU_DT`, `THUE_GIAM_TRU_DT`, `TY_LE_XUAT_TRU_VC`, `TY_LE_XUAT_HH_DV`, `GT_HOP_DONG`, `GT_HANG_HOA`, `GT_DV_SUA_CHUA`, `CP_VAN_CHUYEN`, `QUY_THUONG_HD`, `QUY_THUE_TNCN`. Thêm `GIA_VON_155` và `GIA_VON_1561`.
  - Collections, mỗi item mang cả số tiền đã làm tròn đúng như luồng cũ (`amount`) lẫn tỉ lệ (`rate`) để kế toán sửa công thức:
    - `bonus_recipients{employee_id, employee_department_id, amount, rate}`
    - `tndn_recipients{employee_id, employee_department_id, amount, rate}`
    - `commission_recipients{employee_id, employee_department_id, month_amount, quarter_amount}`
    - `risk_departments{obj_key, obj_id, risk_fund_amount}`
    - `products_assembly{product_id, line_total}`
    - `products_stock{product_id, line_total}`
  - Giá vốn tách 2 collection theo kho lắp ráp (Có 155) và kho thường (Có 1561). Lý do: TK có phụ thuộc từng dòng hàng, mà resolver động chỉ nhìn cả phiếu.
  - Objects: `phieu`, `creator` (`employee_id` = `contract.created_by`), `creator_dept` (+ `employee_department_id` = `contract.department_id`), `customer` (`customer_id` = `contract.customer_id`), `@item`.
- Refactor trait: mỗi cụm 4–8 tách hàm `build<Cụm>Recipients(...): array{rows: array, err: ?string}` trả danh sách người nhận và số tiền. Hàm `*Accounting` cũ chỉ còn lặp danh sách đó và gọi `createDataSaveDept`. Provider gọi chính các hàm `build*` này, không viết lại công thức.

- [ ] **Step 1: Viết test lỗi.** Dùng PXH 21 như `ProductExportPostingRegressionTest`. Cấu hình lấy từ seed Task 5 (gọi `PostingSeedConfig` trong `setUp`).
  - `test_type21_shadow_matches_legacy_exactly`: `matched === true` và `value_mismatch` rỗng (không chấp nhận lệch 2đ như ERP).
  - `test_type21_groups_cover_all_8_clusters`: tập `work_id` của engine bằng tập `work_id` của legacy.
- [ ] **Step 2:** Chạy `ProductExportPostingRegressionTest` trước khi refactor và lưu snapshot ra scratchpad. Sau refactor trait, snapshot phải y hệt.
- [ ] **Step 3: Refactor trait và viết provider.**
- [ ] **Step 4:** Chạy test mới và 5 test hồi quy. Kỳ vọng PASS.

### Task 5: Lệnh seed cấu hình mẫu

**Files:**
- Create: `Modules/Finance/Console/PostingSeedConfig.php`, `Modules/Finance/Services/Posting/PostingConfigService.php`
- Modify: `FinanceServiceProvider` (`$this->commands([...])`)
- Test: `Modules/Finance/Tests/Feature/Posting/PostingSeedConfigTest.php`

**Interfaces:**
- Produces:
  - `PostingConfigService::save(string $code, array $groups, int $userId, string $note = ''): PostingDocType`. Trong 1 transaction: xoá group/line cũ, tạo mới, `version++`, ghi `PostingConfigHistory(action='save', snapshot=…)`. `$groups` có dạng payload API ở Task 6.
  - `PostingConfigService::toggle(string $code, bool $on, int $userId): PostingDocType`. Ghi `engine_*` và lịch sử `enable`/`disable`.
  - `PostingConfigService::snapshot(PostingDocType $dt): array`
  - Lệnh `posting:seed-config {doc : 21|20|all} {--force}`. Mặc định không ghi đè doc type đã có group; `--force` thì ghi bằng `save()`. Doc type luôn được tạo hoặc giữ với `engine_enabled=0`.
- Cấu hình 21: lấy từ v4 trên `dev_erp_2` (doc 6, 8 group, 18 dòng) rồi đổi sang biến và collection HRM của Task 4 (cụm giá vốn thành 2 group, loop `products_assembly`/`products_stock`). Cấu hình nằm dạng mảng PHP trong lệnh. Cấu hình 20 như Task 3.

- [ ] **Step 1: Viết test lỗi.**
  - `test_seed_is_idempotent`: chạy 2 lần, số group không đổi, version = 1.
  - `test_force_bumps_version_and_writes_history`
  - `test_seed_keeps_engine_disabled`
- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4:** Chạy test, rồi `php artisan posting:seed-config all` trên `erp_hrm_check`. Kỳ vọng PASS, có 2 doc type.

(Task 4 dùng lệnh này trong `setUp`, nên làm Task 5 trước Task 4 hoặc cùng lúc. Thứ tự thực hiện: 1 → 2 → 3 → 5 → 4 → 6 → 7 → 8.)

### Task 6: API + quyền

**Files:**
- Create: `Modules/Finance/Http/Controllers/V1/PostingRuleController.php`
- Modify: `Modules/Finance/Routes/api.php` (trong nhóm `/v1/finance`, theo mẫu `due-configs`), `app/Support/Permissions/Catalog/accounting.php`
- Test: `Modules/Finance/Tests/Feature/Posting/PostingRuleApiTest.php`

**Interfaces:**
- Consumes: `PostingConfigService`, `PostingVariableProviderRegistry`, `PostingEngine::validateFormula`.
- Produces. Tiền tố `/v1/finance/posting-rules`. Mọi route có `checkPermission:accounting.cau_hinh_hach_toan.manage`, riêng `toggle` có thêm `.toggle`.
  - `GET doc-types` → `[{code, name, group_name, version, engine_enabled, last_shadow: {total, matched, blocked}}]`
  - `GET config?code=` → `{doc_type, groups:[{id,name,sort_order,loop_source,lines:[{id,side,account,formula,obj,note,sort_order}]}], catalog:{variables, collections, objects, attributes}}`
  - `POST save {code, groups, note}` → 422 nếu có công thức sai (`errors["groups.i.lines.j.formula"]`) hoặc TK cố định không tồn tại.
  - `POST toggle {code, enabled}` → doc type sau khi đổi
  - `GET history?code=` → danh sách lịch sử, mới nhất trước
  - `GET shadow-logs?code=&status=&page=` → phân trang 20
- Catalog: sửa entry `.manage` đang có (chưa commit) thành `platforms ['hrm']`. Thêm `.toggle` (`kind` action, `scopes []`, `depends_on ['accounting.cau_hinh_hach_toan.manage']`, `platforms ['hrm']`, `legacy []`, `feature` 'Cấu hình hạch toán'). Làm theo skill `permission-seeder`.

- [ ] **Step 1: Viết test lỗi.**
  - `test_toggle_requires_toggle_permission`: user chỉ có `.manage` gọi toggle thì 403.
  - `test_save_is_atomic_and_bumps_version`: save với 1 dòng công thức sai thì 422, version và group không đổi. Save hợp lệ thì version+1 và có history.
  - `test_config_returns_catalog_from_provider`
  - `test_shadow_logs_filter_by_status`
- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3: Implement.** Chạy `php artisan permission:catalog-sync`, rồi cấp 2 mã cho vai trò Super admin local (HRM Super admin không bypass quyền).
- [ ] **Step 4:** Chạy test. Kỳ vọng PASS.

### Task 7: Màn hình Vue

**Files:**
- Create: `hrm-client/pages/finance/posting-rules/index.vue`, `components/finance/posting-rules/{DocTypeList,GroupCard,FormulaModal,HistoryModal,ShadowLogModal}.vue`
- Modify: `components/subsystem-menu/finance.js`: thêm mục "Cấu hình hạch toán", `link: '/finance/posting-rules'`, `codes: ['accounting.cau_hinh_hach_toan.manage']`, đặt cạnh "Danh mục tài khoản"

**Interfaces:**
- Consumes: API Task 6 qua `this.$store.dispatch('apiGet'|'apiPost', 'finance/posting-rules/...')`.
- Bố cục bám màn ERP (`index.blade.php` + `_script.blade.php`):
  - Trái: `DocTypeList` gom theo `group_name`, chấm trạng thái xanh/xám/đỏ (Bật / Tắt / có log `blocked` gần đây).
  - Phải: thanh trên có tên, version và công tắc Bật/Tắt (chỉ hiện khi user có `.toggle`, xác nhận trước khi đổi; khi bật thì cảnh báo nếu tỉ lệ khớp shadow < 100%). Dưới là danh sách `GroupCard` kéo thả bằng `vuedraggable`. Mỗi card có bảng dòng (Nợ/Có, TK dùng `v-select2-component` theo danh mục TK, công thức mở `FormulaModal` ƒx chèn biến từ catalog, đối tượng).
  - Nút Lưu, Lịch sử (`HistoryModal`) và Nhật ký đối chiếu (`ShadowLogModal`).
- Dùng các skill `select-and-input-state`, `modal-popup`, `form-validate` (lỗi 422 hiện dưới ô), `unsaved-changes`.

- [ ] **Step 1: Implement.**
- [ ] **Step 2: Kiểm bằng trình duyệt** (skill `run-hrm`, Playwright, ảnh để ở scratchpad):
  - Mở màn, chọn loại 21, thấy 9 group.
  - Sửa một công thức thành `{TIEN_HANG}+` rồi Lưu: hiện lỗi dưới ô, version không đổi.
  - Sửa đúng rồi Lưu: version+1, Lịch sử có bản mới.
  - User không có `.toggle`: không thấy công tắc.

### Task 8: Script đối chiếu shadow trên production (chỉ đọc)

**Files:**
- Create: `HRM/.plans/posting-rule-engine-hrm/shadow_prod.php` (chạy bằng `php artisan tinker` hoặc `require` trong `artisan tinker`, đọc kết nối read-only cấu hình như memory `erp-local-env-points-to-prod-db`)

**Interfaces:**
- Consumes: `PostingEngine::generate`, `getDataProductExportAccounting`, `PostingShadowComparer`.
- Hành vi: chỉ SELECT. Cấu hình engine đọc từ local `erp_hrm_check`, phiếu đọc từ production. Chạy mọi PXH 21/20 `status=1`. Ghi kết quả ra file JSON trong scratchpad, không ghi DB production. In tổng: số phiếu, số khớp, top lệch theo TK.

- [ ] **Step 1:** Viết script. Chạy thử với `--limit=5`.
- [ ] **Step 2:** Chạy toàn bộ. Kỳ vọng loại 20 khớp 100%, loại 21 khớp 100% (phiếu lệch thì liệt kê để xem lại cùng user).
- [ ] **Step 3:** Ghi kết quả vào mục "Kết quả đợt 1" cuối file này. Cập nhật `HRM/.plans/STATUS.md`.

---

## Triển khai (sau khi user duyệt kết quả)

1. `composer install` (server phải có `symfony/expression-language`).
2. Preflight: `SHOW TABLES LIKE 'posting_%'` trên DB đích phải rỗng (ERP và HRM dùng chung DB; nhánh ERP `gop_db-cau-hinh-hach-toan` tạo bảng cùng tên, khác schema, và KHÔNG được push). Sau đó chạy `php artisan module:migrate Finance`. Migration throw nếu gặp bảng `posting_*` đã có dữ liệu.
3. `php artisan permission:catalog-sync`. Kiểm output chỉ thêm 2 mã mới; local từng sửa 43 mã lệch, nên prod có thể lệch tương tự. Sau đó cấp `.manage` / `.toggle` cho vai trò kế toán trưởng.
4. Nếu prod bật `USE_VERSION`, thêm `/finance/posting-rules` vào `allowed_links`, nếu không menu sẽ 404.
5. `php artisan posting:seed-config all`
6. Để Tắt, chạy shadow ít nhất 1–2 tuần, xem Nhật ký đối chiếu.
7. **Trước khi cho kế toán Bật (đợt 1.5, chưa làm):**
   - lệnh đăng lại bút toán cho phiếu bị chặn (`blocked`), vì hiện phiếu bị chặn hoàn tất mà không có bút toán và không tự đăng lại;
   - Bật/Tắt có kiểm version cấu hình.

## Kết quả đợt 1

Chạy ngày 04/12/2026 bằng `HRM/.plans/posting-rule-engine-hrm/shadow_prod.php`. Script chỉ đọc. Phiếu lấy từ `hrm_erp_gop`. Cấu hình engine lấy từ `erp_hrm_check` (loại 21 v3, loại 20 v1).

- **Production (`hrm_erp_gop`): 0 phiếu loại 21, 0 phiếu loại 20.** Prod chưa có luồng xuất hàng theo HĐ HRM. Không có `product_export_requests` loại 20/21, và bảng `contracts` chỉ có 1 dòng từ 2024. Vì vậy chưa có phiếu nào để đối chiếu, tỉ lệ khớp không xác định, và không có phiếu lệch.
- **Chạy thử trên local (`--target=local`, erp_hrm_check):**
  - Loại 21: khớp 1/1 (PXH-34580; legacy 28 dòng, engine 21 dòng; sau khi gộp theo khoá thì khớp).
  - Loại 20: khớp 1/1 (PXH-34581). Phiếu này 0đ: legacy có 2 dòng giá trị 0, engine không sinh dòng nào.
- **An toàn ghi:**
  - Phiên prod đặt `SET SESSION TRANSACTION READ ONLY`; đã kiểm `@@transaction_read_only=1`.
  - Có guard `beforeExecuting` chặn mọi câu lệnh không phải SELECT, và mỗi phiếu chạy trong transaction rồi rollback.
  - Nhật ký câu lệnh trên prod: chỉ có 2 câu SELECT, 0 câu bị chặn, không truy vấn rò sang kết nối khác.
  - Selftest trên local cho thấy cả guard và phiên read-only đều chặn được UPDATE.
- **Hệ quả:** điều kiện "khớp 100% trên production" chưa kiểm được. Khi luồng HĐ HRM lên prod (deploy nhánh và bắt đầu có PXH 20/21) thì chạy lại script, hoặc dựa vào shadow log (để Tắt 1–2 tuần, theo bước 5 phần Triển khai).

## Quyết định khi thực thi (ledger SDD, 04/12/2026)

- làm trên nhánh feature trong repo chính, không dùng worktree — worktree symlink vendor nạp code repo chính (memory) và Task 1 cần composer require — nếu sai: phải dọn nhánh, không ảnh hưởng develop.
- diff Catalog chưa commit (.manage, platforms erp) mang theo nhánh; Task 6 sửa và commit — nếu sai: 1 entry catalog.
- chấp nhận sort_order + side tinyint 1/2 (plan đã chốt SIDE_NO=1/SIDE_CO=2, sort_order) — Task 2 phải đổi code ERP dùng 'order'/'no'/'co'; Task 5 seed map v4 — nếu sai: đổi lại cột
- Task 2 Important #1 (supplier_id phải ghi cả customer_id như createDataSaveDept) — plan sai tiền đề "saveAccountDetail tự xử lý"; spec yêu cầu đúng định dạng createDataSaveDept → sửa — nếu sai: 1 dòng.
- Task 3 concern 2 — Bật + engine rỗng + legacy không có dòng value>0 (phiếu 0đ) → coi là applied (không lưu gì), không log blocked — guard 'có dòng' nhằm bắt cấu hình hỏng, phiếu 0đ hợp lệ — nếu sai: thiếu cảnh báo cho phiếu 0đ. Gửi kèm fix round.
- Task 5 concern 3 — --force KHÔNG reset engine_enabled — tắt/bật là quyết định có quyền .toggle, seed không được đè — nếu sai: phải tắt tay sau force.
- Task 5 concern 4 — save() không validate là đúng plan; Task 6 controller validate 422 trước khi gọi save — nếu sai: gọi save trực tiếp lưu công thức hỏng.
- bonus/TNCN rounding — plan yêu cầu khớp TUYỆT ĐỐI loại 21 → Task 4 đổi công thức seed 21 nhóm thưởng/TNCN sang {item.amount} (đã làm tròn như legacy), giữ rate cho kế toán — vì v4 làm tròn 1 lần lệch ~1đ — nếu sai: kế toán sửa tỉ lệ phải sửa công thức thay vì amount.
- Task 4 provider contract — month_amount/quarter_amount/risk_fund_amount đã nhân pct_wo_cost và làm tròn như legacy; @creator/@creator_dept = contract.created_by + contract.department_id; risk @item mang objColumnFor(objectable_type)=>objectable_id.
- Task 6 — groups rỗng → 422 (min:1) — cấu hình rỗng khi Bật chặn mọi phiếu, không có nhu cầu hợp lệ — nếu sai: không thể xoá hết cấu hình qua UI (dùng Tắt thay thế). Gửi kèm fix round 1.
- Task 8 — prod chưa có PXH 20/21 → chấp nhận local 1/1 + regression byte-identical 22.437 phiếu + test khớp tuyệt đối; xác nhận thật bằng Nhật ký đối chiếu sau deploy (để Tắt 1–2 tuần) — nếu sai: lệch chỉ lộ ra ở shadow log, engine vẫn Tắt nên không ảnh hưởng sổ.
- fix wave gồm I1 (engine bỏ dòng/nhóm do lỗi → chặn loi_engine), I2 (migration dropAll chỉ drop khi bảng rỗng & khác shape HRM, else throw), Minor2 (cấm Bật khi chưa có nhóm), test applied ghi đúng dòng engine (Task3 deferred), nuxt build — rẻ, chặn sổ sai khi bật — nếu sai: thêm vài giờ code thừa.
- I3 (đăng lại phiếu bị chặn) + Minor4 (toggle check version) PARK sang trước khi Bật engine (đợt 1.5) — engine mặc định Tắt nên không ảnh hưởng sổ khi merge/deploy — nếu sai: user bật engine trước khi có lệnh đăng lại → phiếu bị chặn thiếu bút toán phải hạch toán tay.
- nhánh ERP gop_db-cau-hinh-hach-toan coi là superseded, không push (đã chốt với user 04/12) — xung đột tên bảng posting_* xử lý bằng guard migration + preflight SHOW TABLES trong deploy notes — nếu sai: ai đó push nhánh ERP thì migration HRM throw rõ ràng thay vì xoá dữ liệu.

Commit: hrm-api c52aa6816..1abd48934 (develop 941788995), hrm-client b07ff8852 (base 9a201f104), nhánh feature/posting-rule-engine-hrm, chưa push.

## Đợt 1.5 — Đăng lại phiếu bị chặn + kiểm phiên bản khi Bật/Tắt (user duyệt 04/12/2026)

**Mục tiêu:** trước khi kế toán Bật, phải có cách ghi bút toán cho phiếu đã hoàn tất nhưng bị chặn, và Bật/Tắt không dựa trên cấu hình cũ.

1. **Đăng lại (repost):**
   - Đầu vào: log `blocked` của một loại phiếu, chọn một phiếu hoặc tất cả phiếu bị chặn chưa xử lý.
   - Với từng phiếu: khoá dòng phiếu (`lockForUpdate`) rồi gọi lại `ProductExportPostingService::postAccounting`. Hàm này đã idempotent: phiếu đã có bút toán thì bỏ qua.
   - Đánh dấu log bị chặn cũ là đã xử lý: migration MỚI thêm `resolved_at`, `resolved_by`, `resolved_log_id`; không sửa migration cũ.
   - Kết quả với từng phiếu: `applied` (đã ghi), `blocked` (vẫn chặn, kèm lý do), hoặc `skipped` (đã có bút toán).
   - Số "bị chặn" trên thẻ loại phiếu chỉ đếm log chưa xử lý.
   - Kênh: API `POST /v1/finance/posting-rules/repost` và lệnh `php artisan posting:repost {code} {--log=*} {--all-blocked}`.
   - UI: nút trong Nhật ký đối chiếu, cho từng phiếu và cho tất cả.
   - Quyền: `.toggle`, vì đăng lại là ghi sổ.
2. **Toggle kiểm phiên bản:** FE gửi `version` đang xem. Nếu BE thấy lệch thì trả 409 "Cấu hình đã được thay đổi bởi người khác, vui lòng tải lại".
3. **Kèm, nhỏ:**
   - Khi Bật, kiểm "có cấu hình" chỉ đếm nhóm đang dùng (`active`).
   - Popup điều kiện báo lỗi ngay khi gõ `{item.*}`.
- Quyết định khi review đợt 1.5:
  - Phiếu đã sang quyết toán hợp đồng (status 12/13) KHÔNG đăng lại tự động: báo lỗi riêng, kế toán hạch toán tay. Nếu sai thì phải nới điều kiện trạng thái trong `postAccounting`.
  - Đăng lại khi engine Tắt vẫn cho phép, ghi theo hạch toán cũ, và hộp xác nhận phải nói rõ.
  - Đăng lại tất cả: tối đa 50 phiếu/lần, xử lý phiếu cũ trước.

### Tiến độ đợt 1.5 + sửa sau test trình duyệt (04/12/2026)
- [x] Test trình duyệt (Playwright script, DB local erp_hrm_check, đã backup/restore): 10 mục đạt; luồng thật Bật loại 21 + đăng lại PXH-34580 → 21 dòng, Nợ = Có = 80.543.085, khớp legacy từng TK.
- [x] Sửa 5 lỗi UI (lỗi công thức tiếng Việt + 1 toast; Lịch sử xem bản cũ + tóm tắt tự sinh; loading Bật/Tắt; bảng chênh lệch nhật ký; padding footer) — api `b1c74728e`, client `8a46d4f4a`.
- [x] Đợt 1.5: repost (API + `posting:repost` + nút Nhật ký, quyền `.toggle`, migration `resolved_*`), toggle kiểm version (409), Bật chỉ đếm nhóm active, popup điều kiện chặn `{item.*}` — api `b2a9401c5`, client `f02717b3a`.
- [x] Fix review đợt 1.5: `hasMainEntries` loại dòng bốc xếp (dùng chung postAccounting + repost), group offset sau nhóm bốc xếp, chỉ đóng log khi có bằng chứng, "tất cả" cũ trước + tối đa 50/lần, status 12/13 báo hạch toán tay, 409 không xoá chỉnh sửa chưa lưu — api `9a40735bf` (đã gỡ `ScheduleRegulationVersionRequest.php` lọt commit), client `3ce7fc0c3`. Test: PostingRepostTest 13/13, PostingRuleApiTest 11/11, Type21Shadow 4/4, Type20Shadow 7/7, regression byte-identical OK.
- [x] Fix re-review N2/m1–m3: "Đăng lại tất cả" bỏ qua phiếu không đăng lại được (báo riêng số phiếu cần hạch toán tay), repost gửi version/engine kỳ vọng → 409, sau 409 cập nhật version, thông báo riêng khi không phát sinh bút toán — api `1179f0e0c`, client `c95bc3bd3` (commit 17:10–17:11; phiên chưa báo kết quả test/re-review cuối).
- [ ] Xác nhận test + re-review cho commit `1179f0e0c`/`c95bc3bd3`; xem trên trình duyệt hộp xác nhận "Đăng lại tất cả".
- [ ] User chọn xử lý nhánh: merge develop / push + PR / giữ nguyên; rồi gop_db.

### Checkpoint — 2026-12-04 17:15 (wrap up tự động)
Vừa hoàn thành: đợt 1 + test trình duyệt + sửa 5 lỗi UI + đợt 1.5 (đăng lại phiếu bị chặn, toggle kiểm version) + 2 vòng fix review. Nhánh `feature/posting-rule-engine-hrm`: hrm-api HEAD `1179f0e0c` (c52aa6816..1179f0e0c), hrm-client HEAD `c95bc3bd3` (b07ff8852..c95bc3bd3). CHƯA push (chưa có trên origin).
Đang làm dở: xác nhận kết quả test/re-review của vòng fix cuối (N2 + m1–m3).
Bước tiếp theo: chạy lại tuần tự các test Posting* + regression; user chọn merge/PR; deploy theo mục Triển khai (migrate, catalog-sync + cấp `.manage`/`.toggle`, `posting:seed-config all`, để Tắt 1–2 tuần theo dõi Nhật ký đối chiếu).
Blocked: —
Ghi chú: DB local namdangit (emp 13) vẫn đang tạm `company_role`=1 (chưa trả về 2); tiến trình Chromium cũ từ 20/11 treo Playwright MCP.
