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

---

# Đợt 2 — Mở rộng engine cho các loại PXH còn lại, bốc xếp, nhập cha, xuất bán hàng mượn

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development hoặc superpowers:executing-plans, thực hiện từng task theo thứ tự. Các bước dùng checkbox `- [ ]`.

**Goal:** Đưa 11 loại chứng từ còn lại trong spec §5 vào Posting Rule Engine:
- PXH loại 4, 17, 3, 19, 9/10, 18, 12, 99
- bốc xếp
- nhập cha tự động
- xuất bán hàng mượn

Mỗi loại cần:
- có provider biến
- có cấu hình mẫu cho ra bút toán y hệt luồng cũ
- cắm `PostingRuntime::choose` để chạy được Tắt (shadow) và Bật
- đăng lại được khi bị chặn

Đích: shadow trên dữ liệu prod khớp 100% phiếu thật. Riêng các chênh lệch được chấp nhận phải liệt kê tường minh (mục "Chênh lệch chấp nhận").

**Architecture:**
- Giữ nguyên khung đợt 1: provider + resolver + engine + runtime + comparer.
- Luồng cũ chỉ refactor để TÁCH hàm "build" thuần (không ghi DB). Hàm build được dùng chung cho legacy và provider, và được khoá bằng regression test trước khi tách.
- Engine thay đổi đúng 3 điểm, ghi ở mục "Thay đổi engine": E1 TK động theo dòng lặp, E2 độ chính xác theo loại chứng từ, E3 legacy rỗng.
- Mỗi loại chứng từ có hook và khoá idempotent riêng:
  - bốc xếp: dòng `contractable_type = CONTRACTABLE_WAREHOUSE_EXPORT`
  - PXH chính: `hasMainEntries`
  - nhập cha: invoiceable `PRODUCT_IMPORT`
  - bán mượn: invoiceable `BORROW_SELL`

**Tech Stack:** giống đợt 1 (Laravel 8 / PHP 7.4, `symfony/expression-language`, Nuxt 2).

**Spec:** `design.md` §5 (phạm vi đợt 2) và §10b (bốc xếp/nhập cha/xuất bán là loại chứng từ riêng; TK động 18/19/9/10 đi qua DynamicAccountResolver).

## Đợt 2 — Global Constraints

- **Engine Tắt = byte-identical.** Mọi loại phiếu ghi `account_details` y hệt trước đợt 2, gồm số tiền (kể cả phần thập phân), ref, group, contractable và meta.
  - Mỗi lần refactor đều phải xanh `ProductExportPostingRegressionTest`, các test `PxkPhase2*`/`PxkPhase3*`, và `BorrowSellPosting*Test`.
  - Regression mới viết TRƯỚC khi tách hàm (Task 1).
- **phpunit:**
  - Không chạy 2 process song song (DB thật, non-transactional).
  - Chỉ chạy đường dẫn test cụ thể, đặt trong nháy, ví dụ `vendor/bin/phpunit 'Modules/Finance/Tests/Feature/Posting/Type4ShadowTest.php'`.
  - KHÔNG BAO GIỜ chạy cả suite.
- **DB:**
  - Chỉ dùng DB local `erp_hrm_check`.
  - Prod `hrm_erp_gop` chỉ được đọc qua script shadow read-only (Task 10): `SET SESSION TRANSACTION READ ONLY`, guard `beforeExecuting` chặn mọi câu không phải SELECT, rollback từng phiếu.
  - Không lấy mật khẩu từ Sequel Ace/Keychain.
- **Git:**
  - `git add` chỉ đường dẫn cụ thể.
  - KHÔNG BAO GIỜ commit `hrm-api/Modules/MasterData/Http/Requests/ScheduleRegulationVersionRequest.php` và `hrm-client/components/regulation-config/RegulationConfigScreen.vue`.
  - Trailer `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  - KHÔNG push.
- **Migration:** chỉ thêm migration MỚI (module Finance). Không sửa `2026_12_05_000001_create_posting_rule_tables.php`.
- **Nơi đặt file:** file tạm và script shadow đặt ở scratchpad của session, KHÔNG để ở `ERP-HRM/` hay trong repo code.
- **Không viết lại công thức nghiệp vụ trong provider.** Provider chỉ gọi các hàm build tách ra từ luồng cũ, nên số liệu là một nguồn duy nhất.
- **Cấu hình mẫu mặc định Tắt:**
  - `posting:seed-config` không đổi `engine_enabled`.
  - `--force` vẫn giữ trạng thái Bật/Tắt như đợt 1.

## Đợt 2 — Thay đổi engine (chỉ những gì bắt buộc)

| Mã | Thay đổi | Vì sao không tránh được |
|---|---|---|
| **E1** | TK động theo dòng lặp: `account = '@item.<field>'`. Engine đọc `$item['vars'][field]` như **số hiệu TK** và phải tồn tại trong `accounts`; nếu không có thì `loi_engine` (Bật → blocked `tk_khong_ton_tai:`). Chỉ hợp lệ trong nhóm có `loop_source`. Sửa ở `PostingEngine::resolveAccountIdentifyNumber` (:439) — nhận thêm `$item`. Validate lưu ở `PostingRuleController` (:376-377): `@item.*` chỉ cho nhóm lặp và `field` phải thuộc `itemFields` của collection; `@KEY` giữ như cũ. | Loại 19/9/10: Có `acc->account_has` **theo từng dòng kho kế toán** (`ProductExportPostingService.php:508-516`, `:533-541`). `DynamicAccountResolver::resolve($key, $record)` chỉ theo phiếu, không theo dòng. |
| **E2** | Độ chính xác theo loại chứng từ: migration MỚI thêm `posting_doc_types.value_precision` (tinyint, default 0). `PostingEngine::buildLine` (:332) đổi `round((float)$value)` → `round((float)$value, $precision)`. Precision đọc 1 lần/generate. Dòng `== 0` sau làm tròn vẫn bị bỏ. | Loại 3/4/9/10/17/18/19, bốc xếp, bán mượn: luồng cũ KHÔNG round. Số được lưu decimal(16,2) qua `saveAccountDetail`. Nếu engine round về đồng theo từng dòng (vd loại 4: Nợ 3311 = round(giamua+vat) so với Có 156 round(giamua) + Có 33311 round(vat)) thì lệch ±1đ/sản phẩm, cộng dồn qua N sản phẩm vượt dung sai `isBalanced` ±1đ → Bật sẽ blocked `lech_no_co` hàng loạt, và Tắt sẽ ghi giá trị khác legacy. Loại 21/20 giữ 0 → byte-identical đợt 1. |
| **E3** | Legacy rỗng: (a) `PostingRuntime::choose` — nếu `$legacy` rỗng VÀ engine sinh rỗng thì trả `log = null` ở cả Tắt và Bật (không spam shadow); legacy rỗng mà engine có dòng → log diff như thường. (b) Hook `postAccounting` (:102) gọi `choose` TRƯỚC `if (empty($accounts)) return`. Cũng làm như vậy cho hook bốc xếp, nhập cha và bán mượn. | Loại 12/99 (`:556-557`) luồng cũ trả `[true, [], '']`. Spec muốn cấu hình được bút toán cho các loại này, nên engine phải được gọi khi legacy rỗng. Hành vi khi Tắt không đổi: legacy rỗng → không ghi gì. |

Không đổi gì thêm ở engine. Các chỗ sau đã đủ, không cần sửa:
- `cost_debt_id`/`work_id` đưa vào bằng túi đối tượng `@<key>`, vì `objectValues` merge mọi key vào dòng.
- TK động theo phiếu (`account_debt`, `account_has`, `delivery.account`) dùng resolver hiện có.
- Một mã cho nhiều nhánh dùng `attributes()` + điều kiện nhóm (`cond_expr`) hiện có.

## Đợt 2 — Review Focus

1. **Byte-identical khi Tắt cho mọi loại đã refactor (17, bán mượn) và mọi hook mới.** Test ghim:
   - `ProductExportPostingRegressionTest::test_type17_tat_byte_identical_snapshot` (Task 1, chạy lại ở Task 6)
   - `BorrowSellPostingRegressionTest::test_firm_hrm_wr_tat_byte_identical_snapshot` (Task 1, chạy lại ở Task 7)
2. **E2 — precision 2 giữ cân Nợ/Có và khớp phần thập phân legacy; precision 0 không đổi đợt 1.** Test ghim:
   - `PostingEnginePrecisionTest::test_precision_2_keeps_cents_and_balance_type4_multi_product`
   - `PostingEnginePrecisionTest::test_precision_0_default_unchanged_type21` (Task 2)
3. **E1 — `@item.<field>` chỉ hợp lệ trong nhóm lặp, TK không tồn tại → blocked chứ không ghi.** Test ghim:
   - `PostingEngineItemAccountTest::test_item_account_resolves_per_row`
   - `test_item_account_missing_blocks_when_enabled`
   - `PostingRuleApiTest::test_save_rejects_item_account_outside_loop` (Task 2)
4. **Idempotency theo từng loại chứng từ không giẫm nhau.** Bốc xếp và PXH chính cùng invoiceable PRODUCT_EXPORT nhưng khoá khác nhau; đăng lại bốc xếp không xoá/ghi đè cụm chính và ngược lại. Test ghim: `ArrangeDeliveryShadowTest::test_repost_boc_xep_khong_dung_cum_chinh_va_nguoc_lai` (Task 5).
5. **E3 — 12/99 không sinh shadow log khi cấu hình rỗng, và loại 21/20 có phiếu 0đ không đổi hành vi.** Test ghim:
   - `Type12And99ShadowTest::test_empty_config_no_log_no_entries`
   - `test_enabled_with_config_posts_when_legacy_empty` (Task 8)

## Đợt 2 — Bảng quyết định theo loại chứng từ

Mỗi loại có đủ các mục: mã chứng từ, nguồn số liệu (tái dùng), biến/collection/TK động, bút toán legacy cần tái tạo, khoá idempotent, chỗ hook, và cách đăng lại.

### PXH loại 4 — Xuất trả NCC
- **Mã:** `product_export.xuat_tra_ncc`.
- **Precision:** 2.
- **Nguồn:** inline `:467-482`. Tách thành `public function returnSupplierLines(ProductExport $pxh): array` → `[['product_id','giamua','vat','vat_percent'], ...]` (giữ nguyên `(float)`, không round). Legacy gọi lại hàm này.
- **Biến:** `TIEN_HANG` = Σgiamua; `THUE` = Σvat.
- **Collection** `products`: vars `{product_id, giamua, vat}`, object `{product_id}`.
- **Đối tượng:** `ncc` → `{supplier_id}` của YCNH nguồn (`resolveReturnSourceImportRequest`, 1 nhà cung cấp/phiếu).
- **Cấu hình mẫu:** 1 nhóm lặp `products`, mỗi sản phẩm 1 group như legacy:
  - Nợ 3311 `{item.giamua}+{item.vat}` obj `@ncc`
  - Có 156 `{item.giamua}` obj `@item`
  - Có 33311 `{item.vat}` không đối tượng. Dòng 0 bị bỏ, khớp `if ($p->vat_percent)`.
- **Hook:** `postAccounting` (đã có); thêm `4 => 'product_export.xuat_tra_ncc'` vào `DOC_CODE_BY_TYPE` (:62-65). Meta contractable = HĐ mua (:841) giữ nguyên, vì engine không đụng meta.
- **Đăng lại:** reposter PXH hiện có (map tự sinh từ `DOC_CODE_BY_TYPE`, `PostingRepostService.php:82-85`). Gate HOAN_TAT; 12/13 → hạch toán tay.

### PXH loại 3 — Xuất mượn
- **Mã:** `product_export.xuat_muon`.
- **Precision:** 2.
- **Nguồn:** `:487-493`. Tách `public function borrowExportLines(ProductExport $pxh): array` → `[['product_id','total']]` (total = ep×qty×coef, không round).
- **Biến:** `TIEN_HANG`.
- **Collection** `products`: `{product_id, total}`.
- **Cấu hình mẫu:** nhóm lặp `products`:
  - Nợ 157 `{item.total}` obj `@item`
  - Có 1561 `{item.total}` obj `@item`
- **Hook và đăng lại:** như loại 4.

### PXH loại 18 — Xuất sản xuất
- **Mã:** `product_export.xuat_san_xuat`.
- **Precision:** 2.
- **Nguồn:** `:544-555`. Tổng = Σ ep×qty×coef. Tách `public function productionExportTotal(ProductExport $pxh): float`.
- **Biến:** `TIEN_HANG`.
- **Resolver mới:**
  - `TK_NO_PHIEU` → id TK theo số hiệu `$pxh->account_debt`
  - `TK_CO_PHIEU` → id TK theo `$pxh->account_has`
  - Đăng ký trong `FinanceServiceProvider` (:54-58), cạnh provider.
- **Đối tượng** `chung_tu` → `{cost_debt_id: $pxh->cost_debt_id, work_id: $pxh->work}`. Giá trị `''`/null coi như nhau ở comparer.
- **Cấu hình mẫu:** 1 nhóm, không lặp:
  - Nợ `@TK_NO_PHIEU` `{TIEN_HANG}` obj `@chung_tu`
  - Có `@TK_CO_PHIEU` `{TIEN_HANG}` obj `@chung_tu`
- **Hook và đăng lại:** như loại 4.

### PXH loại 19 — Xuất thực hiện HĐ; loại 9/10 — Xuất ghép/tách
- **Mã:**
  - `product_export.xuat_thuc_hien_hd` (19)
  - `product_export.xuat_ghep_tach` (9 và 10 dùng CHUNG một mã). Thuộc tính `LOAI_PHIEU` (9 = Ghép, 10 = Tách) để sẵn cho kế toán tách bút toán nếu cần; cấu hình mẫu không dùng.
  - Đăng ký: `DOC_CODE_BY_TYPE` thêm `19`, `9`, `10`; 9 và 10 trỏ cùng mã.
- **Precision:** 2.
- **Nguồn:** `:494-543`. Tách `public function accWarehouseLines(ProductExport $pxh): array` → `[['product_id','account_has','total']]` (total = `export_price×export_qty`, không round, không hệ số — giống legacy).
- **Biến:** `TIEN_HANG` = Σtotal.
- **Collection** `acc_rows`: vars `{product_id, account_has, total}`, object `{product_id}`.
- **Đối tượng:**
  - `chung_tu` → `{cost_debt_id, work_id}` cho 19
  - `chung_tu` → `{work_id}` cho 9/10 (legacy 9/10 KHÔNG có cost_debt — `:529-532`)
- **Cấu hình mẫu**, dạng shared-group: một nhóm `loop_source = acc_rows` có dòng không tham chiếu item, để Nợ tổng chỉ xuất hiện 1 lần — khớp legacy dồn 1 group:
  - Nợ `@TK_NO_PHIEU` `{TIEN_HANG}` obj `@chung_tu`
  - Có `@item.account_has` (**E1**) `{item.total}` obj `@item`
- **Hook và đăng lại:** như loại 4.

### PXH loại 17 — Xuất bán SC-BĐ theo HĐ dịch vụ
- **Mã:** `product_export.xuat_bd_sc`.
- **Precision:** 2.
- **Nguồn:** `getDataProductExportAccountingType17` (:624-818) + `prepareDataType17` (:578-603, private → public).
- **Refactor:** tách `public function buildType17Data(ProductExport $pxh): array{ok: bool, err: string, values: array, recipients: array, cost_lines: array}` thuần.
  - `values`: gross, gross_vat, discount, discount_vat, sale_invoice, sale_invoice_vat, percent, các con số HTHT.
  - `recipients`: từng dòng đã tính sẵn số tiền KHÔNG round như legacy, gồm `kind` (bonus/tndn/commission/risk/…), `account`, `employee_id`, `employee_department_id`, `obj_*`, `amount`.
  - `cost_lines`: từng sản phẩm, đã round như `costAccounting` :949.
  - `getDataProductExportAccountingType17` dựng lại bút toán từ `buildType17Data`.
  - Giữ nguyên các lỗi:
    - `' Không tìm thấy hạch toán của hợp đồng X\n'`
    - lỗi `managerLeadId`
    - quirk `rootDeptId`
    - dedup trưởng BP
- **Biến:** `TIEN_HANG`, `THUE_TIEN_HANG`, `CHIET_KHAU`, `THUE_CHIET_KHAU`, `GIAM_TRU_DT`, `THUE_GIAM_TRU_DT`, `TY_LE_XUAT`, `GIA_VON_1561`, cùng các số HTHT cần cho công thức.
- **Collection:**
  - `products` (giá vốn) `{product_id, line_total}`
  - một collection cho mỗi cụm người nhận, mỗi item có `amount` + `rate` (giống loại 21)
  - `risk_departments` `{obj_key, obj_id, risk_fund_amount}`
- **Đối tượng:**
  - `customer` → KH của HĐ DV
  - `creator_dept` → người lập + phòng HĐ, dùng ở Có 5111. Thêm `work_id` = 15 qua `job_code` của dòng (đã có).
- **Cấu hình mẫu** tái tạo đúng thứ tự group của legacy:
  - Doanh thu: Nợ 1311 / Có 5111 (`DOANH_THU` 15) / Có 33311
  - Chiết khấu: Nợ 5211 (20) / Nợ 33311 / Có 1311
  - Giảm trừ: Nợ 5213 (16) / Nợ 33311 / Có 1311
  - Giá vốn Nợ 632 / Có 1561 theo từng sản phẩm. TK Nợ lấy đúng như `costAccounting`.
  - Các cụm phòng: 5211 / 35241 / 3335 / 6411
  - Quỹ rủi ro: 6411 / 35241
  - Mỗi dòng con là 1 group: nhóm lặp per-item.
- **Hook:** `postAccounting` (sẵn có).
- **Đăng lại:** như loại 4.
- **Rủi ro cao nhất của đợt**, vì vậy Task 6 nằm sau khi E1/E2 và các loại đơn giản đã ổn.

### PXH loại 12 — Xuất hàng gửi; loại 99 — Xuất khác
- **Mã:** `product_export.xuat_hang_gui` (12) và `product_export.xuat_khac` (99).
- **Precision:** 2.
- **Provider:** `SimpleExportProvider` dùng chung cho 12/99 (và tái dùng cho 3 nếu muốn). Biến `TIEN_HANG` = Σ ep×qty×coef; collection `products` `{product_id, total}`.
- **Cấu hình mẫu:** RỖNG (chỉ tạo loại chứng từ, không nhóm). Theo đợt 1, không Bật được khi chưa có nhóm active.
- **Hook:** `postAccounting` sau E3(b).
- **Đăng lại:** reposter PXH; `has_main` = `hasMainEntries`.
- **Không áp dụng cho loại 6/7:** vẫn nằm ngoài `DOC_CODE_BY_TYPE`, nên không gọi `choose`.

### Bốc xếp (cụm phụ của PXH)
- **Mã:** `product_export.boc_xep`.
- **Precision:** 2.
- **Record:** `ProductExport` (phiếu cha). Provider tự tìm delivery bằng đúng truy vấn `:297-299` (`parent_id`, `TYPE_EXPORT`, `first()`).
- **Nguồn:** tách `public function arrangeDeliveryData(ProductExport $pxh): ?array` từ `:291-374` → `{rent_type, account, total_money, vat, vat_amount, total_cost, cost_debt_id, work_id, supplier_id, executors:[{employee_id, employee_price, work_id}]}`. Trả về `null` khi không có bốc xếp hoặc khi `rent_type` rỗng.
- **Thuộc tính:** `HINH_THUC` (1 = Công ty tự làm, 2 = Thuê ngoài).
- **Biến:** `TIEN_BOC_XEP` (total_money), `VAT_PERCENT`, `THUE_BOC_XEP` (vat_amount, không round), `TONG_TIEN` (total_cost).
- **Collection** `executors` `{employee_id, employee_price}`, object `{employee_id, work_id}`.
- **Resolver:** `TK_BOC_XEP` → id TK theo `$delivery->account`.
- **Đối tượng:**
  - `chi_phi` → `{cost_debt_id, work_id}`
  - `ncc` → `{supplier_id}`
- **Cấu hình mẫu:**
  - Nhóm "Thuê ngoài có VAT", điều kiện `HINH_THUC == 2 && VAT_PERCENT > 0`:
    - Nợ `@TK_BOC_XEP` `{TIEN_BOC_XEP}` obj `@chi_phi`
    - Nợ 1331 `{THUE_BOC_XEP}`
    - Có 3311 `{TONG_TIEN}` obj `@ncc`
  - Nhóm "Thuê ngoài không VAT", điều kiện `HINH_THUC == 2 && VAT_PERCENT == 0`:
    - Nợ `@TK_BOC_XEP` `{TIEN_BOC_XEP}` obj `@chi_phi`
    - Có 3311 `{TIEN_BOC_XEP}` obj `@ncc`
  - Nhóm "Công ty tự làm", điều kiện `HINH_THUC == 1`, nhóm lặp `executors` dạng shared:
    - Nợ `@TK_BOC_XEP` `{TIEN_BOC_XEP}` obj `@chi_phi`
    - Có 33481 `{item.employee_price}` obj `@item`
- **Hook:** trong `postArrangeDeliveryAccounting`, sau khi dựng `$accounts` và trước khi save.
  - Gọi `PostingRuntime::choose('product_export.boc_xep', $pxh, $accounts)`.
  - Group engine cộng offset = `max(group)` hiện có (như legacy `$group + 1`).
  - Log `invoiceable_type = PRODUCT_EXPORT`; mã chứng từ tách riêng khỏi cụm chính.
  - Meta contractable = WAREHOUSE_EXPORT giữ nguyên.
- **Idempotent:** giữ khoá `contractable_type = CONTRACTABLE_WAREHOUSE_EXPORT` (:303-309).
- **Đăng lại:** reposter riêng `product_export.boc_xep`:
  - `post` = `postArrangeDeliveryAccounting`
  - `has_main` = tồn tại dòng WAREHOUSE_EXPORT
  - `blocker` giống PXH (HOAN_TAT; 12/13 → tay)
  - `repostable_ids` = PXH HOAN_TAT có delivery với `rent_type`

### Nhập cha tự động (ContractProductImport)
- **Mã:** `product_import.nhap_cha_tu_dong`.
- **Precision:** 0, vì legacy đã `round(total)`.
- **Nguồn:** `:224-279`. Tách `public function parentImportLines(ContractProductImport $imp): array` → `[['product_id','total']]`, đã round và lọc `> 0`.
- **Biến:** `TONG_NHAP`.
- **Collection** `products` `{product_id, total}`.
- **Cấu hình mẫu:** shared-group lặp `products`:
  - Nợ 155 `{item.total}` obj `@item`
  - Có 1541 `{TONG_NHAP}`
- **Hook:** `postParentImportAccounting` trước save. Log `invoiceable_type = PRODUCT_IMPORT`.
- **Idempotent:** giữ (exists invoiceable PRODUCT_IMPORT).
- **Đăng lại:** reposter riêng. Gate status `HOAN_TAT` của ContractProductImport; `post` = `postParentImportAccounting`.

### Xuất bán hàng mượn (BorrowSell)
- **Mã:** `borrow_sell.xuat_ban_hang_muon`, MỘT mã.
- **Thuộc tính:** `LOAI_HD` (firm / hrm / wr_service), lấy theo `contractable_type`. Các nhóm doanh thu/thưởng có điều kiện theo `LOAI_HD`.
- **Precision:** 2.
- **Nguồn:** `BorrowSellPostingService::getDataAccounting` (:125-173), `firmBranch` (:231-282) và `wrServiceBranch` (:314-392).
  - Tách `public function buildData(BorrowSell $bs): array{ok, err, values, collections}` thuần: prepare + giá vốn + người nhận.
  - Hai nhánh tái dùng `SupportAccountingTrait::build*Recipients` như provider loại 21.
  - Giữ `RuntimeException` như cũ.
  - Giá vốn:
    - nhánh firm/HRM: Có 157 = round(ep×qty), không hệ số (:294-307)
    - nhánh WR: Có 1561 = round(ep×qty×coef) (:399-411)
    - Tách 2 collection `products_157` / `products_1561`.
- **Hook:** `BorrowSellPostingService::postAccounting` (:73-119), ngay sau `getDataAccounting`.
  - Gọi `choose` kể cả khi legacy rỗng (E3).
  - Log `invoiceable_type = INVOICEABLE_BORROW_SELL`.
  - Blocked → trả ok, không ghi (không throw), để transaction ở `BorrowSellService.php:238-247` không rollback.
- **Idempotent:** service hiện KHÔNG kiểm tra. Thêm `hasEntries(BorrowSell)` để kiểm tồn tại dòng invoiceable BORROW_SELL; chỉ dùng trong reposter, KHÔNG thêm vào luồng thường, để giữ byte-identical.
- **Đăng lại:** reposter riêng, gate theo đúng trạng thái mà `BorrowSellService` gọi `postAccounting`. Task 7 bước 1 xác định trạng thái đó và ghi vào test.
- **Ngoài phạm vi:** `postDeliveryTripAccounting` (:444-509).

### Chênh lệch chấp nhận (ghi vào nhật ký Task 10, không tính là lệch)
1. **Ref:**
   - Loại 19/9/10, dòng Nợ: legacy ghi ref là chuỗi `implode(',')`. Khi có > 1 TK, `saveAccountDetail` không tìm thấy và bỏ ref; engine `fillRefs` ghi đủ ref.
   - Bốc xếp thuê ngoài có VAT, dòng Có 3311: legacy ref `[account, 1311]` (gõ nhầm); engine ghi `1331`.
   - Comparer bỏ qua `ref`.
2. **Số group:**
   - Nhập cha: legacy bắt đầu group 2.
   - Loại 19/9/10: legacy bắt đầu `group+1`.
   - Engine đánh số từ 1 (+offset). Comparer bỏ qua `group`.
3. **Làm tròn:** dung sai ±1đ theo khoá của comparer. Với precision 2 kỳ vọng lệch 0.
4. **Loại 21/20 trước đợt 2:** không đổi; precision 0.

## Đợt 2 — File Structure

**hrm-api (tạo mới)**
- `Modules/Finance/Database/Migrations/2026_12_06_000001_add_value_precision_to_posting_doc_types.php` (E2)
- `Modules/Finance/Services/Posting/Providers/`:
  - `ReturnSupplierExportProvider.php` (4)
  - `BorrowExportProvider.php` (3)
  - `ProductionExportProvider.php` (18)
  - `AccWarehouseExportProvider.php` (19, 9/10 — 1 class, tham số mã)
  - `ServiceRepairExportProvider.php` (17)
  - `SimpleExportProvider.php` (12/99)
  - `ArrangeDeliveryProvider.php`
  - `ParentImportProvider.php`
  - `BorrowSellProvider.php`
- `Modules/Finance/Services/Posting/Resolvers/`:
  - `SlipDebitAccountResolver.php` (`TK_NO_PHIEU`)
  - `SlipCreditAccountResolver.php` (`TK_CO_PHIEU`)
  - `ArrangeDeliveryAccountResolver.php` (`TK_BOC_XEP`)
- Test `Modules/Finance/Tests/Feature/Posting/`:
  - `PostingEnginePrecisionTest.php`
  - `PostingEngineItemAccountTest.php`
  - `Type4ShadowTest.php`, `Type3And18ShadowTest.php`, `Type19And9_10ShadowTest.php`, `Type17ShadowTest.php`, `Type12And99ShadowTest.php`
  - `ArrangeDeliveryShadowTest.php`, `ParentImportShadowTest.php`, `BorrowSellShadowTest.php`
- `Modules/Finance/Tests/Feature/BorrowSellPostingRegressionTest.php`

**hrm-api (sửa)**
- `Modules/Assign/Services/ProductExportPostingService.php`: tách hàm build; `DOC_CODE_BY_TYPE`; hook bốc xếp và nhập cha; E3(b)
- `Modules/Finance/Services/BorrowSell/BorrowSellPostingService.php`: `buildData`, hook, `hasEntries`
- `Modules/Finance/Services/Posting/PostingEngine.php` (E1, E2) và `PostingRuntime.php` (E3a)
- `Modules/Finance/Http/Controllers/V1/PostingRuleController.php`: validate `@item.*`; trả danh sách TK động cho FE
- `Modules/Finance/Services/Posting/PostingRepostService.php`: reposters bốc xếp, nhập cha, bán mượn
- `Modules/Finance/Console/PostingSeedConfig.php`
- `Modules/Finance/Providers/FinanceServiceProvider.php`
- `Modules/Assign/Tests/Feature/ProductExportPostingRegressionTest.php`: thêm snapshot

**hrm-client (sửa)**
- `components/finance/posting-rules/GroupCard.vue`: ô TK có thêm option động `@KEY` (từ catalog) và `@item.<field>` khi nhóm có lặp
- `DocTypeList.vue`: đã gom theo `group_name` (:43-49), không sửa; chỉ cần seed đặt `group_name`

## Đợt 2 — Tasks (theo thứ tự rủi ro)

### Task 1: Khoá hành vi legacy bằng snapshot trước khi refactor

**Files:**
- `Modules/Assign/Tests/Feature/ProductExportPostingRegressionTest.php`
- `Modules/Finance/Tests/Feature/BorrowSellPostingRegressionTest.php` (mới)

- [x] **Step 1:** Thêm snapshot cho từng loại. Mỗi test dựng fixture trên DB local, gọi luồng cũ, so mảng `account_details` đã chuẩn hoá (number, type, value tới 2 số lẻ, ref, group, mọi id đối tượng, contractable, invoiceable) với snapshot cứng trong test:
  - `test_type4_tat_byte_identical_snapshot`: 2 sản phẩm, 1 có VAT 10%, giá lẻ để ra phần thập phân
  - `test_type3_tat_byte_identical_snapshot`
  - `test_type18_tat_byte_identical_snapshot`
  - `test_type19_tat_byte_identical_snapshot`: 2 TK `account_has` khác nhau, ref chuỗi
  - `test_type9_and_10_tat_byte_identical_snapshot`
  - `test_type17_tat_byte_identical_snapshot`: đủ 3 cụm doanh thu, có cụm phòng + quỹ rủi ro
  - `test_boc_xep_outsource_vat_snapshot`, `test_boc_xep_outsource_no_vat_snapshot`, `test_boc_xep_company_snapshot`
  - `test_parent_import_snapshot`
- [x] **Step 2:** `BorrowSellPostingRegressionTest::test_firm_hrm_wr_tat_byte_identical_snapshot` gồm 3 case theo `contractable_type`.
- [x] **Step 3:** Chạy tuần tự từng file, kỳ vọng xanh trên code HIỆN TẠI:
  - `vendor/bin/phpunit 'Modules/Assign/Tests/Feature/ProductExportPostingRegressionTest.php'`
  - `vendor/bin/phpunit 'Modules/Finance/Tests/Feature/BorrowSellPostingRegressionTest.php'`
- [x] **Step 4:** Commit (chỉ 2 file test): `test(posting): snapshot legacy đợt 2 trước refactor`.

### Task 2: Engine E1 + E2 (+ validate controller)

**Files:**
- `PostingEngine.php`, `PostingRuleController.php`
- migration `2026_12_06_000001_add_value_precision_to_posting_doc_types.php`
- `PostingDocType` (fillable/cast)
- test `PostingEnginePrecisionTest.php`, `PostingEngineItemAccountTest.php`, `PostingRuleApiTest.php`

**Interfaces:**
- `PostingEngine::resolveAccountIdentifyNumber(PostingLine $line, $record, string $docTypeCode, ?array $item = null): ?string`
- `PostingEngine::buildLine(...)` nhận thêm `int $precision`
- Migration: `$table->unsignedTinyInteger('value_precision')->default(0)->after('engine_enabled')`

- [x] **Step 1 (test đỏ):**
  - `PostingEnginePrecisionTest::test_precision_2_keeps_cents_and_balance_type4_multi_product`: provider giả, 3 dòng lẻ, tổng Nợ = Có tới 0.01, giá trị dòng khớp `round(x, 2)`.
  - `test_precision_0_default_unchanged_type21`: chạy lại cấu hình mẫu 21 → kết quả trùng đợt 1.
  - `test_zero_after_rounding_dropped`
- [x] **Step 2 (test đỏ):**
  - `PostingEngineItemAccountTest::test_item_account_resolves_per_row`: 2 item, `account_has` 1561/155 → 2 dòng Có đúng TK.
  - `test_item_account_missing_blocks_when_enabled`: TK `9999` → choose Bật → `blocked` với lý do bắt đầu bằng `tk_khong_ton_tai:`.
  - `test_item_account_in_non_loop_group_errors`
- [x] **Step 3 (test đỏ):** `PostingRuleApiTest`:
  - `test_save_rejects_item_account_outside_loop` → 422
  - `test_save_rejects_item_account_unknown_field` → 422
  - `test_catalog_lists_dynamic_accounts`: response catalog có `dynamic_accounts: [{key,label}]` từ `DynamicAccountResolverRegistry::codes()`
- [x] **Step 4:** Cài đặt E1/E2 + validate + migration. Chạy local `php artisan module:migrate Finance`.
- [x] **Step 5:** Chạy tuần tự 3 file test trên, sau đó `Type21ShadowTest.php`, `Type20ShadowTest.php` và `PostingRepostTest.php`. Tất cả phải xanh.
- [x] **Step 6:** Commit (đường dẫn cụ thể): `feat(posting): TK động theo dòng lặp + độ chính xác theo loại chứng từ`.

### Task 3: Loại 4, 3, 18 (đơn giản, TK cố định / theo phiếu)

**Files:**
- `ProductExportPostingService.php`: tách `returnSupplierLines`, `borrowExportLines`, `productionExportTotal`; `DOC_CODE_BY_TYPE` thêm 4/3/18
- 3 provider: `ReturnSupplierExportProvider`, `BorrowExportProvider`, `ProductionExportProvider`
- 2 resolver: `SlipDebitAccountResolver`, `SlipCreditAccountResolver`
- `FinanceServiceProvider.php`, `PostingSeedConfig.php`
- test `Type4ShadowTest.php`, `Type3And18ShadowTest.php`

**Interfaces:**
- `PostingSeedConfig` signature mới: `posting:seed-config {doc : 21|20|4|3|18|19|9_10|17|12|99|boc_xep|nhap_cha|ban_muon|all} {--force}`
- `CODE_BY_DOC` chứa mã tương ứng. Khi tạo doc type, đặt `name`, `group_name` ("Xuất hàng" / "Nhập hàng" / "Bán hàng mượn") và `value_precision` theo bảng quyết định.
- Mã có cấu hình mẫu rỗng (12/99): chỉ tạo doc type, KHÔNG gọi `$service->save`.

- [x] **Step 1:** Mỗi loại có 3 test:
  - `test_shadow_tat_logs_match_and_legacy_written`: Tắt → ghi legacy, log `matched = true`
  - `test_enabled_writes_engine_identical_to_legacy`: Bật → dòng ghi trùng snapshot Task 1, kể cả số lẻ
  - `test_seed_config_creates_precision_2_and_off`
- [x] **Step 2:** Tách hàm build, cho legacy gọi lại, rồi chạy snapshot Task 1 (xanh).
- [x] **Step 3:** Viết provider, resolver và cấu hình mẫu; chạy các test của Step 1.
- [x] **Step 4:** Chạy lại `PostingSeedConfigTest.php`, `PxkPhase2PostingType3And19Test.php` và `PxkPhase3Posting12_18_99Test.php`.
- [x] **Step 5:** Commit: `feat(posting): engine cho PXH loại 4, 3, 18`.

### Task 4: Loại 19, 9/10 (dùng E1)

**Files:**
- `ProductExportPostingService.php`: `accWarehouseLines`; `DOC_CODE_BY_TYPE` thêm 19/9/10
- `AccWarehouseExportProvider.php` (constructor nhận mã; đăng ký 2 lần)
- `PostingSeedConfig.php`
- `Type19And9_10ShadowTest.php`

- [x] **Step 1 (test):**
  - `test_type19_enabled_identical_except_ref`: so mọi cột trừ ref; ref dòng Nợ engine = danh sách TK Có
  - `test_type9_no_cost_debt_on_debit`
  - `test_type10_each_credit_row_own_total`: khoá fix HRM so với bug ERP
  - `test_account_debt_missing_blocks`: `account_debt` không tồn tại → Bật blocked `tk_khong_ton_tai:`
- [x] **Step 2:** Tách hàm, chạy snapshot Task 1; viết provider và cấu hình mẫu; chạy test Step 1 cùng `PxkPhase2PostingType3And19Test.php` và `PxkPhase2Type19ValidationTest.php`.
- [x] **Step 3:** Commit: `feat(posting): engine cho PXH loại 19, 9/10 (TK động theo dòng kho)`.

### Task 5: Bốc xếp + nhập cha (loại chứng từ riêng, hook mới)

**Files:**
- `ProductExportPostingService.php`: `arrangeDeliveryData`, `parentImportLines`, hook trong `postArrangeDeliveryAccounting` và `postParentImportAccounting`
- `ArrangeDeliveryProvider.php`, `ParentImportProvider.php`, `ArrangeDeliveryAccountResolver.php`
- `PostingRepostService.php`, `PostingSeedConfig.php`
- `ArrangeDeliveryShadowTest.php`, `ParentImportShadowTest.php`

**Interfaces:** `PostingRepostService::reposters()` thêm 2 khoá `product_export.boc_xep` và `product_import.nhap_cha_tu_dong`, cùng shape `{invoiceable_type, find, post, code, belongs, repostable_ids, blocker, has_main}`.

- [x] **Step 1 (test):**
  - `ArrangeDeliveryShadowTest`:
    - `test_outsource_vat_enabled_identical_except_ref_1331`
    - `test_outsource_no_vat_identical`
    - `test_company_executors_identical`
    - `test_group_offset_after_main_cluster`
    - `test_idempotent_by_warehouse_export_rows`
    - `test_repost_boc_xep_khong_dung_cum_chinh_va_nguoc_lai`: bốc xếp bị chặn + cụm chính đã ghi → đăng lại bốc xếp chỉ ghi dòng WAREHOUSE_EXPORT; đăng lại PXH chính khi chỉ có bốc xếp → `hasMainEntries` false → ghi cụm chính, group nối sau
  - `ParentImportShadowTest`:
    - `test_enabled_identical`
    - `test_idempotent`
    - `test_repost_blocked_parent_import`
- [x] **Step 2:** Tách hàm, chạy snapshot Task 1; cắm hook (E3b áp dụng); viết reposter; chạy test Step 1 và `PostingRepostTest.php`.
- [x] **Step 3:** Commit: `feat(posting): engine cho bốc xếp và nhập cha tự động`.

### Task 6: Loại 17 (refactor lớn nhất)

**Files:**
- `ProductExportPostingService.php`: `buildType17Data`; `prepareDataType17` → public; `DOC_CODE_BY_TYPE` thêm 17
- `ServiceRepairExportProvider.php`, `PostingSeedConfig.php`
- `Type17ShadowTest.php`

- [x] **Step 1:** Tách `buildType17Data` và cho `getDataProductExportAccountingType17` chỉ dựng bút toán từ dữ liệu này. Chạy `test_type17_tat_byte_identical_snapshot`; kỳ vọng xanh, không đổi một số lẻ nào.
- [x] **Step 2 (test):**
  - `test_enabled_identical_full_clusters`
  - `test_missing_wr_support_accounting_keeps_legacy_error`: lỗi xảy ra trước `choose`, không có log
  - `test_manager_lead_error_unchanged`
  - `test_shadow_tat_matched`
- [x] **Step 3:** Viết provider và cấu hình mẫu; chạy test Step 2, sau đó chạy lại toàn bộ `ProductExportPostingRegressionTest.php`.
- [x] **Step 4:** Commit: `feat(posting): engine cho PXH loại 17 (bán SC-BĐ)`.

### Task 7: Xuất bán hàng mượn

**Files:**
- `BorrowSellPostingService.php`: `buildData`, hook, `hasEntries`
- `BorrowSellProvider.php`, `PostingRepostService.php`, `PostingSeedConfig.php`
- `BorrowSellShadowTest.php`

- [x] **Step 1:** Đọc `BorrowSellService.php:225-270` để chốt trạng thái phiếu khi gọi `postAccounting`, rồi ghi vào `blocker`/`repostable_ids`.
- [x] **Step 2:** Tách `buildData`. Chạy `BorrowSellPostingRegressionTest.php`, `BorrowSellPostingFirmTest.php` và `BorrowSellPostingWrServiceTest.php`; tất cả phải xanh.
- [x] **Step 3 (test):**
  - `test_firm_enabled_identical`
  - `test_hrm_enabled_identical`
  - `test_wr_service_enabled_identical`
  - `test_blocked_does_not_rollback_borrow_sell_transaction`
  - `test_delivery_trip_accounting_untouched`
  - `test_repost_skips_when_entries_exist`
- [x] **Step 4:** Viết provider (thuộc tính `LOAI_HD`), cấu hình mẫu và reposter; chạy test Step 3, sau đó `BorrowSellDeliveryTripAccountingTest.php`.
- [x] **Step 5:** Commit: `feat(posting): engine cho xuất bán hàng mượn`.

### Task 8: Loại 12/99 + E3

**Files:**
- `PostingRuntime.php` (E3a)
- `ProductExportPostingService.php` (E3b, `DOC_CODE_BY_TYPE` thêm 12/99)
- `SimpleExportProvider.php`, `PostingSeedConfig.php`
- `Type12And99ShadowTest.php`

- [x] **Step 1 (test):**
  - `test_empty_config_no_log_no_entries`
  - `test_enabled_with_config_posts_when_legacy_empty`: dựng 1 nhóm Nợ 157 / Có 1561 trong test
  - `test_type21_zero_value_slip_unchanged`: loại 21 có phiếu 0đ → không đổi hành vi (legacy 21/20 luôn sinh dòng 0đ nên không "rỗng": vẫn 1 shadow log matched, không ghi dòng)
- [x] **Step 2:** Cài đặt; chạy test Step 1, `PxkPhase3Posting12_18_99Test.php`, `Type21ShadowTest.php` và `Type20ShadowTest.php`.
- [x] **Step 3:** Commit: `feat(posting): loại chứng từ 12/99 cấu hình được khi legacy rỗng`.

> Ghi chú thứ tự: E3b đụng hook chung. Vì vậy đặt sau khi các loại khác đã có test shadow, để mọi hồi quy hiện ra ngay. Task 5 và Task 7 đã gọi `choose` trước nhánh rỗng ở hook RIÊNG của chúng; Task 8 chỉ đổi hook `postAccounting`.

### Task 9: FE — chọn TK động

**Files:** `hrm-client/components/finance/posting-rules/GroupCard.vue`

- [x] **Step 1:** Ô TK thêm nhóm option:
  - "TK động": `@KEY` từ `catalog.dynamic_accounts`
  - "TK theo dòng lặp": `@item.<field>`, chỉ hiện khi `group.loop_source`, lấy từ `itemFields` của collection
  - Bỏ lặp → dòng có TK `@item.*` bị xoá TK (giống `obj` ở :281-283).
- [x] **Step 2:** Kiểm tay trên local (skill run-hrm): cấu hình mẫu loại 19 hiển thị đúng hai TK; lưu → reload vẫn giữ.
- [x] **Step 3:** Commit (chỉ `GroupCard.vue`): `feat(posting-ui): chọn TK động và TK theo dòng lặp`.

### Task 10: Shadow trên dữ liệu prod (read-only) — chốt "khớp legacy"

**Files:** script `shadow_prod_dot2.php` trong scratchpad của session, theo pattern `shadow_prod.php` đợt 1. KHÔNG commit.

- [x] **Step 1:** Script mở kết nối prod với các biện pháp an toàn của đợt 1:
  - `SET SESSION TRANSACTION READ ONLY`
  - `DB::beforeExecuting` throw với mọi câu không phải SELECT
  - mỗi phiếu chạy trong transaction rồi rollback
  - Credential lấy từ `.env` ERP theo memory, KHÔNG lấy từ Sequel Ace/Keychain.
- [x] **Step 2:** Với từng mã (4, 3, 18, 19, 9/10, 17, bốc xếp, nhập cha, bán mượn), lấy TẤT CẢ phiếu thật đã hoàn tất. Nếu > 2.000 phiếu/loại thì lấy 2.000 phiếu mới nhất và ghi lại con số. Cho từng phiếu:
  - legacy = hàm build hiện tại → `$accounts`
  - engine = `PostingEngine::generate` với cấu hình mẫu (nạp vào bộ nhớ, không ghi DB)
  - So bằng `PostingShadowComparer` và kiểm `isBalanced(engine)`.
  - So thêm với `account_details` thực đang lưu: chỉ thống kê, vì dữ liệu cũ có thể đã sửa tay.
- [x] **Step 3:** Báo cáo cho mỗi loại: số phiếu, khớp, lệch, mất cân. Liệt kê từng phiếu lệch kèm khoá và chênh lệch. Lệch nằm trong mục "Chênh lệch chấp nhận" thì xếp riêng.
- [x] **Step 4:** Tiêu chí đạt: 0 lệch ngoài danh sách chấp nhận và 0 mất cân. Có lệch → quay lại task của loại đó, sửa provider/cấu hình mẫu (KHÔNG sửa legacy), rồi chạy lại.
- [x] **Step 5:** Ghi kết quả (số liệu, không dữ liệu khách hàng) vào mục "Kết quả đợt 2" của plan này.

## Đợt 2 — Triển khai (bổ sung mục Triển khai đợt 1)
1. `php artisan module:migrate Finance`: thêm `value_precision`.
2. `php artisan posting:seed-config all`: tạo 11 loại chứng từ mới ở trạng thái Tắt. 12/99 không có cấu hình. 21/20 đã có thì bỏ qua.
3. Không cần catalog-sync quyền mới, vì vẫn dùng `.manage`/`.toggle` của đợt 1.
4. Để Tắt 1–2 tuần, theo dõi Nhật ký đối chiếu theo từng loại; sau đó Bật dần theo thứ tự rủi ro: 3 → 18 → 4 → 19/9/10 → nhập cha → bốc xếp → bán mượn → 17.

## Đợt 2 — Câu hỏi cho user

1. **12/99: legacy không hạch toán. Đưa vào đợt 2 với cấu hình RỖNG (cần E3) hay bỏ khỏi đợt 2?**
   - Khuyến nghị: đưa vào với cấu hình rỗng, đúng spec §5.
   - Kế toán tự cấu hình khi cần; Tắt và cấu hình rỗng thì không đổi gì.
2. **Loại 9 và 10 chung một mã hay tách hai mã?**
   - Khuyến nghị: CHUNG `product_export.xuat_ghep_tach`, kèm thuộc tính `LOAI_PHIEU`.
   - Lý do: bút toán giống hệt nhau. Kế toán vẫn tách được bằng điều kiện nhóm khi cần.
3. **Bán hàng mượn một mã (thuộc tính `LOAI_HD`) hay hai mã (HĐ hãng/HRM và HĐ dịch vụ)?**
   - Khuyến nghị: MỘT mã. Phiếu bán mượn là một chứng từ, nên Bật/Tắt cũng là một.
   - Nhánh doanh thu/giá vốn chia bằng điều kiện nhóm.
4. **Độ chính xác (E2): lưu 2 số lẻ như legacy, hay chuyển sang làm tròn đồng (đổi số liệu so với hiện tại)?**
   - Khuyến nghị: giữ 2 số lẻ (precision 2) cho các loại mà legacy không round.
   - Lý do: shadow khớp tuyệt đối, Bật không bị chặn `lech_no_co`. Nếu muốn làm tròn đồng thì nên làm thành một quyết định nghiệp vụ riêng, sau khi đã Bật.
5. **Loại 15/22 (xuất khuyến mại) và 6/7 (điều chuyển) không có trong spec — có thêm không?**
   - Khuyến nghị: KHÔNG thêm ở đợt 2.
   - Loại 22 (KM theo HĐ HRM) có thể làm đợt sau, theo khuôn loại 21.
   - Loại 15 (HĐ hãng) và 6/7 (không có bút toán) để ngoài.
6. **Chênh lệch ref ở bốc xếp (1311 → 1331) và ref dòng Nợ của 19/9/10: engine ghi ĐÚNG, khác legacy. Có chấp nhận không?**
   - Khuyến nghị: chấp nhận. Ref chỉ để hiển thị đối ứng, không ảnh hưởng số dư.
   - Có thể sửa luôn quirk 1311 trong legacy, nhưng làm ở vé riêng vì sẽ phá byte-identical.

## Đợt 2 — Self-review
- **Phủ spec:**
  - §5 có đủ 4, 17, 3, 19, 9/10, 18, 12, 99, bốc xếp, nhập cha, bán mượn (bảng quyết định + Task 3–8).
  - §10b: loại chứng từ riêng và khoá idempotent riêng (bốc xếp, nhập cha, bán mượn); TK động 18/19/9/10 dùng resolver (`TK_NO_PHIEU`/`TK_CO_PHIEU`), cộng E1 cho TK Có theo dòng kho.
- **Quét bước:**
  - Mọi task có Files, test đặt tên cụ thể, lệnh chạy đường dẫn cụ thể và commit với `git add` cụ thể.
  - Không task nào chạy cả suite hay ghi prod. Task 10 read-only và không commit.
- **Nhất quán kiểu:**
  - Hàm build trả mảng thuần, provider bọc thành `{vars, object}` như provider loại 21.
  - Resolver trả `?int` id TK, đúng `DynamicAccountResolver::resolve`.
  - E1 trả số hiệu TK (string) cùng đường với `resolveAccountIdentifyNumber`.
- **Review Focus:** 5 mục, mỗi mục ghim vào test của Task 1/2/5/8.
- **Tương xứng:**
  - Engine chỉ đổi E1/E2/E3, mỗi thay đổi có lý do bắt buộc.
  - Loại 17 và bán mượn được refactor vì tính toán nằm lẫn trong hàm dựng bút toán.
  - Các loại đơn giản chỉ tách hàm nhỏ.
  - FE chỉ sửa `GroupCard.vue`.

### Quyết định cho các câu hỏi mở đợt 2 (controller chốt 05/12/2026; user có thể sửa)
1. Loại 12/99: có làm, dùng cấu hình rỗng theo §5 spec. Engine thêm E3.
2. Loại 9 và 10 dùng chung một code, phân biệt bằng thuộc tính `LOAI_PHIEU`.
3. Xuất bán hàng mượn dùng một code, phân biệt bằng thuộc tính `LOAI_HD` và điều kiện của nhóm.
4. Độ chính xác giữ như code cũ, qua `value_precision` theo từng loại phiếu. Loại 21/20 vẫn là 0. Làm tròn đến đồng là quyết định nghiệp vụ, tách riêng sau khi Bật.
5. Loại 15/22 và 6/7 không nằm trong đợt 2.
6. Chấp nhận 2 khác biệt về ref đã liệt kê (19/9/10 có nhiều TK Có; ref 1311 gõ nhầm ở bốc xếp). Code cũ không sửa, việc sửa lỗi gõ 1311 làm vé riêng.

### Checkpoint — 2026-12-05 11:30 (wrap up tự động)
Vừa hoàn thành (đợt 2, SDD — mỗi task có review + fix round, nhánh `feature/posting-rule-engine-hrm`, CHƯA push, chưa có upstream; user dặn 05/12 08:43 "chưa merge, làm tiếp đủ các đợt rồi mới merge develop"):
- Task 1 snapshot legacy: hrm-api `21f78f790` + fix `531a81873` (ghim engine Tắt trong setUp, loại 17 HĐ DV thật, thêm `type4_with_supplier_contract`).
- Task 2 E1 (TK `@item.*` theo dòng lặp) + E2 (`value_precision`, migration `2026_12_06_000002`): `00691d327` + fix `7fe33da86` (isBalanced theo precision, `lineRefsItem` xét cả TK `@item.`).
- Task 3 loại 4/3/18: `703c40179` + `4dd443383` (cột `posting_lines.ref_override`, migration `2026_12_06_000004`: NULL=tự động, []=không ref, list=cố định → 4/18 khớp ref legacy) + `313891fd4` (nhãn lỗi "TK đối ứng (ghi đè)"); hrm-client `3c7ba5529` (giữ `ref_override` khi lưu màn cấu hình). Thêm cột `group_name` cho posting_doc_types (nhãn nhóm "Xuất hàng").
- Task 4 loại 19, 9/10 (chung mã, thuộc tính `LOAI_PHIEU`): `ae29d2a0d` + `ea418a4d2` (cân Nợ/Có theo `_raw_value` chưa làm tròn khi precision>0 — tránh lệch 0,01 chặn phiếu).
- Task 5 bốc xếp + nhập cha (loại chứng từ riêng, hook mới, reposter): `5b44089c2`. Review approved, không fix.
- Task 6 loại 17: `2b9c46674` + `e2f3c3236` (HTHT >1 phòng chính → engine fail-closed "HTHT nhiều phòng chính — engine chưa hỗ trợ"; Tắt vẫn ghi legacy + log lý do). Dùng 1 collection `htht_rows` để giữ thứ tự/số group như legacy.
- Task 7 xuất bán hàng mượn (1 mã, thuộc tính `LOAI_HD`): `ee8709c4d`. Group +1 khi applied + 1 item rỗng giữ chỗ trước TNCN để khớp số group legacy (ghi chú cho Task 10).
- Task 8 loại 12/99 + E3 (cả legacy & engine rỗng → không ghi log): `265ac26a2` + `cc2311235` (sửa kỳ vọng `PostingEngineTest` do khoá `_raw_value`, engine không đổi).
- Quyết định controller chốt (user chưa phản đối): 6 câu hỏi mở theo khuyến nghị (mục "Quyết định cho các câu hỏi mở đợt 2"); KHÔNG thêm khác biệt ref ngoài 2 mục đã chấp nhận (thay vào đó thêm `ref_override`); KHÔNG sửa `AccountDetail::saveAccountDetail` (dùng chung — vẫn bỏ dòng <1đ).
Đang dở:
- Task 9 FE (màn cấu hình: chọn TK động `@KEY`, TK theo dòng lặp `@item.*`, ô TK đối ứng tự động/không/chỉ định — phần đối ứng controller tự thêm ngoài plan): `hrm-client/components/finance/posting-rules/GroupCard.vue` đang sửa CHƯA commit (~220 dòng).
- Sai chữ trong plan dòng Task 8: "loại 21 phiếu 0đ không log" → thực tế "không đổi hành vi (1 shadow log matched, không dòng)" — sửa cuối đợt.
Bước tiếp theo:
- Xong Task 9 + kiểm tay trên local (run-hrm) → Task 10 shadow prod read-only cho 4/3/18/19/9_10/17/bốc xếp/nhập cha/bán mượn; ghi vào log: VAT âm bốc xếp bị chặn, `money_value_exchange` có thể lệch 1đ, item giữ chỗ bán mượn, đếm HTHT >1 phòng chính (có thì hỏi user trước khi mở rộng engine).
- Deploy về sau: `module:migrate Finance` (value_precision, ref_override, group_name) + `posting:seed-config all` (môi trường đã seed 4/18 cũ thì `--force`).
- Lưu ý repo: `ScheduleRegulationVersionRequest.php` + `RegulationConfigService.php` (hrm-api) và `RegulationConfigScreen.vue` (hrm-client) uncommitted trên nhánh này là bản trùng của việc quy chế đã push develop (khai-quy-che Task #20) — không commit vào nhánh posting.

## Kết quả đợt 2 (07/12/2026)

### Shadow trên prod `hrm_erp_gop` (read-only, Task 10)
Chạy tối đa 2.000 phiếu hoàn tất mới nhất mỗi loại. 160.961 câu lệnh, tất cả là SELECT. Cấu hình mẫu nạp vào SQLite trong bộ nhớ.

| Loại | Tổng hoàn tất | Đã chạy | Khớp | Lệch chấp nhận | Lệch ngoài DS | Mất cân | Lỗi engine |
|---|---|---|---|---|---|---|---|
| 4 | 12 | 12 | 12 | 0 | 0 | 0 | 0 |
| 3 | 5.600 | 2.000 | 2.000 | 0 | 0 | 0 | 0 |
| 18 | 244 | 244 | 244 | 0 | 0 | 0 | 0 |
| 19 | 337 | 337 | 7 | 330 (số group) | 0 | 0 | 0 |
| 9/10 | 1.000 | 1.000 | 3 | 997 (số group) | 0 | 0 | 0 |
| 17 | 1.897 | 1.897 | 1.845 | 52 (±1đ `money_value_exchange` tại x.495, mục 3) | 0 | 0 | 0 |
| Bốc xếp | 1.359 | 1.359 | 1.342 | 17 (ref 3311: 1311→1331) | 0 | 0 | 0 |
| Nhập cha | 0 | 0 | – | – | – | – | – |
| Bán mượn | 5.637 | 2.000 | 2.000 | 0 | 0 | 0 | 0 |

**Tiêu chí đạt:** 0 lệch ngoài danh sách chấp nhận, 0 mất cân.

**Số đếm phụ:**
- HTHT có > 1 phòng chính: 0, nên không phiếu loại 17 nào bị chặn.
- Bốc xếp VAT âm: 0.
- Nhập cha: prod chưa có phiếu nào, nên chưa đối chiếu được trên prod; xác nhận bằng Nhật ký đối chiếu sau deploy.

**Thống kê thêm (không phải lệch engine):** legacy hiện tại khác với `account_details` đang lưu ở 12 phiếu loại 3, 2 phiếu loại 9/10, 25 phiếu loại 17 và 69 phiếu bán mượn. Đây là dữ liệu cũ đã sửa tay hoặc do code cũ khác trước.

### Sai khác so với plan (ghi nhận khi thực thi)
1. **Engine E4 `posting_lines.ref_override`** (migration `2026_12_06_000004`), không có trong plan ban đầu. Giá trị:
   - NULL: tự `fillRefs`.
   - `[]`: không ref.
   - Danh sách: đúng các TK/`@KEY`/`@item.x` đó.

   Thêm để engine tái tạo y hệt ref legacy cho loại 4 không VAT và loại 18, vì ref còn dùng cho sổ cái và sổ đối tượng. Lỗi phân giải mang tiền tố "TK đối ứng (ghi đè): ". FE (Task 9) có ô sửa Tự động / Không đối ứng / Chỉ định.
2. **Cân Nợ/Có theo giá trị chưa làm tròn:** với precision > 0, engine so `round(Σ_raw_value, p)`. `_raw_value` không ghi DB. Lý do: chênh 0,01 do làm tròn từng dòng từng chặn phiếu mà legacy vẫn ghi.
3. **Migration `2026_12_06_000003`:** thêm `group_name` cho loại chứng từ (FE nhóm theo "Xuất hàng" …).
4. **Thiếu TK `@TK_NO_PHIEU`** (loại 18/19): lý do log là `loi_engine:`, không phải `tk_khong_ton_tai:`.
5. **Loại 17:**
   - Mọi cụm người nhận dồn vào một collection `htht_rows`, không tách một collection cho mỗi cụm, để giữ đúng số group và thứ tự legacy.
   - HTHT có > 1 phòng chính thì engine chặn (fail closed: Bật → blocked, Tắt → shadow log có lý do). Prod hiện có 0 HTHT như vậy.
6. **Bán mượn:**
   - Engine cộng +1 vào số group để khớp legacy.
   - Collection có 1 item toàn 0 "[giữ chỗ]" giữa cụm thưởng và cụm TNCN, để tái tạo bước nhảy group của legacy.

   Kế toán sửa nhóm này phải giữ mọi dòng tham chiếu `{item.*}`.
7. **Bốc xếp:**
   - VAT âm: khi Bật, engine chặn; legacy ghi bút toán lệch. Prod hiện có 0 trường hợp.
   - Phiếu nhập cha giá vốn 0 không còn ghi log sau E3.
8. **FE:** ô "Chỉ định" đối ứng để trống thì lưu thành `[]` (= Không đối ứng), có dòng gợi ý. Danh sách "TK theo dòng lặp" hiện mọi trường của item, kể cả trường không phải TK.

### Triển khai bổ sung đợt 2
- `module:migrate Finance`: gồm cả `000003` (group_name) và `000004` (ref_override).
- Môi trường nào đã seed loại 4/18 trước commit `4dd443383` thì chạy `posting:seed-config 4 --force` và `posting:seed-config 18 --force`. `--force` giữ nguyên Bật/Tắt.
- Seed thêm `ban_muon` (bán mượn). Loại 12/99 chỉ tạo loại chứng từ rỗng.

---


# Đợt 2.5 — Giao diện dễ dùng (07/12/2026) — XONG, chưa push
Spec: design.md §8b. Làm trực tiếp (không SDD), engine không đổi.
- [x] BE xem thử: `Modules/Finance/Services/Posting/PostingPreviewService.php` + 2 route trong `PostingRuleController` (preview-slips, preview) dùng nguồn `PostingRepostService::previewSource()`; test `PostingRuleApiTest` 19/19 xanh — hrm-api `a6714d504`.
- [x] FE: `components/finance/posting-rules/AmountPicker.vue` (mới), `PreviewModal.vue` (mới), `GroupCard.vue` (prop `advanced`, câu chữ nghiệp vụ, Thêm dòng Nợ/Có), `pages/finance/posting-rules/index.vue` (segmented Đơn giản/Nâng cao, nút Xem thử) — hrm-client `5d3f357bf`.
- [x] Playwright (07/12): Đơn giản hiện tên TK + chọn khoản tiền + Luôn ghi; thêm dòng Có, Cộng/Trừ khoản khác thêm/bỏ được; Nâng cao hiện ô đối ứng + công thức; nhớ chế độ qua localStorage; Xem thử PXH-34539 (Xuất mượn) = "Khớp", PXH-34580 (Xuất bán HĐ) = "Khác" (2 bảng hiện đủ, Cân Nợ/Có).
- Chưa: eslint/prettier không có trong node_modules của hrm-client → chưa chạy lint.
- [x] Sửa theo phản hồi (design §8b ý 5): 1 chế độ, Số tiền = công thức + ƒx, xoá `AmountPicker.vue`, Đối tượng có ⓘ + tên theo dòng lặp — hrm-client `740bcec2a`; HĐ xuất bán bỏ đối tượng trùng `phieu`, seed `@customer` — hrm-api `36ec2f050` (PostingSeedConfigTest 7/7, Type21ShadowTest 4/4, PostingRuleApiTest 19/19). Playwright: không còn nút chế độ, 20 ô công thức + ƒx mở được, popover ⓘ hiện, tên đối tượng đúng; DB local đổi 2 dòng `@phieu`→`@customer`.
- [x] Công thức dễ đọc (design §8b ý 6): hiển thị/gõ `[Tên khoản]` + × ÷ = ≠ và hoặc, lưu vẫn mã — hrm-client `f38b5ae1e`, hrm-api `9e930e5c6` (nhãn catalog + câu lỗi BE). Test: PostingRuleApiTest 19/19, PostingSeedConfigTest 7/7, Type21ShadowTest 4/4. Playwright: ô hiện `[Giá vốn (từng dòng)]`, ƒx chèn chip → `[Giá vốn (từng dòng)] × 2` xem trước 20, Áp dụng lưu `{item.line_total} * 2`; gõ thẳng ô `[..] − [..] ÷ 2` → `{TIEN_HANG} - {THUE_TIEN_HANG} / 2`.
- [x] Ô "Ghi cho" dễ hiểu (07/12): ⓘ giải thích ghi 1 lần vs ghi lặp từng dòng; tên danh sách lặp đổi sang "Từng mặt hàng lấy từ kho lắp ráp của HĐ (giá vốn ghi Có 155)" / "…kho hàng hoá (Có 1561)" / bán hàng mượn Có 157 / 1561; badge "Ghi lặp cho: …" — hrm-api `02c7c5fcd`, hrm-client `8aedec571`.
- [x] Danh sách lặp dùng chung (design §8b ý 7): xuất bán HĐ + bán hàng mượn chỉ còn 1 danh sách "Từng mặt hàng xuất", vẫn 2 nhóm giá vốn theo TK (155/1561, 157/1561). Bản gộp 1 nhóm `0de03eaf9` đã thay bằng bản này theo phản hồi user. Test: PostingSeedConfigTest 7/7, Type21ShadowTest 4/4, ArrangeDeliveryShadowTest 9/9, BorrowSellShadowTest 7/7, PostingRuleApiTest 19/19. Playwright: 2 nhóm giá vốn đều "Ghi lặp cho: Từng mặt hàng xuất".
- [x] Danh sách người / phòng tham gia HĐ (design §8b ý 8, 08/12): xuất bán HĐ 3 danh sách người nhận → "Từng người tham gia HĐ"; engine bỏ dòng null không tốn group (test `test_item_with_null_amount_skipped_without_consuming_group`) — api `35a564292`, client `03a117c13`. Test: PostingSeedConfigTest 7/7, Type21ShadowTest 4/4, PostingRuleApiTest 19/19, BorrowSell 7/7, ArrangeDelivery 9/9 + 12 file shadow khác xanh; Type17 1 ca đỏ do DB local có sẵn cấu hình loại 17 (môi trường). Playwright: 4 nhóm "Từng người tham gia HĐ", quỹ rủi ro "Từng phòng tham gia HĐ".
- [x] Chip gợi ý hiện đúng chữ sẽ chèn, ẩn trường id/cấp đối tượng/TK (08/12) — client `ab30a275c`.
- [x] Ô công thức hiện thẻ màu thay `[ ]` ở 3 chỗ (design §8b ý 9, 08/12), cách lưu không đổi, đã kiểm trình duyệt — client `bf1606260`.

# Đợt 3 — Phiếu nhập

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development hoặc superpowers:executing-plans, thực hiện từng task theo thứ tự. Các bước dùng checkbox `- [ ]`.

**Goal:** Đưa bút toán của Phiếu nhập hàng (`product_imports`, invoiceable `App\Model\Warehouse\ProductImport`) vào Posting Rule Engine. Phạm vi là mọi loại mà `ProductImportService::resolveAccountingService()` (:1556) hạch toán:
- 2/15 Mua trong nước (`DomesticPurchaseProductImportAccountingService`)
- 11 Mua nước ngoài mới (`ForeignPurchaseProductImportAccountingService`)
- 8/10 Nhập ghép/tách (`SplitJoinProductImportAccountingService`), gồm cả phiếu nhập ghép TỰ SINH ở `SplitJoinImportService::onDirectJoinExportFinalized` (:341)
- 4 Nhập hàng bán bị trả lại (`SaleReturnProductImportAccountingService`)
- 9 Nhập bán mượn trả lại (`BorrowSellReturnProductImportAccountingService`)
- 3/6/7/14/99 Nhập khác (`OtherProductImportAccountingService`, chỉ có chi phí bốc xếp thuê ngoài, thường rỗng)

Loại 20 (nhập cha tự động) đã xong ở đợt 2 và không đụng lại.

Mỗi loại cần:
- có provider biến
- có cấu hình mẫu cho ra bút toán y hệt luồng cũ
- cắm `PostingRuntime::choose` để chạy được Tắt (shadow) và Bật
- đăng lại được khi bị chặn

Đích: shadow trên prod khớp 100%, trừ các chênh lệch ghi tường minh ở mục "Chênh lệch chấp nhận".

**Architecture:**
- Giữ nguyên khung đợt 1–2: provider + resolver + engine + runtime + comparer.
- **Không đổi engine.** Mọi nhu cầu đều đi qua cơ chế đã có:
  - TK theo dòng: E1 `@item.account_debt`
  - TK theo phiếu: resolver `TK_CO_PHIEU` hiện có, vì nó đọc `$record->account_has` nên dùng được cho `ProductImport`
  - Đối ứng: E4 `ref_override`
  - Độ chính xác: E2 `value_precision = 2`
  - Legacy rỗng: E3
  - Fail-closed: provider ném `RuntimeException` → `loi_engine:`, khuôn loại 17
  - `contractable_*`/`billable_*` theo dòng: túi đối tượng `@<key>`/`@item`. `objectValues` merge mọi key, và `saveAccountDetail` (:157-166) ưu tiên `$ad['contractable_*']`/`$ad['billable_*']` trước `$meta`.
- Luồng cũ chỉ refactor để TÁCH hàm build thuần (không ghi DB), dùng chung cho legacy và provider. Mọi lần tách đều được khoá bằng snapshot Task 1.
- Hook: tách phần hạch toán của `handleCompleted` (:4116) thành `postAccounting(ProductImport): array [ok, err]`. `handleCompleted` vẫn throw khi `!ok` như cũ. Phiếu nhập ghép tự sinh có hook riêng, vì meta khác: không có contractable/billable.

**Tech Stack:** giống đợt 1–2.

**Spec:** `design.md` §5 (danh mục loại chứng từ) và §10b (TK động qua DynamicAccountResolver). Spec không liệt kê riêng "Nhập khác"; xem Câu hỏi 2.

## Đợt 3 — Global Constraints

- **Engine Tắt = byte-identical.** Mọi phiếu nhập ghi `account_details` y hệt trước đợt 3: số tiền (kể cả phần thập phân), ref, group, contractable/billable theo dòng, `currency_id`/`exchange_rate`, meta.
  - Mỗi lần refactor phải xanh `ProductImportPostingRegressionTest` (Task 1), `Type7BranchTransferImportTest`, `ContractAnnexDownstreamTest`.
  - Phải xanh cả các test shadow đợt 2 có đụng file chung: `ParentImportShadowTest`, `PostingRepostTest`.
- **KHÔNG sửa `AccountDetail::saveAccountDetail` / `createDataSaveDept`**, vì dùng chung toàn hệ thống. Vẫn bỏ dòng `intval(value) <= 0`.
- **Bị chặn không rollback nghiệp vụ.** Bật + blocked → `postAccounting` trả `[true, '']`, không ghi dòng nào và ghi log blocked. `handleCompleted` và luồng ghép tự sinh KHÔNG throw, để phiếu vẫn hoàn thành, tồn kho vẫn cộng, và YC nguồn vẫn đóng.
- **Seed không bao giờ đổi Bật/Tắt.** `posting:seed-config` không đổi `engine_enabled`; `--force` chỉ ghi đè cấu hình.
- **Đổi hàm dùng chung phải hỏi trước.** Mọi chỗ như vậy có tên trong "Câu hỏi" (3, 4, 5, 10). Không task nào chạm hàm dùng chung trước khi câu hỏi tương ứng có quyết định.
- **phpunit:**
  - Không chạy 2 process song song.
  - Chỉ chạy một đường dẫn test cụ thể, đặt trong nháy, ví dụ `vendor/bin/phpunit 'Modules/Finance/Tests/Feature/Posting/ImportDomesticShadowTest.php'`.
  - KHÔNG BAO GIỜ chạy cả suite.
- **DB:**
  - Chỉ dùng local `erp_hrm_check`.
  - Prod `hrm_erp_gop` chỉ được đọc qua script shadow read-only (Task 9).
  - Không lấy mật khẩu từ Sequel Ace/Keychain.
- **Git:**
  - `git add` đúng đường dẫn.
  - KHÔNG BAO GIỜ commit `hrm-api/Modules/MasterData/Http/Requests/ScheduleRegulationVersionRequest.php`, `hrm-api/Modules/MasterData/Services/RegulationConfigService.php`, `hrm-client/components/regulation-config/RegulationConfigScreen.vue`.
  - Trailer `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
  - KHÔNG push. Nhánh `feature/posting-rule-engine-hrm`.
- **Migration:** đợt 3 không cần migration. Nếu Câu hỏi 6 chốt E5 thì mới thêm migration MỚI ở module Finance.
- **Nơi đặt file:** file tạm và script shadow đặt ở scratchpad của session.
- **Không viết lại công thức nghiệp vụ trong provider.** Provider chỉ gọi hàm build tách ra từ luồng cũ.

## Đợt 3 — Thay đổi engine

**Không có.** Các chỗ tưởng phải đổi đã được xử lý như sau:

| Nhu cầu | Cách xử lý không đổi engine |
|---|---|
| Bước 5 của `buildLine` (:443-450) chép `exchange_rate` của record vào dòng engine. `product_imports` CÓ cột `exchange_rate` (loại 11 = tỉ giá YCNH, loại khác = 1), còn legacy không bao giờ set → dòng lưu `exchange_rate = 1`. Bật loại 11 sẽ ghi tỉ giá ≠ 1 lên dòng có tiền VNĐ. | Hook phiếu nhập gỡ khoá `currency_id`/`exchange_rate` khỏi các dòng engine trước khi lưu, bằng helper riêng `ProductImportService::stripCurrencyKeys(array): array`. Không đụng `PostingEngine`. Xem Câu hỏi 5. |
| `contractable` = phiếu nhập kho trên 3 dòng bốc xếp thuê ngoài; `billable` = PXH/BorrowSell trên dòng Nợ 1311 giảm trừ | Túi đối tượng: `@kho_nhap` → `{contractable_id, contractable_type}`; `@khach_hd_ban_ra` → `{customer_id, billable_id, billable_type}`; item bốc xếp → `{supplier_id, contractable_id, contractable_type}`. |
| Một nhóm legacy gồm N dòng hàng cộng các dòng tổng (giá vốn, phân bổ nội địa, kết chuyển 1561/1541) | Nhóm lặp dạng shared-group: có ít nhất 1 dòng không tham chiếu item, nên cả collection nằm trong 1 group. |
| Mỗi dòng chi phí / người nhận / sản phẩm là 1 group | Nhóm lặp per-item, mỗi item là 1 group. Item toàn 0 vẫn chiếm số group (đã kiểm ở đợt 2, bán mượn). |
| Chi phí nội địa của 4/9: mỗi NCC 1 group gồm N dòng 1562 cộng 1331 cộng 3311 (lặp lồng 2 tầng) | ≤ 1 NCC: shared-group, khớp tuyệt đối. > 1 NCC: provider ném `RuntimeException('Chi phí nội địa nhiều NCC — engine chưa hỗ trợ')` → fail-closed giống HTHT nhiều phòng chính của loại 17. Task 9 đếm trên prod. Câu hỏi 6 dự phòng E5. |

**E5 (dự phòng, CHƯA làm, chỉ làm nếu Câu hỏi 6 chốt):** `PostingEngine` nhóm per-item: item có `vars._group_key` trùng item liền trước thì dùng chung số group. Cần thêm một nhánh trong vòng lặp nhóm; không cần migration.

## Đợt 3 — Review Focus

1. **Byte-identical khi Tắt cho mọi service đã refactor**, gồm 6 service cộng base `ProductImportAccountingService` dùng chung cho 4/9/khác. Ghim bằng `ProductImportPostingRegressionTest`: toàn bộ snapshot Task 1, chạy lại cuối mỗi task.
2. **Bị chặn không rollback nghiệp vụ, kể cả 2 nơi đang throw.** `handleCompleted` và `onDirectJoinExportFinalized` hiện throw `ValidationException` khi `!ok`. Bật + blocked phải hoàn thành phiếu mà không có bút toán. Test ghim:
   - `ImportOtherShadowTest::test_blocked_does_not_rollback_completion`: tồn kho cộng, YC nguồn đóng, có log blocked
   - `ImportSplitJoinShadowTest::test_auto_join_blocked_still_finishes_join_request`: phiếu ghép → 10
3. **Bật loại 11 không đổi `exchange_rate`** (gỡ khoá tỉ giá). Comparer KHÔNG so cột này nên phải có test riêng: `ImportForeignShadowTest::test_enabled_exchange_rate_stays_1_like_legacy` (rate YCNH = 25.000).
4. **Contractable/billable theo dòng giữ nguyên khi Bật.** Comparer bỏ qua các cột này nên phải ghim riêng:
   - `ImportOtherShadowTest::test_enabled_pickup_lines_keep_warehouse_import_contractable`
   - `ImportSaleReturnShadowTest::test_enabled_deduction_1311_keeps_product_export_billable`
   - `ImportBorrowSellReturnShadowTest::test_enabled_deduction_1311_keeps_borrow_sell_billable`
5. **Thứ tự và quirk dừng sớm của cụm người nhận.** Thiếu trưởng phòng thì cụm hoa hồng `return` và bỏ mọi phòng sau. Build thuần phải tái tạo y hệt, không fail-closed. Test ghim: `ImportSaleReturnShadowTest::test_enabled_identical_when_second_department_has_no_lead`.
6. **Đăng lại không chạy lại nghiệp vụ hoàn thành.** Reposter gọi `postAccounting` thay vì `handleCompleted`, để không cộng tồn kho hay đóng YC lần 2. Test ghim:
   - `ProductImportRepostTest::test_repost_does_not_touch_stock_or_source_request`
   - `test_repost_auto_join_uses_auto_meta`

## Đợt 3 — Bảng quyết định theo loại chứng từ

Ghi chung cho mọi loại:
- **Precision:** 2, vì legacy không round. Riêng cụm người nhận đã `round()` trong build nên precision 2 vẫn giữ nguyên.
- **Hook:** `ProductImportService::postAccounting` qua hằng `DOC_CODE_BY_TYPE` (type → mã). Loại 1/5/12/13/16 không có mã và vẫn ném `ValidationException` như cũ.
- **Log:** `invoiceable_type = AccountDetail::INVOICEABLE_PRODUCT_IMPORT`. Loại 20 (`ContractProductImport`) cùng bảng `product_imports` nên id không trùng; mã chứng từ cũng khác.
- **Đối tượng dùng chung:**

| Khoá | Nội dung |
|---|---|
| `nguoi_lap_hd` | `{employee_id: contract.created_by}` |
| `khach_hd` | `{customer_id: contract.customer_id}` |
| `khach_hd_ban_ra` | `{customer_id, billable_id, billable_type}` |
| `ncc_phieu` | `{supplier_id: resolveSupplierId()}` |
| `ncc_noi_dia` | `{supplier_id}` của NCC nội địa duy nhất |
| `kho_nhap` | `{contractable_id: warehouse_import_id, contractable_type: CONTRACTABLE_WAREHOUSE_IMPORT}` |
| `chung_tu` | `{work_id: $obj->work_id}` |

- **Vụ việc:** `WORK_*` (6/12/13/14/16/17) đi qua `job_code` của dòng. Seed tra `works.code` theo id lúc seed (khuôn loại 17).
- **Đăng lại:** 1 reposter cho mỗi mã, cùng shape `{invoiceable_type, find, post, code, belongs, repostable_ids, blocker, has_main}`.
  - `belongs`: `DOC_CODE_BY_TYPE[type] === code`.
  - `repostable_ids` / `blocker`: `status == DA_HOAN_THANH`.
  - `has_main`: có dòng `invoiceable_type = PRODUCT_IMPORT` và `invoiceable_id = id`.
  - `post`: `ProductImportService::postAccounting`; với phiếu ghép tự sinh thì `SplitJoinImportService::postAutoJoinImportAccounting`.

### Mua trong nước — loại 2, 15
- **Mã:** `product_import.mua_trong_nuoc` (2 và 15 dùng chung). Thuộc tính `LOAI_PHIEU` {2: Mua trong nước, 15: Mua trong nước tự do}.
- **Nguồn:** tách từ `DomesticPurchaseProductImportAccountingService::build`:
  ```
  public function purchaseData(ProductImport $obj): array{
    supplier_id, goods_before, goods_vat,
    has_contract_cost, contract_before, contract_vat,
    inland_rows: [{supplier_id, before, vat}],
    products: [{product_id, total}]
  }
  ```
  `inland_rows` chỉ gồm dòng có NCC. Không round. `build()` dựng lại từ đây.
- **Biến:**

| Biến | Giá trị |
|---|---|
| `TIEN_HANG` | goods_before |
| `THUE_HANG` | goods_vat |
| `CO_CP_HD_MUA` | 0/1 |
| `CP_HD_MUA` | contract_before |
| `THUE_CP_HD_MUA` | contract_vat |
| `GIA_TRI_NHAP` | Σ products.total |

- **Collection:** `inland_rows` `{before, vat, supplier_id}` (object `{supplier_id}`); `products` `{product_id, total}`.
- **Cấu hình mẫu**, 4 nhóm theo thứ tự legacy:
  1. Không lặp: Nợ 1541 `{TIEN_HANG}`; Nợ 1331 `{THUE_HANG}`; Có 3311 `{TIEN_HANG}+{THUE_HANG}` obj `@ncc_phieu`, `ref_override [1541,1331]` (legacy giữ 1331 trong ref kể cả khi VAT 0).
  2. Điều kiện `CO_CP_HD_MUA == 1`: như nhóm 1 với `CP_HD_MUA`/`THUE_CP_HD_MUA`, obj `@ncc_phieu`.
  3. Per-item `inland_rows`: Nợ 1541 `{item.before}`; Nợ 1331 `{item.vat}`; Có 3311 `{item.before}+{item.vat}` obj `@item`, `ref_override [1541,1331]`.
  4. Shared `products`: Nợ 1561 `{item.total}` obj `@item`; Có 1541 `{GIA_TRI_NHAP}`.

### Mua nước ngoài mới — loại 11
- **Mã:** `product_import.mua_nuoc_ngoai`.
- **Nguồn:** tách `public function foreignPickUpRows(ProductImport $obj): array` → `[{supplier_id, before, vat, value}]`. Mỗi dòng `import_costs` type 5 cho ra 1 phần tử, ĐỦ số dòng. Dòng bị bỏ (`rent_type == 1`) có giá trị 0, để giữ bước nhảy group của legacy. Giá vốn từ `products[].total`.
- **Biến:** `GIA_TRI_NHAP`, `BOC_XEP_THUE_NGOAI` (0/1 = arrange `rent_type == 2`).
- **Đối tượng:** `kho_nhap` trả `[]` khi KHÔNG có arrange (legacy nhánh không có arrange thì không gắn contractable).
- **Cấu hình mẫu:**
  1. Per-item `pick_up_rows`: Nợ 1541 `{item.before}` obj `@kho_nhap`; Nợ 1331 `{item.vat}` obj `@kho_nhap`; Có 3311 `{item.value}` obj `@item` (item object = `{supplier_id}` + contractable khi thuê ngoài), `ref_override [1541,1331]`.
  2. Shared `products`: Nợ 1561 / Có 1541 như loại 2.
- **Tỉ giá:** hook gỡ `exchange_rate`, xem phần "Thay đổi engine".
- **Mất cân:** nếu `value ≠ before + vat`, legacy ghi lệch. Khi Bật, engine chặn `lech_no_co` (khuôn VAT âm của bốc xếp đợt 2). Task 9 đếm.

### Nhập ghép / Nhập tách — loại 8, 10
- **Mã:** `product_import.nhap_ghep_tach` (dùng chung, thuộc tính `LOAI_PHIEU` 8/10).
- **Nguồn:** tách `public function splitJoinLines(ProductImport $obj): array` → `[{product_id, account_debt, total}]` từ `SplitJoinProductImportAccountingService::build`.
  - Hàm GIỮ NGUYÊN 2 `ValidationException`: thiếu `account_has`, hoặc dòng thiếu `account_debt`.
  - Legacy gọi build trước `choose`, nên lỗi nhập liệu vẫn chặn như cũ ở cả Tắt và Bật.
- **Biến:** `TIEN_HANG` = Σtotal.
- **Collection:** `acc_rows` `{product_id, account_debt, total}` (object `{product_id}`).
- **Đối tượng:** `chung_tu` → `{work_id}`.
- **TK động:** `dynamicAccounts() = ['TK_CO_PHIEU']` (resolver sẵn có, đọc `account_has`). E1 `@item.account_debt`.
- **Cấu hình mẫu**, 1 nhóm shared `acc_rows`:
  - Nợ `@item.account_debt` `{item.total}` obj `@item` (ref tự động = `[account_has]`, khớp legacy)
  - Có `@TK_CO_PHIEU` `{TIEN_HANG}` obj `@chung_tu`
- **Hai nơi gọi:**
  - `postAccounting` (phiếu lập tay, meta đầy đủ)
  - `SplitJoinImportService::postAutoJoinImportAccounting(ProductImport $import): array [ok, err]`, tách từ `onDirectJoinExportFinalized` :415-429. Meta giữ nguyên (không contractable). Caller vẫn throw khi `!ok`.
  - Dấu nhận biết phiếu tự sinh: `join_export_request_id` NOT NULL và `warehouse_import_id` NULL. Task 5 bước 1 xác minh.

### Nhập khác — loại 3, 6, 7, 14, 99
- **Mã:** `product_import.nhap_khac` (dùng chung, thuộc tính `LOAI_PHIEU`).
- **Nguồn:** tách ở base `public function pickUpRows(ProductImport $obj): array` → `[{supplier_id, before, vat, value}]`. Mỗi dòng type 5 cho ra 1 phần tử; dòng có giá trị 0 khi không thuê ngoài (legacy `group += 1` rồi `continue`). `arrangePickUpAccounting` dựng lại từ đây.
- **Biến:** `BOC_XEP_THUE_NGOAI`.
- **Cấu hình mẫu:** 1 nhóm per-item `pick_up_rows`, giống nhóm 1 của loại 11, nhưng `@kho_nhap` luôn mang contractable vì chỉ thuê ngoài mới có giá trị.
- **E3:** legacy rỗng và engine rỗng → không ghi log. `postAccounting` gọi `choose` trước khi lưu, kể cả khi legacy rỗng.

### Nhập hàng bán bị trả lại — loại 4
- **Mã:** `product_import.nhap_tra_hang_ban`.
- **Nguồn (refactor lớn nhất):**
  - Base `ProductImportAccountingService` tách 3 hàm thuần, và các hàm cụm legacy (`bonusContractAccounting`, `vatExtraCostAccounting`, `monthlyAndQuarterlyCommissionAccounting`, `riskFundAccounting`, `costAccounting`, `inlandCostAccounting`) dựng lại từ đó. Chữ ký protected giữ nguyên:
    - `public function recipientRows(float $pctWithoutDelivery, float $pctWithoutCost, SupportAccounting $sa, Contract $contract): array` — mỗi phần tử = 1 group legacy `{kind: bonus|tncn|month|quarter|risk, amount, employee_id, employee_department_id, obj_key, obj_id}`, theo đúng thứ tự: thưởng → TNCN → hoa hồng (từng phòng: tháng/quý NV → trưởng BP → trưởng phòng) → quỹ rủi ro. Giữ dedup trưởng BP, quirk `rootDeptId` và các `return` sớm.
    - `public function costLines(ProductImport $obj): array` → `[{product_id, total}]` (supplier_price × qty).
    - `public function inlandData(ProductImport $obj): array{suppliers: [{supplier_id, before, vat, allocations: [{product_id, allocation}]}], transfers: [{product_id, inland_allocation}]}` — giữ nguyên phép so `==` giữa rateAllocate và rateAllocatePrice.
  - Service loại 4 tách `public function returnData(ProductImport $obj): array{has_contract, settled, not_paying_bill, has_support, values, contract{created_by, customer_id}, billable_id, pct_without_delivery, pct_without_cost}`.
- **Thuộc tính / biến:**
  - Thuộc tính (0/1): `CO_HD`, `DA_QUYET_TOAN`, `KHONG_XUAT_HD`, `CO_HTHT`, `SO_NCC_NOI_DIA`.
  - Biến:

| Biến | Giá trị |
|---|---|
| `DT_TRA` | sum_amount_after_extra |
| `THUE_DT_TRA` | sum_amount_after_extra_vat |
| `TONG_DT_TRA` | sum_amount_after_extra_after_vat |
| `GIAM_TRU`, `THUE_GIAM_TRU` | computeSaleInvoice |
| `GIA_MUA_QT`, `THUE_GIA_MUA_QT`, `TONG_GIA_MUA_QT` | sum_amount_price_buy* |
| `GIA_VON` | Σ costLines |
| `ND_TRUOC_THUE`, `ND_THUE` | NCC nội địa duy nhất |

- **Collection:** `products` `{product_id, total, inland_allocation}`; `inland_products` `{product_id, allocation}`; `htht_rows` (khuôn loại 17: field `bonus`, `tncn`, `month`, `quarter`, `risk` — mỗi item chỉ 1 field ≠ 0; object = `{employee_id, employee_department_id}` hoặc `{obj_*}`); `pick_up_rows` (như nhập khác).
- **Fail-closed:** `SO_NCC_NOI_DIA > 1` → provider ném `RuntimeException`.
- **Cấu hình mẫu** (sort_order trùng thứ tự legacy của cả 3 nhánh):

| # | Nhóm (điều kiện) | Dòng |
|---|---|---|
| 1 | DT trả lại, có HĐ (`CO_HD and not DA_QUYET_TOAN and not KHONG_XUAT_HD`) | Nợ 5212 `{DT_TRA}` `@nguoi_lap_hd` job 17; Nợ 33311 `{THUE_DT_TRA}`; Có 1311 `{TONG_DT_TRA}` `@khach_hd` ref `[5212,33311]` |
| 2 | DT trả lại, không xuất HĐ (`... and KHONG_XUAT_HD`) | Nợ 5212 `{DT_TRA}` `@nguoi_lap_hd` job 17; Có 1311 `{DT_TRA}` `@khach_hd` |
| 3 | Giảm trừ, có HĐ | Nợ 1311 `{GIAM_TRU}+{THUE_GIAM_TRU}` `@khach_hd_ban_ra` ref `[5211,33311]`; Có 5213 `{GIAM_TRU}` `@nguoi_lap_hd` job 16; Có 33311 `{THUE_GIAM_TRU}` |
| 4 | Giảm trừ, không xuất HĐ | Nợ 1311 `{GIAM_TRU}` `@khach_hd_ban_ra` ref `[5211]`; Có 5213 `{GIAM_TRU}` `@nguoi_lap_hd` job 16 |
| 5 | Đã quyết toán, có HĐ (`CO_HD and DA_QUYET_TOAN and not KHONG_XUAT_HD`) | Nợ 5212 `{GIA_MUA_QT}` `@nguoi_lap_hd`; Nợ 33311 `{THUE_GIA_MUA_QT}`; Có 1311 `{TONG_GIA_MUA_QT}` `@khach_hd` ref `[5212,33311]` |
| 6 | Đã quyết toán, không xuất HĐ | Nợ 5212 / Có 1311 `{GIA_MUA_QT}` |
| 7 | Giá vốn (luôn), shared `products` | Nợ 1561 `{item.total}` `@item`; Có 632 `{GIA_VON}` |
| 8 | Người nhận (`CO_HD and not DA_QUYET_TOAN and CO_HTHT`), per-item `htht_rows` | Nợ 35241 `{item.bonus}` `@item` job 12 / Có 5211 `{item.bonus}` `@nguoi_lap_hd`; Nợ 3335 `{item.tncn}` `@item` job 12 / Có 35241 `{item.tncn}` `@item` job 12; Nợ 35241 `{item.month}` `@item` job 13 / Có 6411 `{item.month}`; Nợ 35241 `{item.quarter}` `@item` job 14 / Có 6411; Nợ 35241 `{item.risk}` `@item` job 6 / Có 6411 |
| 9 | Phân bổ nội địa (luôn), shared `inland_products` | Nợ 1562 `{item.allocation}` `@item`; Nợ 1331 `{ND_THUE}`; Có 3311 `{ND_TRUOC_THUE}+{ND_THUE}` `@ncc_noi_dia` ref `[1562,1331]` |
| 10 | Kết chuyển nội địa (luôn), per-item `products` | Nợ 1561 `{item.inland_allocation}` `@item`; Có 1562 `{item.inland_allocation}` `@item` ref `[1562]` (quirk legacy) |
| 11 | Bốc xếp (`not CO_HD`), per-item `pick_up_rows` | như nhập khác |

  Ghi chú cho bảng:
  - Các "ref" trong bảng là `ref_override`; dòng không ghi ref là ref tự động.
  - Hàng (2) khác hàng (1) ở chỗ không có dòng 33311 và Có 1311 dùng ref tự động.
  - Cụm người nhận có thể ra số âm, khi `sum_amount_after_extra < saleInvoice`. Legacy và engine cùng sinh dòng âm, và `saveAccountDetail` bỏ cả hai, nên vẫn khớp.

### Nhập bán mượn trả lại — loại 9
- **Mã:** `product_import.nhap_ban_muon_tra_lai`. Provider là subclass của provider loại 4 (khuôn `AccWarehouseSplitMergeExportProvider`).
- **Nguồn:** `returnData` (kế thừa) + `costLines` + `inlandData` + `recipientRows`. `billable_id` = `resolveBorrowSellId`, `billable_type` = BORROW_SELL.
- **Khác loại 4:**
  - Giảm trừ luôn đủ 3 dòng: legacy 9 không có nhánh `not_paying_bill` ở giảm trừ; ở doanh thu thì có.
  - Đã quyết toán: Nợ 5212 KHÔNG có `@nguoi_lap_hd`, và luôn 3 dòng.
  - Giá vốn chia 2 nhóm:
    - (7a) shared `products`: Nợ 157 `{item.total}` `@item` / Có 632 `{GIA_VON}`
    - (7b) per-item `products`: Nợ 1561 `{item.total}` `@item` / Có 157 `{item.total}` `@item`. Legacy `group += 1` sau mỗi sản phẩm nên có bước nhảy group; comparer bỏ qua group.
  - Thứ tự legacy: doanh thu/giảm trừ hoặc quyết toán → giá vốn → người nhận → nội địa. Nhánh không HĐ: giá vốn (157) → nội địa → bốc xếp.

### Chênh lệch chấp nhận (ghi vào nhật ký Task 9, không tính là lệch)
1. **Số group:**
   - Bước nhảy group ở loại 9 (7b), loại 11 (dòng bốc xếp bị bỏ) và nhóm có điều kiện sai.
   - Engine đánh số liên tục từ 1.
   - Comparer bỏ qua `group`.
2. **Ref dòng Có của nhập ghép/tách:** legacy ghi chuỗi `implode(',', TK Nợ)`. Khi có > 1 TK Nợ, `saveAccountDetail` không tìm thấy TK và bỏ ref; engine ghi đủ danh sách. Đây là cùng loại với mục 1 của đợt 2.
3. **`work_id` dòng Có của nhập ghép/tách khi phiếu không có vụ việc:** legacy truyền `''`, engine bỏ khoá (NULL). Task 1 ghim giá trị legacy thực sự được lưu.
4. **Làm tròn:** dung sai ±1đ. Với precision 2 kỳ vọng lệch 0; `money_value_exchange` có thể lệch 1đ tại x.495 (mục 3 đợt 2).
5. **Bị chặn có chủ đích, không tính là lệch; Task 9 đếm riêng:**
   - Nội địa > 1 NCC → fail-closed.
   - Bốc xếp `value ≠ before + vat` → `lech_no_co`.

## Đợt 3 — File Structure

**hrm-api (tạo mới)**
- `Modules/Finance/Services/Posting/Providers/`:
  - `ProductImportOtherProvider.php` (3/6/7/14/99)
  - `ProductImportDomesticProvider.php` (2/15)
  - `ProductImportForeignProvider.php` (11)
  - `ProductImportSplitJoinProvider.php` (8/10)
  - `ProductImportSaleReturnProvider.php` (4)
  - `ProductImportBorrowSellReturnProvider.php` (9, subclass)
- Test:
  - `Modules/Finance/Tests/Feature/ProductImportPostingRegressionTest.php` (Task 1)
  - `Modules/Finance/Tests/Feature/Posting/`: `ImportOtherShadowTest.php`, `ImportDomesticShadowTest.php`, `ImportForeignShadowTest.php`, `ImportSplitJoinShadowTest.php`, `ImportSaleReturnShadowTest.php`, `ImportBorrowSellReturnShadowTest.php`, `ProductImportRepostTest.php`

**hrm-api (sửa)**
- `Modules/Finance/Services/ProductImportService.php`: `DOC_CODE_BY_TYPE`, `postAccounting` (tách từ `handleCompleted`), `stripCurrencyKeys`
- `Modules/Finance/Services/SplitJoinImportService.php`: `postAutoJoinImportAccounting`
- `Modules/Finance/Services/ProductImportAccountingService.php` (base): `recipientRows`, `costLines`, `inlandData`, `pickUpRows`
- 6 service con: `purchaseData`, `foreignPickUpRows`, `splitJoinLines`, `returnData` (4 và 9)
- `Modules/Finance/Services/Posting/PostingRepostService.php`: 6 reposter
- `Modules/Finance/Console/PostingSeedConfig.php`: thêm khoá `nhap_khac|nhap_2_15|nhap_11|nhap_8_10|nhap_4|nhap_9`, nhóm "Nhập hàng", precision 2
- `Modules/Finance/Providers/FinanceServiceProvider.php`: đăng ký 6 provider (mã dùng chung đăng ký 1 lần)

**hrm-client:** không sửa. Màn cấu hình đã gom theo `group_name` và đã hỗ trợ `@KEY`, `@item.*`, `ref_override` (Task 9 đợt 2). Task 8 chỉ kiểm tay.

## Đợt 3 — Tasks (theo thứ tự rủi ro)

### Task 1: Khoá hành vi legacy bằng snapshot trước khi refactor

**Files:** `Modules/Finance/Tests/Feature/ProductImportPostingRegressionTest.php` (mới)

- [x] **Step 1:** Trong `setUp`, ghim engine Tắt (khuôn đợt 2). Mỗi test dựng fixture trên DB local, đi đúng đường thật (`ProductImportService::store` với status hoàn thành, hoặc `onDirectJoinExportFinalized`), rồi so mảng `account_details` đã chuẩn hoá với snapshot cứng. Mảng chuẩn hoá gồm: number, type, value tới 2 số lẻ, ref, group, mọi id đối tượng, `contractable_*`, `billable_*`, `currency_id`, `exchange_rate`, `work_id`. Các test:
  - `test_type2_tat_snapshot`: 2 SP, VAT 10% và 0%, giá lẻ; 1 dòng CP HĐ mua; 2 dòng nội địa, 1 dòng không NCC
  - `test_type15_tat_snapshot`
  - `test_type11_tat_snapshot_outsource`, `test_type11_tat_snapshot_company_rent`, `test_type11_tat_snapshot_no_arrange`: tỉ giá YCNH 25.000 → dòng lưu `exchange_rate = 1`
  - `test_type8_manual_tat_snapshot`: 2 dòng kho kế toán, 2 `account_debt` khác nhau
  - `test_type10_manual_tat_snapshot`
  - `test_type8_auto_join_tat_snapshot`
  - `test_type8_auto_join_empty_work_snapshot`: ghim giá trị `work_id` thực sự được lưu
  - `test_type99_outsource_pickup_snapshot`, `test_type3_no_arrange_writes_nothing`
  - `test_type4_no_contract_snapshot`, `test_type4_not_settled_support_snapshot`: 2 phòng, phòng 2 thiếu trưởng phòng; quỹ rủi ro theo Part
  - `test_type4_not_paying_bill_snapshot`, `test_type4_settled_snapshot`, `test_type4_inland_one_supplier_snapshot`
  - `test_type9_not_settled_support_snapshot`, `test_type9_settled_snapshot`, `test_type9_no_contract_snapshot`
- [x] **Step 2:** Chạy trên code HIỆN TẠI, kỳ vọng xanh: `vendor/bin/phpunit 'Modules/Finance/Tests/Feature/ProductImportPostingRegressionTest.php'`.
- [x] **Step 3:** Commit (chỉ file test): `test(posting): snapshot legacy phiếu nhập trước refactor đợt 3`.

### Task 2: Hook phiếu nhập + reposter + loại Nhập khác (3/6/7/14/99)

Dựng khung với loại ít rủi ro nhất trước: legacy thường rỗng và chỉ dùng `arrangePickUpAccounting`.

**Files:**
- `ProductImportService.php`
- `ProductImportAccountingService.php` (`pickUpRows`)
- `ProductImportOtherProvider.php`
- `PostingRepostService.php`, `PostingSeedConfig.php`, `FinanceServiceProvider.php`
- `ImportOtherShadowTest.php`, `ProductImportRepostTest.php`

**Interfaces:**
- `const DOC_CODE_BY_TYPE = [3 => 'product_import.nhap_khac', 6 => …, 7 => …, 14 => …, 99 => …]`. Các task sau bổ sung các loại khác.
- `public function postAccounting(ProductImport $obj): array` — `[bool ok, string err]`. Gồm `resolveAccountingService` → `build` → `choose` (nếu có mã) → `stripCurrencyKeys` nếu applied → `saveAccountDetail` (meta y hệt) → `writeLog`.
- `private static function stripCurrencyKeys(array $accounts): array`
- `PostingSeedConfig` signature thêm `nhap_khac|nhap_2_15|nhap_11|nhap_8_10|nhap_4|nhap_9`; `META_BY_DOC` = `[GROUP_NHAP_HANG, 2]`; `NAME_BY_DOC` đặt tên tiếng Việt.

- [x] **Step 1 (test đỏ):** `ImportOtherShadowTest`:
  - `test_shadow_tat_logs_match_and_legacy_written`
  - `test_enabled_writes_engine_identical_to_legacy`: so cả ref, contractable, group
  - `test_enabled_pickup_lines_keep_warehouse_import_contractable`
  - `test_empty_legacy_and_config_no_log`: E3
  - `test_blocked_does_not_rollback_completion`: cấu hình hỏng TK → Bật → phiếu vẫn `DA_HOAN_THANH`, tồn kho cộng, YCNH đóng, 0 dòng `account_details`, 1 log blocked
  - `test_seed_config_creates_precision_2_and_off`
- [x] **Step 2 (test đỏ):** `ProductImportRepostTest`:
  - `test_repost_blocked_slip_posts_once`
  - `test_repost_skips_when_entries_exist`
  - `test_repost_does_not_touch_stock_or_source_request`
  - `test_repost_rejects_wrong_type`
- [x] **Step 3:** Tách `postAccounting` (không có `DOC_CODE_BY_TYPE` → hành vi y hệt), rồi chạy Task 1 (xanh). Tách `pickUpRows`, chạy lại Task 1.
- [x] **Step 4:** Viết provider, cấu hình mẫu, reposter; chạy test Step 1–2, sau đó `Type7BranchTransferImportTest.php`, `ContractAnnexDownstreamTest.php`, `ParentImportShadowTest.php`, `PostingRepostTest.php`.
- [x] **Step 5:** Commit: `feat(posting): hook phiếu nhập + engine cho nhập khác (3/6/7/14/99)`.

### Task 3: Mua trong nước (2/15)

**Files:** `DomesticPurchaseProductImportAccountingService.php` (`purchaseData`), `ProductImportDomesticProvider.php`, `ProductImportService.php` (`DOC_CODE_BY_TYPE` thêm 2/15), seed, `ImportDomesticShadowTest.php`

- [x] **Step 1 (test):**
  - `test_shadow_tat_match`
  - `test_enabled_identical_incl_ref_1331_when_vat_zero`
  - `test_inland_row_without_supplier_skipped`
  - `test_type15_same_code_attribute_loai_phieu`
- [x] **Step 2:** Tách `purchaseData`, chạy Task 1. Viết provider và cấu hình mẫu; chạy test Step 1.
- [x] **Step 3:** Commit: `feat(posting): engine cho phiếu nhập mua trong nước (2/15)`.

### Task 4: Mua nước ngoài mới (11)

**Files:** `ForeignPurchaseProductImportAccountingService.php` (`foreignPickUpRows`), `ProductImportForeignProvider.php`, `DOC_CODE_BY_TYPE` thêm 11, seed, `ImportForeignShadowTest.php`

- [x] **Step 1 (test):**
  - `test_enabled_identical_outsource_company_no_arrange`: 3 case
  - `test_enabled_exchange_rate_stays_1_like_legacy`
  - `test_pickup_value_mismatch_blocks_when_enabled`: `value ≠ before + vat` → `lech_no_co`, phiếu vẫn hoàn thành
- [x] **Step 2:** Tách hàm, chạy Task 1; viết provider và cấu hình; chạy test Step 1.
- [x] **Step 3:** Commit: `feat(posting): engine cho phiếu nhập mua nước ngoài (11)`.

### Task 5: Nhập ghép / tách (8/10) — E1 + nơi gọi thứ hai

**Files:**
- `SplitJoinProductImportAccountingService.php` (`splitJoinLines`)
- `SplitJoinImportService.php` (`postAutoJoinImportAccounting`)
- `ProductImportSplitJoinProvider.php`
- `ProductImportService.php`: thêm 8/10
- `PostingRepostService.php`: nhánh post cho phiếu tự sinh
- seed, `ImportSplitJoinShadowTest.php`

- [x] **Step 1:** Xác minh dấu nhận biết phiếu ghép tự sinh. Đọc `fillHeader`: phiếu lập tay từ PNK ghép có copy `join_export_request_id` không? Chốt điều kiện vào `post` của reposter và ghi vào docblock.
- [x] **Step 2 (test):**
  - `test_manual_enabled_identical_except_credit_ref`
  - `test_auto_join_enabled_identical_meta_no_contractable`
  - `test_auto_join_blocked_still_finishes_join_request`
  - `test_missing_account_has_still_throws_validation`: Tắt và Bật như nhau
  - `test_unknown_account_debt_blocks_when_enabled`: `tk_khong_ton_tai:`, không rollback
  - `test_repost_auto_join_uses_auto_meta`
- [x] **Step 3:** Tách 2 hàm, chạy Task 1 (gồm 2 snapshot tự sinh). Viết provider và cấu hình; chạy test Step 2, sau đó `PostingEngineItemAccountTest.php`.
- [x] **Step 4:** Commit: `feat(posting): engine cho phiếu nhập ghép/tách (8/10), gồm phiếu ghép tự sinh`.

### Task 6: Tách hàm thuần ở base dùng chung (chỉ refactor, chưa provider)

Chỉ làm sau khi Câu hỏi 3 có quyết định. Đây là rủi ro cao nhất về byte-identical, vì base dùng chung cho 4, 9 và nhập khác.

**Files:** `ProductImportAccountingService.php`, `SaleReturnProductImportAccountingService.php`, `BorrowSellReturnProductImportAccountingService.php` (`returnData`)

**Interfaces:** `recipientRows`, `costLines`, `inlandData`, `returnData` như bảng quyết định. Các hàm cụm protected giữ chữ ký, chỉ đổi thân thành "duyệt rows → `createDataSaveDept`".

- [ ] **Step 1 (test):** thêm vào `ProductImportPostingRegressionTest`:
  - `test_recipient_rows_order_matches_legacy_groups`: số phần tử = số group legacy của cụm, theo đúng thứ tự
  - `test_inland_data_equality_branch_price_vs_qty`
- [ ] **Step 2:** Refactor từng hàm một. Sau MỖI hàm, chạy `vendor/bin/phpunit 'Modules/Finance/Tests/Feature/ProductImportPostingRegressionTest.php'`.
- [ ] **Step 3:** Commit: `refactor(product-import): tách hàm build thuần cho cụm người nhận/giá vốn/nội địa`.

### Task 7: Nhập hàng bán bị trả lại (4)

**Files:** `ProductImportSaleReturnProvider.php`, `ProductImportService.php` (thêm 4), seed, `ImportSaleReturnShadowTest.php`

- [ ] **Step 1 (test):**
  - `test_enabled_identical_no_contract` / `_not_settled_support` / `_not_paying_bill` / `_settled`
  - `test_enabled_identical_when_second_department_has_no_lead`
  - `test_enabled_deduction_1311_keeps_product_export_billable`
  - `test_inland_two_suppliers_fail_closed`: Tắt → ghi legacy, log `loi_engine:` có lý do; Bật → blocked, không rollback
  - `test_negative_recipient_amount_matches_legacy`
- [ ] **Step 2:** Viết provider và cấu hình 11 nhóm; chạy test Step 1 và Task 1.
- [ ] **Step 3:** Commit: `feat(posting): engine cho phiếu nhập hàng bán bị trả lại (4)`.

### Task 8: Nhập bán mượn trả lại (9) + kiểm tay màn cấu hình

**Files:** `ProductImportBorrowSellReturnProvider.php`, `ProductImportService.php` (thêm 9), seed, `ImportBorrowSellReturnShadowTest.php`

- [ ] **Step 1 (test):**
  - `test_enabled_identical_not_settled_support` / `_settled_no_employee_on_5212` / `_no_contract_157`
  - `test_enabled_deduction_1311_keeps_borrow_sell_billable`
  - `test_cost_stage_7b_one_group_per_product`
- [ ] **Step 2:** Viết provider và cấu hình; chạy test Step 1, Task 1 và `BorrowSellShadowTest.php`.
- [ ] **Step 3:** Kiểm tay trên local (skill run-hrm). Nhóm "Nhập hàng" hiện đủ 7 mã. Cấu hình loại 4 hiện `@item.*` trong `htht_rows`. Loại 8/10 hiện `@TK_CO_PHIEU` và `@item.account_debt`. Lưu rồi reload vẫn giữ `ref_override`. Không sửa FE; nếu thấy lỗi thì ghi lại và hỏi.
- [ ] **Step 4:** Commit: `feat(posting): engine cho phiếu nhập bán mượn trả lại (9)`.

### Task 9: Shadow trên dữ liệu prod (read-only) — chốt "khớp legacy"

**Files:** `shadow_prod_dot3.php` trong scratchpad của session, chép từ `shadow_prod_dot2.php`. KHÔNG commit.

- [ ] **Step 1:** Giữ nguyên các biện pháp an toàn của `shadow_prod_dot2.php`:
  - `SET SESSION TRANSACTION READ ONLY`
  - `DB::beforeExecuting` throw với mọi câu không phải SELECT
  - mỗi phiếu chạy trong transaction rồi rollback
  - cấu hình mẫu nạp vào SQLite trong bộ nhớ
  - credential lấy từ `.env` ERP, KHÔNG lấy từ Sequel Ace/Keychain
- [ ] **Step 2:** Với từng mã (`nhap_khac`, 2/15, 11, 8/10, 4, 9): lấy phiếu `status = DA_HOAN_THANH`, tối đa 2.000 phiếu mới nhất mỗi mã, và ghi lại tổng thật. Cho từng phiếu:
  - legacy = `resolveAccountingService()->build()`
  - engine = `PostingEngine::generate`
  - So bằng `PostingShadowComparer` và kiểm `isBalanced(engine, 2)`.
  - So thêm với `account_details` đang lưu: chỉ thống kê.
- [ ] **Step 3:** Đếm phụ:
  - phiếu 4/9 có nội địa > 1 NCC (fail-closed)
  - phiếu có `value ≠ before + vat` ở bốc xếp
  - phiếu 11 có tỉ giá ≠ 1
  - phiếu ghép tự sinh
  - phiếu 8/10 có `work_id` rỗng
- [ ] **Step 4:** Tiêu chí đạt: 0 lệch ngoài danh sách chấp nhận và 0 mất cân ngoài mục 5. Có lệch → sửa provider/cấu hình (KHÔNG sửa legacy) rồi chạy lại. Nếu đếm nội địa > 1 NCC ra > 0 thì dừng và hỏi Câu hỏi 6.
- [ ] **Step 5:** Ghi kết quả vào mục "Kết quả đợt 3" của plan này (số liệu, không dữ liệu khách hàng).

## Đợt 3 — Triển khai
1. Không có migration (trừ khi chốt E5).
2. `php artisan posting:seed-config nhap_khac` và tương tự cho `nhap_2_15`, `nhap_11`, `nhap_8_10`, `nhap_4`, `nhap_9`; hoặc `all`, vì mã đã có thì bỏ qua. Tất cả ở trạng thái Tắt.
3. Không cần catalog-sync quyền mới.
4. Để Tắt 1–2 tuần, theo dõi Nhật ký đối chiếu theo từng mã. Sau đó Bật theo thứ tự: nhập khác → 2/15 → 11 → 8/10 → 9 → 4.

## Đợt 3 — Câu hỏi cho user

1. **Mã chứng từ:**
   - 2/15 dùng chung một mã, 8/10 dùng chung, 3/6/7/14/99 dùng chung `nhap_khac` — mỗi mã gộp có thuộc tính `LOAI_PHIEU`.
   - 4 và 9 tách 2 mã. Lý do: khác TK (157), khác billable, khác nhánh quyết toán.
   - **Đề xuất:** đồng ý như trên.
2. **"Nhập khác" (3/6/7/14/99) không có trong spec §5 — có đưa vào không?**
   - **Đề xuất:** có, giống 12/99 ở đợt 2.
   - Legacy có bút toán bốc xếp thuê ngoài. Tắt và cấu hình rỗng thì không đổi gì.
3. **⚠ Đổi hàm dùng chung:** refactor base `ProductImportAccountingService` (cụm thưởng / TNCN / hoa hồng / quỹ rủi ro / giá vốn / nội địa / bốc xếp) thành hàm thuần + dựng lại. Base này dùng chung cho 4, 9 và nhập khác.
   - **Đề xuất:** đồng ý.
   - Chữ ký protected giữ nguyên, khoá bằng snapshot Task 1, và refactor từng hàm (Task 6).
4. **⚠ Đổi luồng hoàn thành phiếu:**
   - Tách `ProductImportService::postAccounting` khỏi `handleCompleted`.
   - Tách `SplitJoinImportService::postAutoJoinImportAccounting` khỏi `onDirectJoinExportFinalized`.
   - Hệ quả: khi Bật mà bị chặn, 2 nơi này KHÔNG throw nữa.
   - **Đề xuất:** đồng ý. Đúng quy tắc "bị chặn không rollback nghiệp vụ".
   - Lỗi nhập liệu (thiếu `account_has`/`account_debt`) vẫn throw như cũ, vì build legacy chạy trước `choose`.
5. **⚠ Tỉ giá:** bước 5 của engine (dùng chung) chép `exchange_rate` của record lên dòng. Loại 11 sẽ ghi tỉ giá ≠ 1 lên dòng có tiền VNĐ.
   - **Đề xuất:** KHÔNG đổi engine; hook phiếu nhập gỡ khoá tỉ giá trên dòng engine (`stripCurrencyKeys`), giữ y hệt legacy (= 1).
   - Phương án khác (đổi engine thêm cờ provider `carriesCurrency()`) chỉ làm nếu user muốn.
6. **Chi phí nội địa > 1 NCC ở loại 4/9:** engine chưa lặp lồng được.
   - **Đề xuất:** fail-closed (Tắt vẫn ghi legacy; Bật thì chặn và đăng lại sau), rồi đếm trên prod ở Task 9.
   - Nếu prod có phiếu như vậy thì hỏi lại giữa:
     - (a) E5 `_group_key`
     - (b) chấp nhận engine chia group theo từng dòng NCC-sản phẩm
7. **Bốc xếp `value ≠ before + vat`:** legacy ghi bút toán lệch; khi Bật thì bị chặn `lech_no_co`.
   - **Đề xuất:** chấp nhận chặn (giống VAT âm bốc xếp ở đợt 2) và đếm ở Task 9.
8. **TK Nợ nhập ghép/tách không tồn tại:**
   - Legacy: `saveAccountDetail` báo lỗi → throw → phiếu không hoàn thành.
   - Engine Bật: blocked → phiếu hoàn thành, không bút toán, chờ đăng lại.
   - **Đề xuất:** chấp nhận để thống nhất quy tắc. Kế toán thấy trong danh sách bị chặn.
9. **Quirk legacy được TÁI TẠO, không sửa:**
   - ref Có 1562 = `[1562]`
   - ref Nợ 1311 giảm trừ = `[5211, 33311]` (không có 5213)
   - giữ 1331 trong ref 3311 khi VAT 0
   - loại 9 quyết toán: 5212 không có nhân viên
   - **Đề xuất:** tái tạo bằng `ref_override` / cấu hình. Sửa quirk thì làm vé riêng.
10. **⚠ `PostingRepostService::reposters()`:** thêm 6 mục; nhánh `post` phân biệt phiếu ghép tự sinh.
    - **Đề xuất:** đồng ý (khuôn đợt 2).

## Đợt 3 — Self-review
- **Phủ phạm vi:**
  - Mọi nhánh của `resolveAccountingService` đều có mã: 2/15, 11, 8/10, 4, 9, 3/6/7/14/99.
  - Nơi gọi thứ hai (phiếu ghép tự sinh) có hook và reposter riêng.
  - Loại 1/5/12/13/16 vẫn ném lỗi như cũ.
- **Không đổi engine:** mọi nhu cầu đã ánh xạ vào E1–E4, túi đối tượng, resolver sẵn có và fail-closed (bảng "Thay đổi engine"). E5 chỉ là dự phòng có điều kiện.
- **Quét bước:**
  - Mọi task có Files, test đặt tên cụ thể, lệnh chạy một đường dẫn và commit với `git add` cụ thể.
  - Task 9 read-only và không commit. Không task nào chạy cả suite.
- **Rủi ro byte-identical:** base dùng chung tách riêng ở Task 6, refactor từng hàm và chạy snapshot sau mỗi hàm. Các cột comparer không so (ref, group, contractable, billable, exchange_rate) được ghim bằng test Bật riêng (Review Focus 3–4).
- **Nhất quán kiểu:**
  - Hàm build trả mảng thuần; provider bọc thành `{vars, object}`.
  - Một item = một group legacy cho nhóm per-item (khuôn `htht_rows` loại 17).
  - Hàm post trả `[ok, err]` như reposter đợt 2.
- **Tương xứng:** không migration, không FE; 6 provider; refactor chỉ ở chỗ tính toán nằm lẫn trong hàm dựng bút toán.

### Checkpoint — 2026-12-07 17:20 (wrap up tự động)
Vừa hoàn thành (nhánh `feature/posting-rule-engine-hrm`, HEAD hrm-api `fdf4e06d8`, hrm-client `643806af1`; CHƯA push, chưa có trên origin):
- Đợt 2: Task 9 FE (client `4d02f0674`, `1e53988cf`), Task 10 đối chiếu prod đạt (mục "Kết quả đợt 2"), fix sau final review (api `7f8fd008e`, `8bffbc2d2`; client `148b5413c`).
- Đợt 2.5: thêm ô chọn Mã phí/Vụ việc từ danh mục (api `8cb3ab929`, client `3a9bead23`); các phần còn lại đã ghi ở mục Đợt 2.5. Bản cuối giá vốn giữ 2 nhóm theo TK, cùng lặp "Từng mặt hàng xuất" (api `fdf4e06d8`, client `643806af1`).
- Đợt 3 Task 1–5, review approved: snapshot `8b05e3152`; hook phiếu nhập + nhập khác `b2d458be6`; mua trong nước 2/15 `c279ab7c0`; mua nước ngoài 11 `6a89acc53`; ghép/tách 8/10 `6f1ad7911`.
- User giao Claude tự đề xuất cách làm, chỉ yêu cầu kết quả hạch toán đúng (07/12 13:35). Theo đó Claude chốt câu hỏi 3, 4, 5, 10 của đợt 3 theo đề xuất: tách hàm ở base dùng chung, tách hook hạch toán, giữ tỉ giá 1 cho loại 11, thêm 6 loại vào Đăng lại.
Đang làm dở: đợt 3 Task 6 (tách hàm thuần ở base dùng chung), tạm dừng 14:35 theo yêu cầu user. Patch: `hrm-api/.superpowers/sdd/plan-posting-rule-engine-hrm/d3-task-6-wip.patch`; test tạm chưa commit `Modules/Finance/Tests/Feature/ZzTmpTask6CaptureTest.php`.
Bước tiếp theo: làm tiếp Task 6 → 7 (loại 4) → 8 (loại 9) → 9 (đối chiếu prod chỉ đọc), rồi đợt 4 (thu/chi), đợt 5. Đủ các đợt mới merge develop.
Tồn: PXH-34580 Xem thử báo "Khác", chưa rõ nguyên nhân; danh sách "TK theo từng dòng" còn hiện cả trường không phải TK; `ContractAnnexDownstreamTest::test_plbs_htht_inherits_root_departments_and_regulation` lỗi có sẵn (`month_percent`), không do Task 2; chưa chạy được eslint/prettier.
Blocked:

### Checkpoint — 2026-12-08 17:30 (wrap up tự động)
Vừa hoàn thành (nhánh `feature/posting-rule-engine-hrm`, HEAD hrm-api `35a5642922`, hrm-client `bf1606260`; CHƯA push, chưa có trên origin): danh sách "Từng người / Từng phòng tham gia HĐ", chip gợi ý, ô công thức thẻ màu (mục Đợt 2.5).
Đang làm dở: đợt 3 Task 6 vẫn tạm dừng như checkpoint 07/12; file test tạm chưa commit `Modules/Finance/Tests/Feature/ZzTmpTask6CaptureTest.php`.
Bước tiếp theo: làm tiếp Task 6 → 9 đợt 3. Đề xuất chưa chốt: ô "TK theo từng dòng" chỉ liệt kê trường là tài khoản. Đủ các đợt mới merge develop.
Tồn: Type17ShadowTest 1 ca đỏ; nhận định do DB local đã có cấu hình loại 17, chưa chạy lại trên code cũ để xác nhận.
Blocked:
