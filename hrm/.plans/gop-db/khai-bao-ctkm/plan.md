# Khai báo Chương trình khuyến mại (CTKM) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Màn khai báo CTKM trên HRM (Tài chính → Quản lý giá - CTKM → Giá bán) ghi thẳng bảng `combo_*` của ERP, có duyệt 1 cấp theo công ty, gia hạn có duyệt, Excel / cấu hình cột / lịch sử / in.

**Architecture:** BE ở `Modules/Finance` (route `finance/promotion-programs`): 1 service ghi duy nhất chạm bảng `combo_*`, 1 service duyệt (phiếu HRM `hrm_combo_category_requests`), 1 service lịch sử. FE `pages/finance/promotion-programs/` (danh sách + add/edit/chi tiết dùng chung 1 form cây). ERP chỉ đổi 2 link menu.

**Tech Stack:** Laravel 8 / PHP 7.4, PHPUnit (DatabaseTransactions, DB local `gop_db_rbac`); Nuxt 2 / Vue 2, V2Base*, vee-validate.

**Spec:** `docs/superpowers/specs/gop-db/2026-12-01-khai-bao-ctkm-design.md` (+ khảo sát `.plans/gop-db/khai-bao-ctkm/khao-sat.md`). Người làm đọc cả hai.

**Nhánh:** `khai-bao-ctkm` tách từ `origin/gop_db` ở **cả 3 repo** (hrm-api, hrm-client, TanPhatDev inner), dùng worktree
`.worktrees/khai-bao-ctkm` (hrm-api/hrm-client). Không track gop_db/develop. Không có task Redmine (việc chuyển đổi).

## Global Constraints

- Bảng `combo_*` KHÔNG đổi schema. Ghi đúng ngữ nghĩa cột ở spec §2.1 (approved, status, is_old_campaign=0, scope/sellers/customers 1|2, type '0'|'1'|'2', code `CTKM-`+`generateCode(5,id)`, attachments chuỗi URL nối `", "`, S3 folder `promo_campaigns`).
- Model bảng ERP `extends Model` + `$table` tường minh + service tự gán `created_by`/`updated_by`; model bảng HRM mới `extends BaseModel`.
- `combo_categories.approved = 1` CHỈ khi duyệt phiếu type 1. `company_id` = `CurrentCompany::id()` của người tạo (null ⇒ gán khi gửi duyệt).
- Quyền: `sale.khuyen_mai.manage` (+`'hrm'` vào platforms) cho tạo/sửa/sao chép/gửi duyệt/gia hạn/tạm dừng; mã mới `sale.khuyen_mai.approve` (kind approve, scopes [], platforms ['hrm'], cùng subsystem_group/subsystem/feature). Xem: không cần quyền.
- Chỉ người tạo (`combo_categories.created_by == auth()->id()`) được Sửa/Gửi duyệt/Gia hạn/Tạm dừng. Người tạo CTKM và người gửi phiếu KHÔNG được duyệt. Duyệt khi `CurrentCompany::id() == request.company_id` + có mã approve.
- Không có Xoá. Lưu xong quay về danh sách. Badge chữ+màu do BE trả (màu: Nháp `#64748B`, Chờ duyệt `#D97706`, Từ chối `#DC2626`, Đã duyệt `#16A34A`; Kích hoạt `#16A34A`, Tạm dừng `#6B7280`).
- Validate: FormRequest chỉ `rules()`; FE vee-validate trên V2Base*; lỗi hiện dưới đúng ô, không tự sửa giá trị nhập.
- Số theo chuẩn `1,234,567`. Chọn nhân viên hiển thị `Tên - Mã phòng - Mã NV`.
- Không chạy migration / catalog-sync vào DB local mà chưa hỏi user (user đã cho phép chạy để test ở feature trước — hỏi lại 1 lần đầu Task 1).
- Test phpunit trong worktree: `--bootstrap <scratchpad>/wt_bootstrap.php` (memory "worktree testing" trong `project_moi_truong_dev.md`).

## Review Focus

1. Hai người duyệt cùng 1 phiếu gần như đồng thời → chỉ 1 thành công, người sau nhận 422 "Phiếu đã được xử lý." — test ở Task 3.
2. CTKM đã bị tự duyệt bên ERP (approved=1) trong lúc phiếu HRM chờ → Duyệt đóng phiếu, không ghi đè, lịch sử "Đã duyệt bên ERP"; Từ chối thì 422 — test ở Task 3.
3. Sửa CTKM có mã KM bị bỏ + mã KM mới → cây con cũ biến mất hẳn ở mọi bảng con, `combo_campaign_groups` trỏ đúng id mới; tên mã KM trùng bản ghi khác ⇒ 422 tại `combo_campaigns.N.name` — test ở Task 2.
4. Người xem không có quyền gọi thẳng API ghi / người khác người tạo gọi update → 403 — test ở Task 4.
5. CTKM ERP cũ approved=0, company_id null, người tạo gửi duyệt từ HRM → phiếu mang `CurrentCompany::id()`; báo giá (`QuotationPromotionService::activeCategoryQuery`) KHÔNG thấy CTKM trước khi duyệt và THẤY sau khi duyệt — test ở Task 3.

---

### Task 1: Schema HRM + model + quyền

**Files:**
- Create: `Modules/Finance/Database/Migrations/2026_12_01_000001_create_hrm_combo_category_requests_table.php`, `..._000002_create_hrm_combo_category_histories_table.php`
- Create: `Modules/Finance/Entities/Promotion/{ComboCategory,ComboCampaign,ComboCampaignProduct,ComboCampaignCheckpoint,ComboCampaignCheckpointGroup,ComboCampaignCheckpointGroupOption,ComboCampaignCheckpointGroupOptionProduct,ComboCampaignGroup}.php` (bảng ERP), `ComboCategoryRequest.php`, `ComboCategoryHistory.php` (bảng HRM)
- Modify: `app/Support/Permissions/Catalog/sale.php:499-512` (+`hrm`, thêm mã approve ngay sau)
- Test: `Modules/Finance/Tests/Feature/PromotionProgramSchemaTest.php`, fixtures `Modules/Finance/Tests/Feature/Concerns/PromotionProgramFixtures.php`

**Interfaces — Produces:**
- `ComboCategoryRequest`: consts `TYPE_APPROVE=1`, `TYPE_EXTEND=2`; `STATUS_PENDING=1`, `STATUS_APPROVED=2`, `STATUS_REJECTED=3`; `PERMISSION_APPROVE='sale.khuyen_mai.approve'`; cột theo spec §2.2.
- `ComboCategory`: consts `STATUS_ACTIVE=1`, `STATUS_PAUSED=2`, `ALL=1`, `PARTIAL=2`, `PERMISSION_MANAGE='sale.khuyen_mai.manage'`; quan hệ `companies()`, `departments()`, `customerGroups()` (belongsToMany pivot ERP), `campaigns()` (type 0/1), `gifts()` (type 2), `requests()`, `pendingRequest()` (hasOne status 1), `latestApproveRequest()`.
- `ComboCampaign::generateCode(): void` = `'CTKM-' . generateCode(5, $this->id)` (helper global giống ERP — kiểm `generateCode` có ở hrm-api, chưa có thì port nguyên hàm ERP vào `app/Helper`).
- `ComboCategoryHistory`: consts ACTION_* = CREATE, UPDATE, SUBMIT, APPROVE, REJECT, EXTEND_REQUEST, EXTEND_APPROVE, EXTEND_REJECT, PAUSE, RESUME, ERP_APPROVED + `ACTION_LABELS` tiếng Việt.
- Fixtures: `makeCategory(array $attrs = [], int $campaigns = 1): ComboCategory` (cây tối thiểu hợp lệ), `formPayload(array $overrides = []): array` (payload store hợp lệ).

- [x] Step 1: Hỏi user cho chạy migration + `permission:catalog-sync` trên DB local.
- [x] Step 2: Test `test_hrm_tables_exist_and_models_map_erp_tables` — `Schema::hasColumns('hrm_combo_category_requests', [...spec §2.2])`, `(new ComboCampaign)->getTable() === 'combo_campaigns'`, `ComboCategory::find(<1 id có sẵn>)->campaigns()->count() > 0`, catalog có mã `sale.khuyen_mai.approve` và `sale.khuyen_mai.manage` platforms chứa `hrm`.
- [x] Step 3: Chạy test → FAIL. Viết migration/model/catalog. Migrate + catalog-sync. Chạy → PASS.
- [x] Step 4: Commit `feat(ctkm): bảng phiếu duyệt + lịch sử, model combo_*, quyền duyệt`.

### Task 2: Ghi CTKM — `PromotionProgramWriteService`

**Files:**
- Create: `Modules/Finance/Services/Promotion/PromotionProgramWriteService.php`, `Modules/Finance/Http/Requests/Promotion/SavePromotionProgramRequest.php`
- Create: `Modules/Finance/Services/Promotion/PromotionProgramHistoryService.php` (ghi + đọc)
- Test: `Modules/Finance/Tests/Feature/PromotionProgramWriteServiceTest.php`

**Interfaces — Produces:**
- `store(array $data, array $files = []): ComboCategory` — transaction; approved=0, is_old_campaign=0, company_id=`CurrentCompany::id()`; pivot theo scope/sellers/customers; cây mã KM; gifts type 2 với `group_ids` = chỉ số mã KM trong `combo_campaigns[]` → id thật vào `combo_campaign_groups`; sinh code từng campaign; file → `CmcS3Helper::putFiles($files,'promo_campaigns')` nối chuỗi.
- `update(ComboCategory $c, array $data, array $files = []): ComboCategory` — abort 403 nếu `!canEdit`; xoá cứng cây con cũ (campaign + mọi bảng con + groups) rồi tạo lại; ghi lịch sử diff trường category.
- `dataForCopy(ComboCategory $c): array` — cây như form, KHÔNG có id nào.
- `PromotionProgramHistoryService::log(int $categoryId, string $action, array $changes = [], ?string $note = null): void`; `list(int $categoryId): array` (khuôn SystemInfoSection như `CustomerRegisterHistoryService`, dòng tổng hợp "Tạo từ ERP" khi không có ACTION_CREATE).
- Payload (khớp FE Task 6): `name, from_date, to_date, status, note, scope, companies[], customers, customer_groups[], sellers, departments[], combo_campaigns[{id?, name, type, products[{product_id, unit_id, buy_qty, max_qty, note}], checkpoints[{qty, options[{products[{product_id, unit_id, qty, max_qty, note}]}]}]}], gifts[{name, group_ids[], checkpoints[...]}]`, `attachments[]` (file). Snapshot tên/model/code/ĐVT/hệ số lấy từ DB `products`/`units`, không tin FE.
- Rule (spec §6): name required max:255; from_date required date, `after_or_equal:today` khi tạo / khi from_date cũ > today; to_date ≥ from_date; status in:1,2; scope/customers/sellers in:1,2 + mảng required_if 2; combo_campaigns min:1; name mã KM required, unique `combo_campaigns.name` (bỏ qua id của chính CTKM khi sửa); type in:0,1; products min:1, buy_qty required_if type=1 integer min:1; max_qty required integer min:1; checkpoints min:1 qty 1–999999; options min:1; option products min:1 qty 1–999999 max_qty required min:1; gifts.*.name required, group_ids min:1.

- [x] Step 1: Test `test_store_writes_full_tree_like_erp` — sau `store(formPayload())`: `approved=0`, `company_id == CurrentCompany::id()`, campaign code khớp `/^CTKM-\d{5}$/`, đủ 1 dòng ở mỗi bảng con, gift type '2' có `combo_campaign_groups.combo_campaign_id` = id campaign thật; lịch sử có ACTION_CREATE.
- [x] Step 2: Test `test_update_replaces_children_and_keeps_groups_consistent` (Review Focus 3) — bỏ 1 mã, thêm 1 mã: không còn dòng con nào của campaign cũ (đếm theo id cũ = 0), groups trỏ id mới.
- [x] Step 3: Test `test_duplicate_campaign_name_is_422_at_field` — tên trùng CTKM khác ⇒ lỗi key `combo_campaigns.0.name`; trùng chính nó khi sửa ⇒ OK. Test `test_copy_data_has_no_ids`.
- [x] Step 4: FAIL → implement → PASS. Commit `feat(ctkm): service ghi CTKM vào bảng combo_* + lịch sử`.

### Task 3: Duyệt / gia hạn / tạm dừng — `PromotionProgramApprovalService`

**Files:**
- Create: `Modules/Finance/Services/Promotion/PromotionProgramApprovalService.php`, `Http/Requests/Promotion/{ExtendPromotionProgramRequest,RejectPromotionProgramRequest}.php`
- Test: `Modules/Finance/Tests/Feature/PromotionProgramApprovalTest.php`

**Interfaces — Produces:**
- Cờ (dùng chung danh sách + chi tiết, trả trong Resource): `canEdit(ComboCategory)`, `canSubmit`, `canExtend`, `canChangeStatus`, `canApprove(ComboCategoryRequest)` — điều kiện spec §5 + Global Constraints.
- `approvalStatus(ComboCategory): array{text,color}` theo spec §3.
- `submit(ComboCategory $c, ?string $note): ComboCategoryRequest` — lockForUpdate category; chặn khi đã có phiếu chờ / thiếu file đính kèm (422 `attachments`); gán company_id nếu null.
- `requestExtension(ComboCategory $c, string $newToDate, array $files, ?string $note)` — new_to_date > to_date hiện tại; file bắt buộc pdf/png/jpg/jpeg (lưu URL vào request.attachments, chưa nối vào category).
- `approve(ComboCategoryRequest $r)` / `reject(ComboCategoryRequest $r, string $reason)` — update có điều kiện `where status=1`, 0 dòng ⇒ 422 `'Phiếu đã được xử lý.'`; type 1 → approved=1 (nếu đã =1 thì đóng phiếu + lịch sử ERP_APPROVED; reject lúc đó ⇒ 422); type 2 → to_date = new, nối attachments.
- `toggleStatus(ComboCategory $c)` — đảo 1↔2, lịch sử PAUSE/RESUME.
- Thông báo: prefix mới `'CTKM' => 'Chương trình khuyến mại'` trong `app/Support/NotificationMeta.php`; người nhận chờ duyệt = `employeeIdsHoldingPermission(PERMISSION_APPROVE, $r->company_id)` trừ người tạo/người gửi; duyệt/từ chối → người tạo. Bọc try/catch + Log như `CustomerRegisterRequestService::notifyTp`. Deep-link `/finance/promotion-programs/{id}`.

- [x] Step 1: Tests: `test_submit_then_approve_makes_category_visible_to_quotation` (Review Focus 5: trước duyệt `QuotationPromotionService` không trả CTKM, sau duyệt có); `test_creator_cannot_approve_own` (403); `test_other_company_approver_cannot_approve` (403); `test_second_approve_gets_422` (Review Focus 1: gọi approve 2 lần trên cùng phiếu); `test_erp_self_approved_closes_request` (Review Focus 2); `test_reject_requires_reason_and_returns_to_creator` (status Từ chối, canEdit true); `test_extend_approve_updates_to_date_and_appends_file`; `test_new_to_date_must_be_after_current` (422 `new_to_date`); `test_toggle_only_when_approved_and_creator`.
- [x] Step 2: FAIL → implement → PASS. Commit `feat(ctkm): luồng gửi duyệt/duyệt/từ chối/gia hạn/tạm dừng`.

### Task 4: API danh sách / chi tiết / Excel / in / lịch sử

**Files:**
- Create: `Modules/Finance/Http/Controllers/Api/PromotionProgramController.php`, `Modules/Finance/Services/Promotion/PromotionProgramListService.php`, `PromotionProgramPrintService.php`, `Modules/Finance/Transformers/Promotion/{PromotionProgramListResource,PromotionProgramDetailResource,PromotionProgramRequestResource}.php`, blade in `resources/views/prints/finance/promotion_program.blade.php` (port mẫu ERP `CHUONG_TRINH_KHUYEN_MAI_MOI`, khổ ngang) + `promotion_program_list.blade.php`
- Modify: `Modules/Finance/Routes/api.php`, `app/ExcelExport/ExportColumnRegistry.php` (key `promotion_programs`)
- Test: `Modules/Finance/Tests/Feature/PromotionProgramApiTest.php`

**Interfaces — Produces (route prefix `finance/promotion-programs`):**
- `GET /` (filters: keyword [tên CTKM, mã KM], approval_status, status, created_by, from_date, to_date; sort `name|from_date|to_date|created_at`, mặc định created_at desc; meta `can_create`, `can_approve_any`)
- `GET /pending` — phiếu chờ mà mình duyệt được (tab Chờ duyệt)
- `GET /export`, `GET /print-list-data`, `GET /{id}`, `GET /{id}/print-data`, `GET /{id}/copy`, `GET /{id}/histories`
- `GET /form-options` (công ty, phòng ban theo công ty, nhóm KH — 1 endpoint)
- `POST /` và `POST /{id}` (multipart; `checkPermission:sale.khuyen_mai.manage`), `POST /{id}/submit`, `POST /{id}/extend`, `POST /{id}/toggle-status` (manage), `POST /requests/{rid}/approve`, `POST /requests/{rid}/reject` (`checkPermission:sale.khuyen_mai.approve`)
- Resource trả: `approval_status_text/color`, `status_text/color`, `pending_request` (type, new_to_date), `can_edit|can_submit|can_extend|can_change_status|can_approve`, `employee_create{name, department_code, code}`, cây đầy đủ ở detail.
- Danh sách: eager load, không N+1 (`withCount` campaigns, subselect phiếu mới nhất).

- [x] Step 1: Tests: `test_index_filters_and_sorts` (lọc approval_status=Chờ duyệt chỉ ra CTKM có phiếu chờ; sort name asc); `test_write_routes_403_without_permission_or_not_creator` (Review Focus 4); `test_detail_flags_match_list_flags` (cùng 1 bản ghi, các cờ can_* giống nhau); `test_pending_tab_excludes_own_and_other_company`; `test_export_and_print_data_ok`.
- [x] Step 2: FAIL → implement → PASS (chạy cả bộ Promotion*). Commit `feat(ctkm): API danh sách/chi tiết/Excel/in/lịch sử`.

### Task 5: FE danh sách + menu

**Files:**
- Create: `hrm-client/pages/finance/promotion-programs/index.vue`, `pages/finance/promotion-programs/components/PendingRequestsTab.vue`
- Modify: `components/subsystem-menu/finance.js:488+` (mục "Chương trình khuyến mại", link `/finance/promotion-programs`, không isShow), `components/subsystem-menu/lookup.js:55` (thêm link)

Theo skill `erp-to-hrm-screen` + `list-page` (đọc trước): 4 mixin (`PageTitleMixin, CheckPermission, filterStateMixin, columnCustomizationMixin`), `columnScreenKey: 'promotion_programs'`, `V2BaseSmartFilterPanel floating`, cột & lọc theo spec §6, cột ẩn mặc định Phạm vi áp dụng / Số mã KM; cột Đến ngày có chữ phụ "Đang chờ duyệt gia hạn" khi `pending_request.type == 2`; hành động theo cờ `can_*` (ẩn, không disable); Xuất Excel (`ExportColumnRegistry promotion_programs`), In danh sách (`reportPrintPreviewMixin`), Cấu hình cột, Lịch sử (`CatalogHistoryModal` endpoint `finance/promotion-programs/{id}/histories`). Tab "Chờ duyệt" (`V2BaseTabNavigation`) chỉ hiện khi `meta.can_approve_any`, localStorage key riêng. Khuôn bám: `pages/assign/report/customer-registers/index.vue` + `RequestListTab.vue`.

- [x] Step 1: Dựng trang + menu. Playwright (1366px, chờ ≥3s mỗi lần lọc): vào từ menu Tài chính, lọc/sort/phân trang 1 request mỗi lần, tab Chờ duyệt ẩn với user không có quyền. Chụp ảnh, XEM ảnh, so với màn customer-registers.
- [x] Step 2: Commit `feat(ctkm): FE danh sách + menu Tài chính/Tra cứu`.

### Task 6: FE form tạo / sửa / sao chép

**Files:**
- Create: `pages/finance/promotion-programs/add.vue`, `pages/finance/promotion-programs/_id/edit.vue`, `components/finance/promotion-program/PromotionProgramForm.vue`, `.../CampaignBlock.vue` (1 mã KM: thông tin + hàng bán + mốc), `.../CheckpointEditor.vue` (mốc → Hoặc → Và, dùng chung cho mã KM và hàng tặng theo CTKM), `.../GiftGroupBlock.vue`, `utils/promotionProgram.js` (diễn giải "Mua N nhận a SP1 và b SP2 hoặc …", dựng payload FormData)

Quy tắc: `V2BaseFormSection` cho khối, `V2BaseTableScroll` cho bảng, `V2ProductPickerModal` chọn hàng (chặn trùng hàng trong 1 mã — cảnh báo, không thêm), `V2BaseFile` nhiều file, `V2BaseSelect` multi cho công ty/phòng ban/nhóm KH (phòng ban lọc theo công ty đã chọn, từ `/form-options`), vee-validate mọi ô bắt buộc (rule spec §6) + map lỗi 422 BE về đúng ô (`combo_campaigns.0.products.1.max_qty`…), `unsavedChangesMixin` + `markFormSaved()`. Footer `V2Footer`: "Lưu" và "Lưu và gửi duyệt" (gọi store/update rồi `submit`). Sao chép: `add.vue?copy={id}` nạp `/{id}/copy`. Vào edit khi `!can_edit` ⇒ chuyển về chi tiết. Lưu xong → danh sách.

- [x] Step 1: Dựng form. Playwright: tạo CTKM 2 mã (1 Đơn lẻ, 1 Combo) + 1 nhóm hàng tặng theo CTKM, bấm Lưu trống ⇒ mọi ô bắt buộc đỏ cùng lúc; nhập tên mã trùng ⇒ lỗi đỏ đúng ô; lưu thành công ⇒ về danh sách; kiểm DB cây khớp; sửa + sao chép. Chụp + XEM ảnh.
- [x] Step 2: Commit `feat(ctkm): FE form tạo/sửa/sao chép`.

### Task 7: FE chi tiết + duyệt / từ chối / gia hạn / tạm dừng / in

**Files:**
- Create: `pages/finance/promotion-programs/_id/index.vue`, `components/finance/promotion-program/{ExtendModal,RejectModal}.vue`, print component dùng `this.$printPreview` (skill `print-page` mục 0/0a)

Chi tiết = form chỉ đọc + tiêu đề có badge trạng thái (`buildStatusTitle`), khối lịch sử phiếu duyệt, `V2Footer` với đúng hành động như danh sách (cờ BE). Duyệt/Từ chối/Tạm dừng qua `this.$confirm`; Từ chối bắt buộc lý do; Gia hạn popup `V2BaseModal` (Hạn mới*, File*, Ghi chú) báo đỏ dưới ô. Xong thao tác → danh sách. Icon nút không `mr-1`.

- [x] Step 1: Dựng. Playwright 2 tài khoản (người tạo + người duyệt cùng công ty; tự gán quyền local): gửi duyệt → người duyệt thấy tab Chờ duyệt + chuông → duyệt → báo giá HRM chọn được CTKM; từ chối → người tạo sửa gửi lại; gia hạn → duyệt → hạn mới; tạm dừng/tiếp tục; In 1 CTKM + in danh sách. Chụp + XEM ảnh, so bản in với ERP.
- [x] Step 2: Commit `feat(ctkm): FE chi tiết + duyệt/gia hạn/in`.

### Task 8: ERP — trỏ menu sang HRM

**Files:**
- Modify: `TanPhatDev/resources/views/layouts/topmenubar.blade.php:834` và `:930` — `href="{{ rtrim(config('app.hrm_url_FE'), '/') . '/finance/promotion-programs' }}" target="_blank" rel="noopener"`, nhãn "Chương trình khuyến mại (HRM)" (khuôn dòng "Phiếu tính giá (HRM)" ngay trên).

- [x] Step 1: Sửa 2 dòng, render blade kiểm link (khuôn trang tĩnh trong memory nếu cần). Commit `feat(ctkm): menu ERP trỏ màn CTKM HRM`.

### Task 9: Hoàn tất

- [x] Chạy toàn bộ `Modules/Finance/Tests/Feature/PromotionProgram*Test.php` + test KM báo giá/HĐ có sẵn (`Modules/Assign/Tests/Feature/ContractPromotion*Test.php`) → PASS.
- [x] Review toàn nhánh (reviewer mới). Sửa Important.
- [x] Dọn dữ liệu test, đóng browser Playwright, giữ server dev 8002/3000.
- [x] Cập nhật STATUS + checkpoint dưới đây; ghi chú deploy: migrate 2 bảng, catalog-sync (mã approve mới + platform hrm), cấp quyền ở `/admin/roles`, deploy ERP sau HRM.

### Checkpoint — 01/12/2026 (chiều)
Vừa hoàn thành: Task 1-9. api `6c2e62456..8a5c3aa7f` (31 test xanh), client `78b4ea19e..89e19938a`, ERP `0bd6835e78..647f851515`.
Playwright 2 tài khoản đạt (tạo nháp → gửi duyệt → duyệt → tạm dừng → lịch sử → in → nhân bản). Review toàn nhánh: 0 Critical,
3 Important + 1 Minor nâng cấp đã sửa kèm test.
Đang làm dở: —
Bước tiếp theo: user quyết push nhánh / merge (gop_db hay develop). Còn lại các minor hoãn (xem dưới).
Blocked:

Minor hoãn (review 01/12): thiếu rule `exists` hàng/ĐVT/công ty/phòng ban/nhóm KH (lỗi về toast thay vì ô) · file S3 mồ côi khi lưu lỗi
sau upload · mã KM đổi sau mỗi lần sửa nháp · lịch sử Cập nhật luôn có dòng "Cập nhật danh sách mã KM" · phiếu treo khi ERP tự duyệt
mà người duyệt bấm Từ chối · `per_page` không trần · màn chi tiết gọi API danh sách để lấy can_create · chọn file mới không bật cảnh
báo chưa lưu · component con push/splice thẳng vào prop.
Chưa thử được ở local: gửi Gia hạn kèm file thật (upload S3 công ty) — thử trên dev.

### Checkpoint — 02/12/2026 09:10
Vừa hoàn thành: user duyệt "cho lên dev" ⇒ push nhánh `khai-bao-ctkm` cả 3 repo + đưa lên dev: api merge vào `develop` `bf460b248` (xung đột nhỏ `NotificationMeta.php` — giữ cả 2 dòng, 31/31 test CTKM vẫn xanh), client merge `develop` `6de80f72c` (không xung đột), ERP chỉ cherry-pick commit đổi 2 link menu lên `develop_02` `66427525b5` (không kéo 24 commit gop_db khác).
Đang làm dở: —
Bước tiếp theo: deploy dev (migrate 2 bảng, `permission:catalog-sync`, cấp `sale.khuyen_mai.manage`/`.approve` ở /admin/roles, ERP deploy sau HRM) rồi test trên dev; chưa lên gop_db.
Blocked:

### Checkpoint — 03/12/2026 14:30
Vừa hoàn thành:
- [x] 03/12/2026 — Xử lý giao diện form CTKM: ô nhập "Mua đủ" của mốc khuyến mại cao bất thường (~44px) do kế thừa `line-height: 30px` của dòng chữ "Mốc 1: Mua đủ … thì nhận:" ⇒ đặt lại line-height cho khối ô số lượng, về 27.5px (cỡ `sm`). `CheckpointEditor.vue`, nhánh `df516b98c`, develop `824e9accb` (đã push). Kiểm bằng ảnh chụp.
- [x] 03/12/2026 — Xử lý giao diện form CTKM: nút "Chọn tệp" dài nửa màn hình ⇒ thu vừa chữ (~98px, chỉ trong form CTKM); nút "Thêm mã khuyến mại" / "Thêm nhóm hàng tặng" dí sát viền trên ⇒ bỏ `mb-2`. `PromotionProgramForm.vue`, nhánh `cd98ebcc7`, develop `9dde8ac89` (đã push).
- [x] 03/12/2026 — File đính kèm CTKM làm lại theo khuôn chung (user: "nhiều chỗ xử lý đẹp rồi sao màn này làm tệ thế"): chọn file là tải lên ngay (endpoint mới `upload-attachment` + endpoint lấy dung lượng file), Lưu / Gia hạn gửi danh sách URL thay vì file, Sửa thay cả danh sách nên gỡ được file đã lưu, lịch sử ghi "Thêm/Gỡ N file"; dữ liệu vẫn lưu dạng chuỗi như ERP. Giao diện: Ghi chú nửa trái thẳng cột Tên chương trình, ô file gọn nửa phải (nhãn ⓘ + nút "+" + bảng nhỏ STT · File · Dung lượng · Xem trước / Tải xuống / Xóa), component mới `PromotionAttachmentField.vue` dùng chung cho popup Gia hạn. 34/34 test CTKM xanh; thử Tạo mới (tải file), Chi tiết CTKM 508, popup Gia hạn. Develop: api `32f93949b`, client `ab765ede8` (đã push, API phải deploy trước client).
Đang làm dở: —
Bước tiếp theo: thử trên dev luồng Lưu / Sửa CTKM có thêm + gỡ file (mới có test API). Nhánh `khai-bao-ctkm` chưa có 2 commit file đính kèm (đang đi sau develop) — làm tiếp trên nhánh thì kéo develop về.
Blocked:

## Ngày 04/12/2026 (@junfoke)
- [x] 04/12/2026 — Mở lại menu ERP "Chương trình khuyến mại" trên dev-erp (hoàn tác `66427525b` đã trỏ menu sang HRM) để ERP và HRM chạy song song khi test. ERP `0eb3fe8a3b` (develop_02, đã push). Chi tiết: `erp/.plans/erp-chuong-trinh-khuyen-mai/plan.md`.
- [x] 04/12/2026 — Xuất TC màn CTKM phía ERP (phần khai báo, 67 ca): `erp/.plans/erp-chuong-trinh-khuyen-mai/testcase - Chuong trinh khuyen mai (khai bao).xlsx`.

## Ngày 05/12/2026 (@junfoke)
- [x] 05/12/2026 — Lỗi #12478: màn Tạo / Sửa chương trình khuyến mại — thêm placeholder cho mọi ô nhập (tên chương trình, ghi chú, tên mã KM, các ô SL, mốc "Mua đủ"); hiện Người tạo + ngày giờ tạo ở góc phải khối Thông tin chung; đổi nhãn trạng thái "Tạm dừng" thành **"Chưa áp dụng"** cho khớp ERP (ô chọn, danh sách, xuất file; nút thao tác vẫn là Tạm dừng / Tiếp tục); File đính kèm tách thành khối riêng dùng chung `V2BaseAttachmentSection` như các màn khác (bỏ ô file nhỏ cạnh Ghi chú, Ghi chú rộng hết hàng); Lưu nháp chỉ bắt buộc Tên chương trình, Gửi duyệt vẫn kiểm đủ (kể cả bấm Gửi duyệt ở cột Hành động — báo "Chương trình chưa nhập đủ thông tin, vui lòng Sửa để bổ sung trước khi gửi duyệt."); thêm nút "Lưu và tiếp tục" ở màn Tạo. Kiểm trên dữ liệu cũ: bước kiểm đủ khi gửi duyệt qua 29/30 CTKM đã duyệt (id 480 trùng tên mã KM, chỉ bị chặn nếu gửi duyệt lại).
- [x] 05/12/2026 — Lỗi #12485: chi tiết CTKM chỉ giữ 1 khối Lịch sử (bỏ bảng "Lịch sử phiếu duyệt"; gửi / duyệt / từ chối kèm lý do / gia hạn đã ghi ở khối Lịch sử). Ý "HRM thiếu 2 chức năng Sửa, Gia hạn": **không sửa** — điều kiện hiện nút giống ERP (chỉ người tạo; Sửa khi chưa duyệt và không có phiếu chờ duyệt; Gia hạn khi đã duyệt), dòng QA khoanh "Tesst 001" đang Chờ duyệt nên không có 2 nút là đúng; đã soạn ghi chú gửi QA.
- [x] 05/12/2026 — Lỗi #12491: popup Gia hạn đổi sang khối File đính kèm chung + nới cỡ `md` → `lg` (cột STT / Dung lượng bị bẻ chữ), ô Ghi chú có placeholder; popup xác nhận Tạm dừng nút đỏ + icon tạm dừng (thay icon thùng rác); popup Từ chối bỏ "(tối đa 1000 ký tự)" trong placeholder; nút Từ chối ở chi tiết đổi đỏ đặc; cột Ghi chú tab Chờ duyệt hiện ghi chú của chương trình với phiếu "Duyệt chương trình".
  - #12478 + #12485 + #12491 chung 1 commit, đã push `develop`: api `8923833cc`, client `b33857854`. Lúc push API xung đột `ComboCategory.php` với commit #12480 của đồng nghiệp (`08a76ab21`, đổi màu trạng thái) ⇒ giữ chữ "Chưa áp dụng" + màu `#F59E0B` của đồng nghiệp, test API CTKM vẫn xanh.
- [x] 05/12/2026 — Tính năng #12492: tab Chờ duyệt CTKM thêm khung lọc giống tab chính — ô tìm nhanh (tên chương trình, tên / mã KM), Loại phiếu (Duyệt chương trình / Gia hạn), Người gửi, Ngày gửi (khoảng ngày), Thời gian hiệu lực (giao với khoảng chọn). Đổi ô chọn / ngày tải lại ngay, ô tìm nhanh chỉ tìm khi bấm Tìm kiếm / Enter, Làm mới xoá hết và tải lại 1 lần. Sửa `PendingRequestsTab.vue`, `PromotionProgramListService.php`, `PromotionProgramController.php`. Kiểm: 8 ca lọc đúng (tạo tạm 2 phiếu chờ duyệt, giả lập quyền duyệt trong tinker), giao diện khung lọc + gửi tham số trên trình duyệt; chưa xem bảng có phiếu thật trên màn (TK test không có công ty đang thao tác). Đã push `develop`: api `f1c005e57`, client `a8634890e` (API và client phải lên cùng nhau).

## Ngày 07/12/2026 (@junfoke)
- [x] 07/12/2026 — Lỗi #12494: CTKM — ô số lượng nhập 0 báo đỏ "Không được nhỏ hơn 1." (kể cả Lưu nháp); SL được tặng vượt SL giới hạn báo "SL được tặng không được lớn hơn SL giới hạn." (chặn cả giao diện lẫn API — quy tắc mới theo QA, ERP không có); lịch Từ ngày không cho chọn ngày quá khứ, Đến ngày không cho chọn ngày quá khứ / trước Từ ngày; ô Trạng thái bỏ nút × (vẫn trống thì Gửi duyệt báo "Bắt buộc phải chọn"); nhãn giữ "Chưa áp dụng" như user chốt. Đã push develop: api `25dc8d17d`, client `38416af82`.
- [x] 07/12/2026 — Lỗi #12507: thêm `*` đỏ cho các cột bắt buộc (ĐVT, SL mua/combo, SL giới hạn, SL được tặng, "Mốc: Mua đủ"); nhãn Công ty / Khách hàng / Phòng ban áp dụng có `*` khi chọn "Chọn…"; thêm placeholder cho dropdown phạm vi, "Chọn mã khuyến mại", "Chọn ĐVT". Xem ảnh màn Thêm mới (placeholder "Chọn ĐVT" chưa thấy trên ảnh vì form test chưa có dòng hàng). **Chưa commit** (worktree develop hrm-client).
- [x] 07/12/2026 — Hỗ trợ giải thích vì sao màn CTKM (và màn Đăng ký khách hàng) có 2 tab: bước duyệt là nghiệp vụ mới chỉ HRM có — ERP CTKM tự bấm Duyệt ngay trong form, gia hạn lưu là có hiệu lực, không có màn duyệt nào để port. Hiện 2 loại phiếu (`promotion_program_requests`, `customer_register_requests`) chỉ vào được qua tab / thông báo, **chưa có** trong hộp thư duyệt chung `/approval-center/inbox` (module anh Cường merge develop 30/11, sau khi 2 màn làm xong). Đã lên phương án: thêm `PromotionProgramRequestDefinition` + `CustomerRegisterRequestDefinition` vào `Modules/ApprovalCenter/Definitions/Sale/`, gắn `SyncsApprovalInbox` + gọi `ApprovalInboxService::scheduleSync()` sau các `->update()` duyệt / từ chối (~5 chỗ), kiểm `approval-inbox:verify`, giữ nguyên 2 tab. Chưa làm.
  - [ ] Chờ user chốt: có thêm 2 mục vào `Config/menu_map.php` không; duyệt nhanh (đề xuất chưa bật); số Redmine / nhánh `task_<id>`.
  - [ ] Phát hiện lệch nhỏ (chưa sửa): `notifyBgd` của phiếu đăng ký KH gửi người có quyền ở mọi công ty, nút duyệt chỉ cho người đứng đúng công ty của phiếu.

## Ngày 08/12/2026 (@junfoke)
- [x] 08/12/2026 — Lỗi #12507 (code 07/12: dấu `*` cột bắt buộc + placeholder ô chọn) đã commit + push `develop`: client `af3601d27`.
