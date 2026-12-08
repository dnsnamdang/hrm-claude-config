# Mẫu in ERP → HRM + Xem trước — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Port 2 màn DM mẫu in ERP (`report_templates`, `print_templates`) sang HRM giao diện V2, thêm màn Giá trị mẫu biến in và nút Xem trước thay `{{BIEN}}` bằng giá trị mẫu trong popup in HRM.

**Architecture:** BE ở module trống sẵn `Modules/Administration` (prefix `/v1/administration`), dùng lại Entity `Modules/Finance/Entities/ErpReportTemplate|ErpPrintTemplate`. Bảng mới `print_preview_variables` giữ giá trị mẫu theo tên biến; `PrintPreviewService` thay biến. Bảng mẫu `CHI_TIET_*` chụp một lần bằng artisan command từ 3 service in HRM (+ lệnh ERP cho loại còn lại), ẩn danh KH, xuất SQL gửi prod. FE 3 màn ở `pages/admin/*`, popup dùng `ReportPrintPreviewModal`.

**Tech Stack:** Laravel 8 / PHP 7.4, PHPUnit (DatabaseTransactions); Nuxt 2 / Vue 2, V2Base*, CKEditor in (`$loadCKEditorPrint`).

**Spec:** `docs/superpowers/specs/gop-db/2026-12-03-mau-in-erp-xem-truoc-design.md` (tóm tắt `.plans/gop-db/mau-in-erp-xem-truoc/design.md`)

## Global Constraints

- **Nhánh:** `feat/mau-in-erp-xem-truoc` ở cả `hrm-api` (gốc `e2fad0997`) và `hrm-client` (gốc `955a11835`), tách từ `origin/gop_db`, không track (việc không có số Redmine — user 03/12).
- **KHÔNG commit/push** (rule project). Bước "Commit" trong plan thay bằng "đánh `[x]` vào plan.md".
- Quyền duy nhất `decision.mau_in.manage` (Catalog đã có `platforms ['erp','hrm']` — không sửa Catalog), gắn `checkPermission:decision.mau_in.manage` + `auth:api` cho mọi route.
- KHÔNG dùng connection `mysql2`. Bảng ERP dùng chung → không đổi schema `report_templates`, `print_templates`, `print_template_variables`.
- Model mới `extends App\Models\BaseModel`; `ErpReportTemplate`/`ErpPrintTemplate` (extends Model) → service tự gán `updated_by = auth()->id()` (và `created_by` khi thêm).
- FormRequest chỉ khai `rules()`. Rule giữ nguyên ERP: report: `name required|unique`, `code required|unique`, `template required`; print: `name required`, `code required|unique:print_templates,code`, `template required`, `type required`, `supplier_id required_if:type,3|nullable`.
- FE: mọi phần tử form dùng `V2Base*`; nút theo `button-convention`, cụm nút `mr-2 mb-2`; form dùng `unsavedChangesMixin` + `V2Footer`; lưu xong về danh sách; xác nhận dùng `$confirm`; số theo `en-US`.
- Chữ trên giao diện: nút **"Xem trước"** icon `ri-eye-line`; câu popup: **"Dữ liệu minh hoạ, không phải chứng từ thật"**; biến thiếu: **"N biến chưa có giá trị mẫu: A, B…"**; xác nhận xoá mẫu người khác: **"Mẫu này do <tên người tạo> tạo, bạn vẫn muốn xoá?"**.
- Đọc skill trước khi làm FE: `.claude/skills/erp-to-hrm-screen`, `list-page`, `form-validate`, `button-convention`, `modal-popup`, `unsaved-changes`, `print-page`.
- Test BE chạy như các test sẵn có: `DB_DATABASE=<db gộp test> vendor/bin/phpunit <file>` (xem header `Modules/Assign/Tests/Feature/ContractPrintVariablesTest.php`).

## Review Focus

1. Mẫu soạn bằng CKEditor có thẻ chen giữa token (`{<span>{SO_HD}</span>}`, `{{<b>SO_HD</b>}}`) → xem trước vẫn thay đúng như in thật. Test ở Task 2.
2. Giá trị chữ chứa `$1`, `\0`, `<`, `&` → hiển thị nguyên văn, không bị hiểu là backreference/HTML. Test ở Task 2.
3. Biến không có trong danh mục / có tên mà `sample_value` null / chuỗi rỗng `''` → đều tô vàng và vào `missing` (chuỗi rỗng KHÔNG coi là có giá trị). Test ở Task 2.
4. Chạy lại lệnh nạp ban đầu sau khi người dùng đã sửa giá trị mẫu → KHÔNG ghi đè giá trị/mô tả đã có. Test ở Task 3.
5. Tách hàm `WarehouseExportPrintService` → bản in phiếu lấy hàng giống hệt trước (cả in cả phiếu lẫn in theo `itemIds`). Test ở Task 4.

---

### Task 1: Bảng `print_preview_variables` + Entity

**Files:**
- Create: `hrm-api/Modules/Administration/Database/Migrations/2026_12_03_000001_create_print_preview_variables_table.php`
- Create: `hrm-api/Modules/Administration/Entities/PrintPreviewVariable.php`
- Test: `hrm-api/Modules/Administration/Tests/Feature/PrintPreviewVariableEntityTest.php`

**Interfaces:**
- Produces: bảng `print_preview_variables` (id, `name` varchar(150) unique, `description` varchar(500) null, `sample_value` longText null, `is_html` tinyint default 0, `sample_source` varchar(500) null, created_by, updated_by, timestamps); `PrintPreviewVariable extends BaseModel`, `$fillable` gồm mọi cột trên; scope `hasSample()` = `whereNotNull('sample_value')->where('sample_value','<>','')`.

- [x] Viết test `test_create_sets_audit_columns` (actingAs NV id 13 → tạo bản ghi → `created_by == 13`, `updated_by == 13`) và `test_name_is_unique` (tạo trùng tên → `QueryException`).
- [x] Chạy → FAIL (bảng chưa có).
- [x] Viết migration + Entity. Chạy `php artisan migrate` trên DB local.
- [x] Chạy test → PASS. Đánh `[x]`.

### Task 2: `PrintPreviewService::render()` — thay biến

**Files:**
- Create: `hrm-api/Modules/Administration/Services/PrintPreviewService.php`
- Test: `hrm-api/Modules/Administration/Tests/Unit/PrintPreviewServiceTest.php`

**Interfaces:**
- Consumes: `PrintPreviewVariable` (Task 1).
- Produces: `PrintPreviewService::render(string $template): array` → `['template' => string, 'missing' => string[]]` (missing: tên biến duy nhất, theo thứ tự xuất hiện). `PrintPreviewService::normalizeTokens(string $html): string` (public static, dùng lại ở Task 3).

- [x] Viết test với giá trị mẫu tạo trong test:
  - `test_replaces_text_value_escaped`: `SO_HD` = `HĐ $1 \0 <b>&` (is_html 0) → output chứa `HĐ $1 \0 &lt;b&gt;&amp;`.
  - `test_replaces_html_value_raw`: `CHI_TIET` = `<table><tr><td>x</td></tr></table>` (is_html 1) → chứa nguyên văn bảng.
  - `test_token_split_by_tags`: template `{<span>{SO_HD}</span>}` và `{{<b>SO_HD</b>}}` → cả hai được thay, thẻ được giữ lại cạnh giá trị.
  - `test_token_allows_spaces`: `{{ SO_HD }}` được thay.
  - `test_missing_marked`: template `{{KHONG_CO}} {{RONG}} {{KHONG_CO}}` (`RONG` có bản ghi `sample_value=''`) → output chứa `<mark class="pv-missing">{{KHONG_CO}}</mark>` và `<mark class="pv-missing">{{RONG}}</mark>`; `missing === ['KHONG_CO','RONG']`.
- [x] Chạy → FAIL.
- [x] Viết service: `normalizeTokens` port 3 bước `preg_replace_callback` đầu của ERP `fillReport` (`TanPhatDev/app/Helpers/FormatHelper.php:1037`); sau đó một `preg_replace_callback('/\{\{\s*([A-Z0-9_]+)\s*\}\}/', …)` duy nhất tra map tên→bản ghi (1 query `whereIn('name', $names)`), KHÔNG gọi `clearNull` (sẽ xoá dấu biến thiếu).
- [x] Chạy → PASS. Đánh `[x]`.

### Task 3: Lệnh nạp ban đầu `print-preview:seed-variables`

**Files:**
- Create: `hrm-api/Modules/Administration/Console/SeedPrintPreviewVariables.php` (đăng ký trong `Modules/Administration/Providers/AdministrationServiceProvider.php` `$this->commands([...])`)
- Test: `hrm-api/Modules/Administration/Tests/Feature/SeedPrintPreviewVariablesTest.php`

**Interfaces:**
- Consumes: `PrintPreviewService::normalizeTokens`, `ErpReportTemplate`, `ErpPrintTemplate`, bảng `print_template_variables`.
- Produces: lệnh `php artisan print-preview:seed-variables` — in ra bảng `name | is_html | số mẫu dùng`, sắp `is_html` trước rồi theo số mẫu giảm dần (dùng để chốt danh sách chụp ở Task 5).

- [x] Viết test (tạo 2 report_templates + 1 print_template + 1 print_template_variables trong transaction):
  - `test_collects_names_from_both_tables` — tên từ cả 2 bảng có mặt.
  - `test_description_from_print_template_variables`.
  - `test_sample_from_example_first_non_empty_by_id` — 2 mẫu cùng biến, mẫu id nhỏ có `""`, id lớn có `"A"` → `sample_value = 'A'`; `example` hỏng JSON thì bỏ qua không lỗi.
  - `test_chi_tiet_prefix_is_html` — tên bắt đầu `CHI_TIET`, và `HEADER`, `LOGO` → `is_html = 1`.
  - `test_rerun_does_not_overwrite` — sửa tay `sample_value='X'`, `description='Y'` rồi chạy lại → giữ nguyên.
- [x] Chạy → FAIL. Viết lệnh (đọc theo `chunkById(100)`). Chạy → PASS.
- [x] Chạy thật trên DB local, lưu bảng in ra vào `.plans/gop-db/mau-in-erp-xem-truoc/bien-bang-mau.md`. Đánh `[x]`.

### Task 4: Tách `WarehouseExportPrintService::variableValues()`

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/WarehouseExportPrintService.php:41-92`
- Test: `hrm-api/Modules/Assign/Tests/Feature/WarehouseExportPrintVariableValuesTest.php`

**Interfaces:**
- Produces: `public function variableValues(WarehouseExport $we, ?array $itemIds = null): array` — đúng mảng `$placeholders` hiện tại (trước bước `addcslashes`). `render()` = `template()` + `variableValues()` + escape + `clearNull(fillReport(...))`, hành vi không đổi.

- [x] TRƯỚC khi sửa: viết test `test_render_unchanged_full` và `test_render_unchanged_items` — lấy 1 phiếu xuất kho có ≥2 dòng trên DB test, gọi `render()` lưu snapshot vào fixture `Tests/Fixtures/warehouse_export_render_*.html` (ngày giờ: dùng `Carbon::setTestNow('2026-12-03 09:00')` — nếu service dùng `date()` thì chuyển sang `now()->format()` trong cùng bước tách, ghi rõ trong comment); test so `render()` với fixture. Chạy → PASS trên code cũ.
- [x] Thêm test `test_variable_values_has_chi_tiet` — key `CHI_TIET` chứa `<table`.
- [x] Tách hàm. Chạy cả 3 test → PASS. Đánh `[x]`.

### Task 5: Chụp bảng mẫu + ẩn danh + xuất SQL

**Files:**
- Create: `hrm-api/Modules/Administration/Console/CapturePrintPreviewSamples.php`
- Create: `hrm-api/Modules/Administration/Console/ExportPrintPreviewSql.php`
- Create: `hrm-api/Modules/Administration/Services/PrintPreviewAnonymizer.php`
- Create (nếu bảng ở Task 3 còn biến bảng chưa có nguồn HRM): `TanPhatDev/app/Console/Commands/CapturePrintPreviewSamples.php` — chỉ chạy local, không deploy
- Test: `hrm-api/Modules/Administration/Tests/Feature/CapturePrintPreviewSamplesTest.php`, `.../Unit/PrintPreviewAnonymizerTest.php`

**Interfaces:**
- Consumes: `ContractPrintService::contractVariableValues(Contract): array`, `WrServiceContractPrintService::contractVariables(WrServiceContract, bool=false): array`, `WarehouseExportPrintService::variableValues()` (Task 4), `PrintPreviewVariable`.
- Produces:
  - `print-preview:capture {source : contract|wr-service-contract|warehouse-export} {id}` — chỉ ghi biến có `is_html = 1` VÀ có trong mảng nguồn; ghi `sample_source = "<source> #<id> (<mã chứng từ>), <Y-m-d>"`; giá trị đi qua anonymizer trước khi ghi.
  - `PrintPreviewAnonymizer::apply(string $html, array $realValues): string` — thay mọi giá trị thật (tên KH, SĐT, MST, email, địa chỉ KH lấy từ mảng biến nguồn) bằng: `CÔNG TY TNHH MINH HOẠ ABC`, `0900 000 000`, `0100000000`, `lienhe@minhhoa.vn`, `Số 1 Đường Minh Hoạ, Hà Nội`.
  - `print-preview:export-sql {--only-html}` — in ra SQL `INSERT … ON DUPLICATE KEY UPDATE` theo `name` (CHỈ cập nhật `sample_value`, `is_html`, `sample_source`, `description` khi prod đang NULL — dùng `COALESCE(description, VALUES(description))`), kèm câu `CREATE TABLE IF NOT EXISTS` khớp migration Task 1.
- [x] Test anonymizer: `test_replaces_customer_fields_keeps_products` (HTML có tên KH + tên hàng + giá → KH đổi, hàng/giá giữ).
- [x] Test capture: `test_capture_contract_writes_only_html_vars` (mock `ContractPrintService` trả `['CHI_TIET_HOP_DONG'=>'<table>…KH A…</table>','SO_HOP_DONG'=>'X','KHACH_HANG'=>'KH A']` → chỉ `CHI_TIET_HOP_DONG` được ghi, không còn chữ `KH A`).
- [x] Test export: `test_sql_is_idempotent_upsert` — chuỗi ra chứa `ON DUPLICATE KEY UPDATE` và escape `'`.
- [x] Chạy → FAIL. Viết code. Chạy → PASS.
- [x] Chọn chứng từ local theo tiêu chí spec (đã duyệt, ≥3 dòng hàng, có SL thập phân) cho mỗi nguồn, chạy capture; lệnh ERP cho biến bảng còn lại theo thứ tự ở `bien-bang-mau.md`. Ghi id đã dùng vào file đó. Đánh `[x]`.

### Task 6: API Quản lý mẫu in (`report_templates`)

**Files:**
- Create: `hrm-api/Modules/Administration/Http/Controllers/V1/ReportTemplateController.php`, `.../Http/Requests/ReportTemplateRequest.php`, `.../Transformers/ReportTemplateResource.php`
- Modify: `hrm-api/Modules/Administration/Routes/api.php` (group `/v1/administration`, middleware `auth:api` + `checkPermission:decision.mau_in.manage`)
- Test: `hrm-api/Modules/Administration/Tests/Feature/ReportTemplateApiTest.php`

**Interfaces:**
- Produces: `GET report-templates?keyword=&page=&per_page=` (lọc `code`/`name` LIKE; sort mặc định `id desc`; cột: id, code, name, updated_at, `updated_by_name`) · `GET report-templates/{id}` (thêm `template`) · `PUT report-templates/{id}` (`code`, `name`, `template`). Eager load người sửa, không N+1.
- [x] Test: `test_list_filters_keyword`, `test_update_sets_updated_by` (= `auth()->id()`), `test_update_unique_code_422`, `test_forbidden_without_permission_403` (dùng `GrantsLegacyPermissionByRole` như test mẫu).
- [x] FAIL → code → PASS. Đánh `[x]`.

### Task 7: API Quản lý mẫu in (mới) (`print_templates`)

**Files:**
- Create: `.../V1/PrintTemplateController.php`, `.../Requests/PrintTemplateRequest.php`, `.../Transformers/PrintTemplateResource.php`
- Modify: `Routes/api.php`
- Test: `.../Tests/Feature/PrintTemplateApiTest.php`

**Interfaces:**
- Produces: `GET print-templates?type=&keyword=&supplier_id=&created_by=&updated_by=&page=` (keyword bọc nhóm OR code/name như ERP 09/11; `latest()`; cột id, code, name, type, `type_name`, `supplier_name`, `created_by_name`, `updated_by_name`, updated_at, `is_created_by_me`) · `GET print-templates/form-options` (types từ `PrintTemplate::TYPES` ERP — chép mảng vào hằng `ErpPrintTemplate::TYPES` nếu chưa có; suppliers `status=1` id/short_name/fullname) · `GET print-templates/variables?type=` (đúng cấu trúc nhóm của ERP `PrintTemplateVariableController::getVariables`) · `GET/POST/PUT/DELETE print-templates/{id}`.
- [x] Test: `test_keyword_does_not_drop_type_filter`, `test_supplier_required_when_type_3`, `test_store_sets_created_by`, `test_delete_by_other_user_allowed_and_flag_false` (`is_created_by_me=false`, xoá vẫn 200), `test_variables_grouped_like_erp`.
- [x] FAIL → code → PASS. Đánh `[x]`.

### Task 8: API Giá trị mẫu + Xem trước

**Files:**
- Create: `.../V1/PrintPreviewVariableController.php`, `.../Requests/PrintPreviewVariableRequest.php`, `.../Transformers/PrintPreviewVariableResource.php`, `.../V1/PrintPreviewController.php`
- Modify: `Routes/api.php`
- Test: `.../Tests/Feature/PrintPreviewApiTest.php`

**Interfaces:**
- Produces: `GET print-preview-variables?keyword=&missing=1&is_html=&names[]=&page=` (`names[]` dùng cho panel chèn biến của màn mẫu cũ: FE quét `{{TEN}}` trong mẫu đang sửa rồi gửi lên; cột id, name, description, `sample_excerpt` = 120 ký tự đầu đã `strip_tags`, is_html, sample_source, `updated_by_name`) · `GET/PUT print-preview-variables/{id}` (sửa `description`, `sample_value`, `is_html`) · `POST print-templates-preview` body `{template}` → `{data: {template, missing}}` (gọi `PrintPreviewService::render`).
- [x] Test: `test_missing_filter`, `test_preview_returns_template_key` (khoá `template` là contract của `reportPrintPreviewMixin`), `test_preview_requires_permission`.
- [x] FAIL → code → PASS. Đánh `[x]`.

### Task 9: FE dùng chung — nút + popup Xem trước

**Files:**
- Create: `hrm-client/components/print-template/PrintTemplatePreviewButton.vue`
- Create: `hrm-client/components/print-template/PrintTemplateVariablePanel.vue` (panel chèn biến, tách từ `pages/decision/category/print_templates/_id/edit.vue:113-140` + `insertVariable`)

**Interfaces:**
- Produces: `<PrintTemplatePreviewButton :template="form.template" />` — `V2BaseButton` "Xem trước" `ri-eye-line`; bấm → `apiPostMethod` `administration/print-templates-preview` → mở `ReportPrintPreviewModal` (`html`, `loading`, `error`, `:landscape="landscape"`). `<PrintTemplateVariablePanel :groups="variables" @insert="name => ..."/>` — `groups` theo cấu trúc Task 7 `variables`; màn cũ truyền 1 nhóm phẳng.
- ⚠️ **Dòng "Dữ liệu minh hoạ…", danh sách biến thiếu và nút gạt "Khổ ngang"** cần chỗ trên header popup. `ReportPrintPreviewModal` (dùng chung) chưa có slot header; prop `notice` thì ẩn luôn bản in. **Hỏi user trước** cho thêm slot `#header-extra` (chỉ thêm, không đổi hành vi). Nếu user không đồng ý: chèn khối đầu `html` với class `pv-banner` + `contentCss` trả `@media print { .pv-banner{display:none} }`.
- [x] Biên dịch 2 file bằng `vue-template-compiler` (script scratchpad, cách ở memory bản in) → không lỗi. Đánh `[x]`.

### Task 10: FE 3 màn + menu

**Files:**
- Create: `hrm-client/pages/admin/report-templates/index.vue`, `_id/edit.vue`, `components/ReportTemplateForm.vue`
- Create: `hrm-client/pages/admin/print-templates/index.vue`, `add.vue`, `_id/edit.vue`, `components/PrintTemplateForm.vue`
- Create: `hrm-client/pages/admin/print-preview-variables/index.vue`, `components/PrintPreviewVariableModal.vue`
- Modify: `hrm-client/components/subsystem-menu/admin.js:70-73`

**Interfaces:**
- Consumes: API Task 6-8, component Task 9. Khuôn copy: `pages/finance/accounts/` (index / add / _id/edit / components/AccountFormComponent) — ghi trong code comment "copy pattern từ pages/finance/accounts".
- Menu: `{ label: 'Quản lý mẫu in', link: '/admin/report-templates', codes: ['decision.mau_in.manage'] }`, `{ label: 'Quản lý mẫu in (mới)', link: '/admin/print-templates', codes: [...] }`, thêm `{ label: 'Giá trị mẫu biến in', link: '/admin/print-preview-variables', codes: [...] }` cuối nhóm.
- Màn report-templates: không nút Thêm/Xoá. Màn print-templates: Xoá hiện ở danh sách + footer chi tiết khi có quyền; `is_created_by_me=false` → câu xác nhận có tên người tạo (Global Constraints). Giá trị mẫu: biến chữ `V2BaseTextarea`, biến HTML dùng `$loadCKEditorPrint` + nút Xem trước.
- [x] Tự kiểm HTML thô: `grep -rn '<input \|<textarea\|<select \|<button \|<label \|class="btn \|class="form-control' pages/admin/report-templates pages/admin/print-templates pages/admin/print-preview-variables | grep -v V2Base` → rỗng.
- [x] Biên dịch toàn bộ `.vue` mới bằng `vue-template-compiler` → không lỗi. Đánh `[x]`.

### Task 11: Kiểm trên trình duyệt + SQL prod

- [x] Playwright MCP trên `http://127.0.0.1:3000` (cấp quyền local cho TK test nếu thiếu): mở 3 màn từ menu; sửa 1 mẫu cũ, 1 mẫu mới → cột Người cập nhật ra tên; xem trước mẫu HĐ bán (`print_templates` type 1) và mẫu Phiếu lấy hàng (`report_templates` 42) → **chụp ảnh và xem** (bảng hàng hoá hiện, biến thiếu tô vàng, khổ ngang đổi được, In ra không có dòng "Dữ liệu minh hoạ"); xoá mẫu do người khác tạo → câu xác nhận có tên. Đóng browser.
- [x] So 1 mẫu: xem trước vs bản in thật của chứng từ đã dùng để chụp → bố cục giống (ảnh cạnh nhau).
- [x] Chạy `print-preview:export-sql`, dán SQL vào chat cho user chạy prod; ghi Deploy note vào STATUS (migration hrm-api + SQL). Đánh `[x]`.

### Task 12: Bổ sung phần BẮT BUỘC của skill list-page (rà lại 04/12 — sót ở Task 6-10)

- [x] BE: Lịch sử thay đổi cho 3 bảng qua bảng chung `catalog_histories` (khai `CatalogHistoryService::TABLES` + trait `LogsCatalogHistory`); nội dung mẫu in ghi dạng tóm tắt (số ký tự + mã băm), không đổ cả HTML vào timeline.
- [x] BE: Xuất Excel 3 màn (`GET .../export`, `ExportColumnRegistry` + `DynamicExport`, khuôn `CurrencyController::export`), route khai TRƯỚC `/{id}`.
- [x] BE: sắp xếp `sort_by`/`sort_desc` (Mã, Tên, Ngày tạo, Ngày cập nhật); trả `created_by_name`/`created_at` cho mẫu mới + giá trị mẫu.
- [x] FE: nút Xuất Excel + popup chọn trường (`exportFieldsMixin`), hành động "Lịch sử" (`CatalogHistoryModal`), cột mặc định STT → Mã → Tên → Người tạo → Ngày tạo → Hành động (cột khác `isVisible: false`), Mã/Tên sắp xếp được.
- [x] Kiểm lại giao diện bằng Playwright: tạo mới / validate / sửa / xóa / lọc NCC / xem trước + nút In / popup giá trị mẫu (cảnh báo chưa lưu) / lịch sử / xuất Excel / khoảng cách nút.

### Task 13: Giá trị mẫu RIÊNG THEO LOẠI + chụp đủ biến các loại mẫu in mới (user yêu cầu 04/12 "làm cho đầy đủ")

Đo 04/12: 171/207 mẫu HĐ nhập khẩu dùng `CHI_TIET_HOP_DONG` (bảng nhập khẩu) trong khi giá trị chung là bảng HĐ bán → phải có giá trị theo loại.

- [x] BE: cột `template_type` (0 = dùng chung, N = loại `print_templates.type`), unique (name, template_type); xem trước nhận `template_type`, ưu tiên bản của loại rồi mới tới bản chung; lệnh chụp/nhập nhận `--type`; SQL xuất upsert theo (name, template_type).
- [x] BE: bộ ẩn danh thêm thông tin NHÀ CUNG CẤP (tên, địa chỉ, SĐT, fax, đại diện, MST, STK, email).
- [x] FE: form mẫu mới gửi `template_type` khi xem trước; màn Giá trị mẫu thêm cột/lọc "Áp dụng cho".
- [x] Dữ liệu: chụp theo loại — 3 (BuyContract2), 4/5/7 (HĐ mua trong nước ERP), 6 (HĐ dịch vụ SC-BH), 12 (BBGN), 1 (HĐ bán) → xuất lại SQL; đo lại số biến còn thiếu theo loại.
- [x] Kiểm Playwright: xem trước 1 mẫu nhập khẩu + 1 BBGN.

### Checkpoint — 2026-12-03 (chiều)
Vừa hoàn thành: Task 1–11 (BE 42 test xanh + test mốc xuất kho 3/3; FE 3 màn + 3 component dùng chung; kiểm Playwright có ảnh). Ledger + mọi Ruling: `hrm-api/.superpowers/sdd/plan/progress.md`.
Đang làm dở: không. Review độc lập xong (0 Critical, 3 Important đã sửa, 8 Minor hoãn — xem ledger). Chưa commit (rule project).
Bước tiếp theo: xử lý kết quả review → user commit 2 repo → deploy: `php artisan migrate` (hrm-api, bảng print_preview_variables) + chạy `print_preview_variables_prod.sql` (cùng thư mục) trên prod.
Blocked: chờ user quyết có sửa `fillReport` HRM (hàm dùng chung) để gộp token bị CKEditor chèn thẻ không.

Ghi chú lệch plan (chi tiết trong ledger):
- Giá trị chữ chèn NGUYÊN VĂN như fillReport (plan ghi escape) — mẫu cũ có `&nbsp;` trong giá trị.
- Thêm lệnh `print-preview:import-json` + script ERP `erp_dump_firm.php` (thư mục này) thay vì artisan command trong repo ERP.
- Lệnh chụp/nhập điền thêm biến CHỮ còn trống (không chỉ biến HTML) → 81/509 biến có mẫu.
- `hrm_contracts` local trống → nguồn `contract` chưa chạy thật.
- API NCC riêng `print-templates/suppliers` (10.867 NCC) thay vì nạp hết trong form-options.

## Ngày 03/12/2026 (@junfoke)
- [x] 03/12/2026 — Làm chuyển đổi erp->hrm: Quản lý mẫu in + Quản lý mẫu in (mới) + chức năng Xem trước mẫu in - 100% code, chưa commit (nhánh `feat/mau-in-erp-xem-truoc`, không có task Redmine): khảo sát 2 màn ERP (`report_templates` 476 mẫu, `print_templates` 242 mẫu), user chốt hướng "giá trị mẫu theo biến + bảng mẫu chụp sẵn từ chứng từ thật", chụp ở DB local rồi gửi SQL chạy prod, xoá mẫu người khác tạo phải xác nhận kèm tên người tạo, 1 quyền `decision.mau_in.manage`. Làm 11 task: bảng `print_preview_variables`, hàm thay biến (gộp token bị CKEditor chèn thẻ, biến thiếu tô vàng), lệnh nạp biến từ 718 mẫu, tách hàm lấy biến khỏi `WarehouseExportPrintService` (test so mốc bản in không đổi 3/3), lệnh chụp bảng mẫu + ẩn danh KH + xuất SQL, API 3 màn + xem trước, FE 3 màn (thêm màn "Giá trị mẫu biến in") + nút / popup Xem trước dùng chung (slot `header-extra` trong `ReportPrintPreviewModal`, có gạt "Khổ ngang"). 43 test BE xanh; thử trình duyệt có ảnh; 81/509 biến có giá trị mẫu. Review độc lập: 0 Critical, sửa 3 Important (ẩn danh sót người theo dõi bên A, `{{ X }}` có khoảng trắng không được thay như in thật, popup sửa giá trị mẫu thiếu cảnh báo chưa lưu). Chờ user quyết sửa `fillReport` HRM (hàm dùng chung).

## Ngày 04/12/2026 (@junfoke)
- [x] 04/12/2026 — Làm chuyển đổi erp->hrm: Mẫu in + chức năng Xem trước - 100%. Rà lại theo skill list-page (Task 12): bổ sung Xuất Excel + popup chọn cột, Lịch sử (nội dung mẫu ghi tóm tắt số ký tự + mã băm), cột Ngày tạo / Người tạo, sắp xếp Mã / Tên; sửa lỗi Vue popup giá trị mẫu (`rows` truyền chữ). Kiểm Playwright toàn bộ (lọc, Excel 243 dòng, validate, chèn biến, cảnh báo chưa lưu, Xem trước + In, Xoá).
- [x] 04/12/2026 — Task 13 (user: "làm luôn phần chụp biến NCC từ HĐ nhập khẩu, làm cho đầy đủ"): giá trị mẫu riêng theo loại (`template_type`), ẩn danh thông tin NCC + thông tin khách lộ ở BBGN, màn Giá trị mẫu có cột / lọc "Áp dụng cho", chụp dữ liệu 7 loại (HĐ nhập khẩu 192/207 mẫu đủ biến, HĐ bán 12/17, BBGN 4/8…). 62 test BE + 3 test bản in xuất kho xanh.
- [x] 04/12/2026 — Push nhánh `feat/mau-in-erp-xem-truoc`: api `71b8e4b48` + test `ad322f718`, client `1e6983d74`; cherry-pick lên develop (không merge để khỏi kéo ~33 commit gop_db): api `02dea0f54` + `ca0139390`, client `d977ae27e`. Gỡ xung đột `CatalogHistoryService.php` (giữ cả danh mục Mua hàng). Deploy dev: `migrate` + chạy `print_preview_variables_prod.sql`. Vẫn chờ user quyết sửa `fillReport` dùng chung.

## Ngày 08/12/2026 — QA #12517 #12518 Quản lý mẫu in (mới) (@junfoke)
- [x] 08/12/2026 — Lỗi #12517 (danh sách): dropdown lọc Nhà cung cấp hiện "Mã - Tên", gõ mã cũng tìm được (API `print-templates/suppliers` trả `code - fullname`); cột Loại sort theo tên loại A→Z. "Tuỳ chỉnh cột → Lưu chậm" do popup dùng chung chờ POST xong mới đóng — user chốt GIỮ (không cho chạy nền, kẻo người dùng tưởng đã lưu).
- [x] 08/12/2026 — Lỗi #12518 (form Thêm/Sửa): Mã · Tên · Loại · NCC cùng 1 dòng; đủ placeholder; nút × ở ô Mã, ô Tên và ô tìm biến (`PrintTemplateVariablePanel.vue`, dùng chung 4 màn mẫu in — user đồng ý); rule mã chung chỉ kiểm khi tạo mới hoặc đổi mã (user chọn b — 64/242 mẫu cũ có mã chứa dấu cách / có dấu). "Lưu xong không về danh sách": không tái hiện trên develop (đã có từ `d977ae27e`), nhờ QA test lại sau deploy. Test BE 12/12, xem ảnh.
- Push `develop`: api `cfcdf94c4`, client `eb4c55fb5`.
