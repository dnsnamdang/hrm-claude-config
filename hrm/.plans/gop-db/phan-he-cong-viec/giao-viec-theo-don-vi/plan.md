# Giao việc theo đơn vị (Vấn đề) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Thay luật "trưởng đơn vị (`*_lead_id`) tự phân công vấn đề" bằng 2 quyền thao tác "Giao việc cho nhân sự" cấp Bộ phận / Phòng ban đọc từ bảng quản lý phòng ban, kèm luật Thu hồi / Đổi người / Chuyển việc / Đóng theo khuôn Nhiệm vụ — BE + web + app.

**Architecture:** Một bộ luật dùng chung `WorkAssignScope` (không biết Issue/Task, chỉ nhận đơn vị + người) trả lời: ai tiếp nhận đơn vị · ai giao được · chọn được ai · phạm vi chuyển việc. `Issue` / `IssueService` / Request gọi vào nó thay cho `handlingLeadId()`; 2 API mới cho form và hộp bước web + app. Bước chuyển trạng thái vẫn do BE quyết (`allowed_next_statuses`), thêm khoá `action` để FE đặt nhãn nút.

**Tech Stack:** Laravel 8 (PHP 7.4/8.1), PHPUnit · Nuxt 2 / Vue 2, V2Base*, Playwright · Flutter (TPE_APP).

**Spec:** `HRM/docs/superpowers/specs/gop-db/2026-11-21-giao-viec-theo-don-vi-design.md` (đọc kèm; mã quyết định Q1–Q11, B1–B6 trỏ về bảng §3 của spec).

## Global Constraints

- Code tách từ **`origin/gop_db`** (hrm-api, hrm-client) và **`origin/develop`** (TPE_APP) — KHÔNG từ checkout `gop_db` local (chậm 437/365 commit). Nhánh + worktree + phạm vi hỏi user trước khi code (CLAUDE.md gốc "Đụng source code phải được user cho phép RÕ RÀNG").
- 2 mã quyền: `assign.giao_viec_nhan_su_bo_phan.assign`, `assign.giao_viec_nhan_su_phong_ban.assign` — `kind action`, `scopes []`. Kiểm theo mã, không bypass Super Admin.
- KHÔNG lùi từ bộ phận lên phòng (Q2b). Đơn vị không có người tiếp nhận ⇒ chặn cứng 422 (Q8).
- "Công ty hiện tại" = `\App\Support\CurrentCompany::id()`. Không dùng `mysql2`. `parts.part_lead_id` / `departments.department_lead_id` lưu `employees.id`.
- Câu lỗi nghiệp vụ (chép nguyên): `Bộ phận này chưa có người tiếp nhận — vui lòng giao đích danh` / `Phòng ban này chưa có người tiếp nhận — vui lòng giao đích danh` / `Người được chọn không thuộc đơn vị được giao` / `Bộ phận không thuộc phòng ban đã chọn` / `Đã phân công thì phải thu hồi trước khi đổi đơn vị xử lý`.
- FormRequest mới chỉ khai `rules()`; message chuẩn ở lang file. BE rethrow `ValidationException`. Cờ quyền FE fail-closed, FE chỉ đọc cờ / bước BE trả.
- Thông báo theo skill `notification-convention`, url `/assign/issues?open_issue={id}`, gửi qua `IssueService::notifyEmployees()`.
- Test chạm đường gửi thông báo PHẢI gọi `fakeNotify()` trước (rehearsal bắn push thật).
- Không commit/push khi user chưa bảo ([[khong-hoi-commit-user-tu-bao]]); các bước "Commit" dưới đây chỉ chạy khi user đã cho phép commit trong đợt code.

## Review Focus

1. **Người không quyền gọi thẳng API** (PATCH status `assigned`/`new`, `assignable-employees`) với vấn đề đơn vị khác ⇒ phải 422/403, không fail-open. → test ở Task 5, Task 7.
2. **Người được gán quản lý bộ phận nhưng chỉ có mã cấp Phòng ban** ⇒ thấy vấn đề cấp bộ phận nhưng KHÔNG phân công được. → test Task 2 + Task 6.
3. **Người đã nghỉ việc còn vai trò / dòng quản lý** ⇒ không tính là người tiếp nhận (không chặn nhầm "có người" khi thực tế không ai). → test Task 2.
4. **App bản cũ (build 113) gửi `status` + `assignee_id` + `handling_*` cùng lúc** ⇒ tạo được, lưu như Đích danh. → test Task 4.
5. **Danh sách nhiều dòng** gọi `isUnitAssigner()` từng dòng ⇒ không N+1 (đệm theo request). → test Task 2 (đếm truy vấn).

---

## File Structure

**hrm-api (nhánh tách từ `origin/gop_db`)**
- Modify `app/Support/Permissions/Catalog/assign.php` — 2 mã (Task 1)
- Create `Modules/Assign/Services/Assignment/WorkAssignScope.php` — bộ luật dùng chung (Task 2)
- Create `Modules/Assign/Database/Migrations/2026_11_27_000001_add_assigned_by_to_issues_table.php` (Task 3)
- Modify `Modules/Assign/Entities/Issue.php` — `$fillable`, `isUnitAssigner()`, `nextStatusTransitions()`, `canHandle()`, `canManageAttachments()`, bỏ `handlingLeadId/isHandlingLead/handlingLeadCache` (Task 3, 5, 9)
- Modify `Modules/Assign/Http/Requests/Issue/IssueStoreRequest.php`, `IssueUpdateRequest.php`, `IssueFieldUpdateRequest.php`, `IssueUpdateStatusRequest.php` (Task 4, 5)
- Modify `Modules/Assign/Services/IssueService.php` — store/update/updateField/changeStatus, `applyPermissionScope`, thông báo (Task 4–7)
- Create `Modules/Assign/Http/Controllers/Api/V1/WorkAssignController.php` + route (Task 8)
- Modify `Modules/Assign/Http/Controllers/Api/V1/IssueController.php` — `assignableEmployees` (Task 8)
- Modify `Modules/Assign/Transformers/IssueResource/DetailIssueResource.php` (Task 8)
- Create `Modules/Assign/Tests/Feature/Concerns/IssueTestHelpers.php` (Task 2) · `Modules/Assign/Tests/Feature/Assignment/WorkAssignScopeTest.php` (Task 2) · `Modules/Assign/Tests/Feature/Issue/IssueUnitAssignTest.php` (Task 4–8)
- Modify `Modules/Assign/Tests/Feature/Issue/IssueV2ApiTest.php` — sửa ca trưởng đơn vị (Task 9)

**hrm-client (nhánh tách từ `origin/gop_db`)**
- Modify `components/assign/issue/panel/IssueForm.vue` (Task 10)
- Modify `components/assign/issue/panel/IssueStepModal.vue`, `IssuePanel.vue`, `IssueDetailTab.vue`, `issuePanelHelpers.js` (Task 11)
- Modify/Create `HRM/e2e/tests/assign/issue-panel-v2.spec.ts`, `HRM/e2e/tests/assign/issue-unit-assign.spec.ts` (Task 12)

**TPE_APP (nhánh tách từ `origin/develop`)**
- Modify `app/lib/ui/work/issue/work_issue_form_page.dart`, `work_issue_detail_page.dart`, `app/lib/ui/work/work_models.dart`, `.../app_server/work_api_service.dart` (Task 13, 14)

**Tài liệu (không phải source):** `HRM/.plans/gop-db/phan-he-cong-viec/giao-viec-theo-don-vi/danh-sach-cap-quyen.xlsx` (Task 15)

---

### Task 1: Khai 2 mã quyền

**Files:**
- Modify: `hrm-api/app/Support/Permissions/Catalog/assign.php` (đặt cạnh `assign.trien_khai_task.approve`)
- Test: `hrm-api/Modules/Assign/Tests/Feature/Assignment/WorkAssignScopeTest.php`

**Interfaces:**
- Produces: hằng `WorkAssignScope::CODE_PART = 'assign.giao_viec_nhan_su_bo_phan.assign'`, `WorkAssignScope::CODE_DEPARTMENT = 'assign.giao_viec_nhan_su_phong_ban.assign'` (khai ở Task 2; Task 1 chỉ cần chuỗi mã).

- [x] **Step 1: Test**
```php
public function test_hai_ma_quyen_ton_tai_sau_sync()
{
    foreach (['assign.giao_viec_nhan_su_bo_phan.assign', 'assign.giao_viec_nhan_su_phong_ban.assign'] as $code) {
        $this->assertNotNull(DB::table('permissions')->where('code', $code)->whereNull('deprecated_at')->value('id'), $code);
    }
}
```
- [x] **Step 2:** `php vendor/bin/phpunit --filter test_hai_ma_quyen_ton_tai_sau_sync` → FAIL (chưa có mã).
- [x] **Step 3:** Thêm 2 mục theo spec §5.1 (tên: `Giao việc (Nhiệm vụ/Vấn đề) cho nhân sự — cấp Bộ phận` / `— cấp Phòng ban`, `subsystem_group` "Văn phòng số", `subsystem` "Công việc", `feature` "Nhiệm vụ", `kind` `action`, `scopes []`, `depends_on []`, `platforms ['hrm']`, `legacy []`). Đọc skill `permission-seeder` trước.
- [x] **Step 4:** `php artisan permission:catalog-sync` **trên DB local đã được user cho phép** (hỏi tên DB) → rồi chạy lại test → PASS.
- [x] **Step 5: Commit** `feat(assign): 2 mã quyền giao việc cho nhân sự theo cấp bộ phận / phòng ban`

### Task 2: Bộ luật `WorkAssignScope`

**Files:**
- Create: `hrm-api/Modules/Assign/Services/Assignment/WorkAssignScope.php`
- Create: `hrm-api/Modules/Assign/Tests/Feature/Concerns/IssueTestHelpers.php` — chuyển `makeIssue`, `loginAs`, `fakeNotify`, `sentIssueNotes` từ `IssueV2ApiTest` sang trait (IssueV2ApiTest `use` lại, xoá bản private); thêm `makeReceiver(int $companyId, string $code, ?int $departmentId, array $partIds = [], bool $allDepartment = false): int` = `actWith($companyId, [$code => 0])` + 1 dòng `employee_manage_departments` (`employee_id`, `company_id`, `department_id`, `part_ids` = implode(','), `all_department`).
- Test: `hrm-api/Modules/Assign/Tests/Feature/Assignment/WorkAssignScopeTest.php`

**Interfaces:**
- Produces (static, đệm theo request bằng `app()->scoped('assign.work_assign_scope_cache', …)` như `Issue::handlingLeadCache`):
  - `const CODE_PART`, `const CODE_DEPARTMENT`
  - `receivers(int $departmentId, ?int $partId): int[]` — employees.id, sắp tăng, chỉ `employee_infos.status = 1`. Bộ phận: `PermissionChecker::holders(CODE_PART, 'api', $companyId)` ∩ người có `$partId` trong `managePartIdsOf($id, $companyId)`; Phòng (partId null): `holders(CODE_DEPARTMENT, …)` ∩ người có `$departmentId` trong `manageDepartmentIdsOf(...)`. `$companyId` lấy từ `parts.company_id` / `departments.company_id`.
  - `canAssign(int $employeeId, int $departmentId, ?int $partId): bool` = `in_array($employeeId, receivers(...))`
  - `candidates(int $departmentId, ?int $partId): int[]` — NV đang làm: có partId ⇒ `employee_infos.part_id = partId`; không ⇒ `employee_infos.department_id = departmentId`.
  - `transferUnitOf(?int $departmentId, ?int $partId, int $assigneeId): array{0:int,1:?int}` — có đơn vị ⇒ trả lại; không ⇒ `[info.department_id, info.part_id]` của người nhận (có part ⇒ đơn vị bộ phận, không ⇒ phòng).
  - `managedUnits(int $employeeId, int $companyId): array{parts:int[], departments:int[]}` — parts chỉ khi có CODE_PART, departments chỉ khi có CODE_DEPARTMENT (dùng cho danh sách, Task 6).
  - `flush(): void` (test).

- [x] **Step 1: Tests** (công ty, phòng, bộ phận lấy từ DB local như hằng `LEAD_DEPT`/`LEAD_PART` của IssueV2ApiTest)
```php
test_bo_phan_chi_tinh_nguoi_co_ma_cap_bo_phan_va_quan_ly_dung_bo_phan()   // A: CODE_PART + part P ⇒ có; B: CODE_PART + part khác ⇒ không; C: CODE_DEPARTMENT + dept D + part_ids P ⇒ KHÔNG
test_phong_chi_tinh_ma_cap_phong_ban_va_quan_ly_dung_phong()              // D: CODE_DEPARTMENT + dept D ⇒ có; E: CODE_PART + dept D ⇒ không
test_khong_lui_len_phong_khi_bo_phan_khong_co_ai()                        // chỉ có D-holder ⇒ receivers(D, P) === []
test_co_quan_ly_tat_ca_phong_ban_tinh_moi_don_vi()                        // all_department = 1 + CODE_PART ⇒ có ở mọi P của công ty
test_nguoi_da_nghi_khong_tinh()                                           // set employee_infos.status = 0 ⇒ không có
test_candidates_bo_phan_va_phong()                                        // P ⇒ chỉ NV part P; D ⇒ mọi NV dept D (gồm bộ phận con)
test_transfer_unit_cua_van_de_dich_danh_theo_bo_phan_roi_phong()
test_receivers_goi_lap_khong_ban_them_truy_van()                          // DB::enableQueryLog; gọi 20 lần cùng đơn vị ⇒ số truy vấn = lần đầu
```
- [x] **Step 2:** chạy `php vendor/bin/phpunit Modules/Assign/Tests/Feature/Assignment/WorkAssignScopeTest.php` → FAIL.
- [x] **Step 3:** Viết class theo Interfaces.
- [x] **Step 4:** chạy lại → PASS; chạy `IssueV2ApiTest` → vẫn PASS (chỉ chuyển helper).
- [x] **Step 5: Commit** `feat(assign): bộ luật WorkAssignScope dùng chung giao việc theo đơn vị`

### Task 3: Cột `issues.assigned_by`

**Files:**
- Create: `hrm-api/Modules/Assign/Database/Migrations/2026_11_27_000001_add_assigned_by_to_issues_table.php` (`unsignedBigInteger('assigned_by')->nullable()->after('assignee_id')->index()`; down drop index + cột)
- Modify: `hrm-api/Modules/Assign/Entities/Issue.php` — `$fillable` thêm `assigned_by`; quan hệ `assignedBy()` → `Employee`.

- [x] **Step 1:** `php artisan migrate --pretend --path=Modules/Assign/Database/Migrations/2026_11_27_000001_add_assigned_by_to_issues_table.php` → xem SQL.
- [x] **Step 2:** **Hỏi user** (nêu tên file · DB đích · thêm 1 cột + index) → chạy đúng bản đó bằng `--path`.
- [x] **Step 3:** `php artisan migrate:status | grep assigned_by` → Ran.
- [x] **Step 4: Commit** `feat(assign): issues.assigned_by — người phân công gần nhất`

### Task 4: Tạo / sửa vấn đề — đối tượng xử lý, trạng thái suy, chặn cứng

**Files:**
- Modify: `IssueStoreRequest.php`, `IssueUpdateRequest.php`, `IssueFieldUpdateRequest.php` (trường `handling_department_id`/`handling_part_id`), `IssueService::store/update/updateField`
- Test: `hrm-api/Modules/Assign/Tests/Feature/Issue/IssueUnitAssignTest.php`

**Interfaces:**
- Consumes: `WorkAssignScope::receivers()`.
- Produces: khi lưu, `assigned_by` = người tạo nếu có `assignee_id`.

- [x] **Step 1: Tests**
```php
test_tao_dich_danh_ra_da_phan_cong_va_bo_qua_phong_ban_gui_kem()   // payload app cũ: status=new + assignee + handling_* ⇒ 200, status 'assigned', handling_* null, assigned_by = CREATOR
test_tao_giao_phong_ban_ra_moi_ghi_nhan()                          // receiver có sẵn ⇒ status 'new', assignee null
test_tao_giao_bo_phan_khong_co_nguoi_tiep_nhan_422()               // errors.handling_part_id[0] === 'Bộ phận này chưa có người tiếp nhận — vui lòng giao đích danh'
test_tao_giao_phong_khong_co_nguoi_tiep_nhan_422()                 // errors.handling_department_id[0] === 'Phòng ban này chưa có người tiếp nhận — vui lòng giao đích danh'
test_bo_phan_khong_thuoc_phong_422()                               // 'Bộ phận không thuộc phòng ban đã chọn'
test_doi_don_vi_khi_da_phan_cong_422()                             // PATCH field handling_department_id ⇒ 'Đã phân công thì phải thu hồi trước khi đổi đơn vị xử lý'
test_doi_don_vi_sang_don_vi_khong_co_nguoi_tiep_nhan_422()
```
- [x] **Step 2:** chạy → FAIL.
- [x] **Step 3:** Request: bỏ rule `status`; `handling_department_id` required khi không có `assignee_id`; closure kiểm bộ phận thuộc phòng + `receivers()` rỗng (lỗi gắn vào `handling_part_id` khi có bộ phận, ngược lại `handling_department_id`). Service store: có `assignee_id` ⇒ `handling_*` = null, `status` = `assigned`, `assigned_by` = auth; không ⇒ `status` = `new`. updateField/update đổi đơn vị: chỉ khi `assignee_id` null, kiểm `receivers()`.
- [x] **Step 4:** chạy `IssueUnitAssignTest` + `IssueV2ApiTest` → PASS (sửa 2 ca cũ `test_post_co_nguoi_phu_trach_thi_da_phan_cong` / `test_post_chi_phong_ban_thi_moi_ghi_nhan` cho đúng luật mới nếu lệch).
- [x] **Step 5: Commit** `feat(issue): đối tượng xử lý + chặn đơn vị chưa có người tiếp nhận`

### Task 5: Bước chuyển — Phân công / Đổi người / Thu hồi / Chuyển việc / Đóng

**Files:**
- Modify: `Issue.php` (`isUnitAssigner()`, `nextStatusTransitions()`, `getAllowedNextStatuses()`, `canHandle()`, `canManageAttachments()`, `REASSIGNABLE_STATUSES`), `IssueUpdateStatusRequest.php`, `IssueService::changeStatus`
- Test: `IssueUnitAssignTest.php`

**Interfaces:**
- Consumes: `WorkAssignScope::canAssign/candidates/transferUnitOf`.
- Produces:
  - `Issue::isUnitAssigner(): bool` (false khi `handling_department_id` null).
  - `Issue::isNotStarted(): bool` = `status === assigned` hoặc (`status === new` && `assignee_id`).
  - `nextStatusTransitions(): array<string, array{requires:?string, action:string}>` — `action ∈ {assign, reassign, recall, transfer, start, resolve, approve, reject, reopen, close}`; `getAllowedNextStatuses()` trả thêm khoá `action` mỗi phần tử. **Đổi kiểu trả về** ⇒ sửa mọi chỗ gọi `array_key_exists($status, nextStatusTransitions())` (changeStatus, IssueUpdateStatusRequest).
  - `Issue::assigneeCandidatesFor(int $actorId): int[]|null` — null = toàn công ty (vấn đề đích danh, người tạo).
- Bảng luật: spec §5.5 (Giao = người tạo hoặc `isUnitAssigner()`; Thu hồi chỉ người tạo; Chuyển việc = người phụ trách và KHÔNG phải Giao (B4); khoá đổi người khi đã nhận; Đóng = người tạo hoặc người phụ trách, `requires reason` luôn).
- `REASSIGNABLE_STATUSES = [assigned, reopened]`.

- [x] **Step 1: Tests**
```php
test_nguoi_co_ma_bo_phan_phan_cong_van_de_bo_phan()                 // 200, assignee = NV part P, assigned_by = receiver
test_phan_cong_nguoi_ngoai_don_vi_422()                              // errors.assignee_id[0] === 'Người được chọn không thuộc đơn vị được giao'
test_ma_cap_phong_ban_khong_phan_cong_van_de_cap_bo_phan()           // 422 MSG_INVALID_TRANSITION
test_nguoi_khong_quyen_khong_phan_cong_duoc()                         // OTHER ⇒ 422
test_truong_don_vi_theo_lead_id_khong_con_quyen_tu_dong()            // LEAD (242) không có mã ⇒ 422
test_doi_nguoi_khi_chua_nhan_boi_nguoi_co_quyen()
test_khoa_doi_nguoi_khi_dang_xu_ly()                                 // in_progress ⇒ 422 cho cả người tạo
test_thu_hoi_chi_nguoi_tao()                                         // receiver ⇒ 422; creator ⇒ status new, assignee null
test_nguoi_phu_trach_chuyen_viec_trong_pham_vi()                     // action 'transfer'; assigned_by giữ nguyên
test_nguoi_phu_trach_chuyen_viec_ngoai_pham_vi_422()
test_nguoi_vua_giao_vua_phu_trach_chi_co_doi_nguoi()                 // allowed_next_statuses: có action 'reassign', không có 'transfer'
test_dong_bat_buoc_ly_do_ca_nguoi_tao_va_nguoi_phu_trach()           // thiếu reason ⇒ 422; có ⇒ closed, closed_reason lưu
test_nguoi_co_quyen_don_vi_khong_dong_duoc()
test_moi_ghi_nhan_co_san_nguoi_phu_trach_xu_nhu_chua_nhan()          // dữ liệu cũ status new + assignee ⇒ có reassign + start
```
- [x] **Step 2:** chạy → FAIL.
- [x] **Step 3:** Cài theo Interfaces. Request `assigned`: `assignee_id` thuộc `assigneeCandidatesFor(auth)` (null ⇒ chỉ `exists`); bước `new` (thu hồi): không cần trường; `closed`: `reason` required. changeStatus: thu hồi ⇒ `assignee_id = null`, `syncIssueOrgUnits`, `cancelPending` đề nghị gia hạn; phân công / đổi người ⇒ `assigned_by = auth`; chuyển việc ⇒ giữ `assigned_by`.
- [x] **Step 4:** chạy cả `IssueUnitAssignTest` + `IssueV2ApiTest` → PASS (ca cũ trái luật mới — vd `test_doi_nguoi_khi_da_hoan_thanh_bi_chan`, `test_dong_luu_ly_do`, `test_body_cu_status_reason_van_chay` — sửa theo spec, ghi lý do trong docblock ca).
- [x] **Step 5: Commit** `feat(issue): phân công / đổi người / thu hồi / chuyển việc theo quyền giao việc`

### Task 6: Danh sách — thấy vấn đề của đơn vị mình

**Files:** Modify `IssueService::applyPermissionScope()` (thay 2 mệnh đề `part_lead_id` / `department_lead_id`) · Test `IssueUnitAssignTest.php`

**Interfaces:** Consumes `WorkAssignScope::managedUnits(auth, CurrentCompany::id())`.

- [x] **Step 1: Tests** (gọi `stripIssueListScope()` trước — không có quyền Xem danh sách)
```php
test_ma_bo_phan_thay_van_de_bo_phan_minh_ke_ca_sau_phan_cong()
test_ma_phong_ban_thay_van_de_cap_bo_phan_trong_phong()              // xem được nhưng (Task 5) không phân công
test_truong_don_vi_lead_id_khong_quyen_khong_con_thay()
test_nguoi_khong_quyen_khong_thay()
```
- [x] **Step 2–4:** FAIL → cài (`orWhereIn('issues.handling_part_id', parts)`, `orWhereIn('issues.handling_department_id', departments)` chỉ khi mảng khác rỗng) → PASS cả 2 file test.
- [x] **Step 5: Commit** `feat(issue): danh sách theo quyền giao việc thay trưởng đơn vị`

### Task 7: Thông báo

**Files:** Modify `IssueService` — thay `notifyHandlingDepartmentLead()` bằng `notifyUnitReceivers(Issue $issue, string $action, array $lead)`; thêm báo cho Thu hồi / Đổi người / Chuyển việc · Test `IssueUnitAssignTest.php`

**Interfaces:** Consumes `WorkAssignScope::receivers()`, `assigned_by`.

| Sự kiện | Người nhận (trừ người bấm) |
|---|---|
| Tạo / đổi đơn vị, chưa có người | mọi `receivers(đơn vị)` |
| Thu hồi | người bị thu hồi + `receivers(đơn vị)` nếu có đơn vị |
| Phân công | người phụ trách mới |
| Đổi người | người mới + người bị thay + `receivers(đơn vị)` |
| Chuyển việc | người mới + `assigned_by` (null ⇒ người tạo) + `receivers(đơn vị)` |

- [x] **Step 1: Tests** (`fakeNotify()` + `sentIssueNotes()`)
```php
test_tao_giao_don_vi_bao_moi_nguoi_tiep_nhan()                // 2 receiver ⇒ cả 2 có note action 'Tạo mới'
test_thu_hoi_bao_nguoi_bi_thu_hoi_va_nguoi_tiep_nhan()
test_doi_nguoi_bao_nguoi_moi_nguoi_cu_va_nguoi_tiep_nhan()
test_chuyen_viec_bao_nguoi_giao_viec_va_nguoi_moi()           // assigned_by = receiver ⇒ receiver nhận; assigned_by null ⇒ người tạo nhận
test_nguoi_bam_khong_tu_nhan_thong_bao()
```
- [x] **Step 2–4:** FAIL → cài → PASS (sửa `test_giao_xu_ly_bao_nguoi_phu_trach_moi_khi_tao_va_khi_phan_cong` nếu lệch).
- [x] **Step 5: Commit** `feat(issue): thông báo người tiếp nhận đơn vị, thu hồi, chuyển việc`

### Task 8: API cho form + hộp bước, cờ chi tiết

**Files:**
- Create `Modules/Assign/Http/Controllers/Api/V1/WorkAssignController.php` — `receivers(Request)`; route `GET /assign/work-assign/receivers` (trong group `auth:api`)
- Modify `IssueController` — `assignableEmployees(Issue $issue)`; route `GET /assign/issues/{issue}/assignable-employees` (đặt trước `/{issue}`); gọi `IssueAccess::assertView`
- Modify `DetailIssueResource` — thêm `is_unit_assigner`; giữ `is_handling_lead` = cùng giá trị (app cũ)
- Test `IssueUnitAssignTest.php`

**Interfaces:**
- `GET assign/work-assign/receivers?department_id=&part_id=` ⇒ `{data: [{id, name}]}` (name = `employeeOptionLabel()`); `department_id` required, `part_id` thuộc phòng, phòng thuộc `CurrentCompany::id()` (422 nếu không).
- `GET assign/issues/{issue}/assignable-employees` ⇒ `{data: [{id, name}]}` = `assigneeCandidatesFor(auth)` (null ⇒ NV đang làm của công ty); người không có bước assign/reassign/transfer ⇒ 403.

- [x] **Step 1: Tests**
```php
test_api_receivers_tra_dung_nguoi_va_rong_khi_khong_co()
test_api_receivers_bo_phan_khac_phong_422()
test_api_assignable_employees_theo_nguoi_bam()                // receiver ⇒ NV part P; assignee chuyển việc ⇒ NV cùng phạm vi
test_api_assignable_employees_nguoi_khong_lien_quan_403()
test_chi_tiet_tra_is_unit_assigner_va_action_tung_buoc()
```
- [x] **Step 2–4:** FAIL → cài → PASS.
- [x] **Step 5: Commit** `feat(issue): API người tiếp nhận + người chọn được, cờ is_unit_assigner`

### Task 9: Gỡ luật trưởng đơn vị + chạy toàn bộ test Vấn đề

**Files:** Modify `Issue.php` (xoá `handlingLeadId`, `isHandlingLead`, `handlingLeadCache`, `flushHandlingLeadCache`, `HANDLING_LEAD_CACHE`); `DetailIssueResource` `is_handling_lead` trỏ sang `isUnitAssigner()`; `IssueV2ApiTest` (xoá/viết lại `test_truong_don_vi_*`, ca đếm truy vấn dòng 1289)

- [x] **Step 1:** `git grep -n "handlingLeadId\|isHandlingLead\|HANDLING_LEAD" -- Modules app` → chỉ còn chỗ sẽ xoá.
- [x] **Step 2:** Xoá + sửa test.
- [x] **Step 3:** `php vendor/bin/phpunit Modules/Assign/Tests/Feature/Issue Modules/Assign/Tests/Feature/Assignment` → đọc dòng tổng kết: 0 failure, 0 error.
- [x] **Step 4:** `git grep -n "applyPermissionScope\|visibleQuery" -- Modules` → mở từng nơi gọi (tab GP / hạng mục, Việc của tôi, Agent) xác nhận không còn giả định trưởng đơn vị; ghi kết quả vào checkpoint.
- [x] **Step 5: Commit** `refactor(issue): bỏ luật trưởng đơn vị xử lý`

### Task 10: Web — form "Đối tượng xử lý"

**Files:** Modify `hrm-client/components/assign/issue/panel/IssueForm.vue`

**Interfaces:** Consumes `GET assign/work-assign/receivers`.

- Lựa chọn `f.target_mode ∈ {'unit','person'}` (không gửi BE), `V2BaseSegmented` như ô Mức độ ưu tiên (dòng ~145), nhãn `Phòng ban / Bộ phận` · `Đích danh nhân sự`, mặc định `unit`; Sửa ⇒ suy `handling_department_id ? 'unit' : 'person'`.
- `unit`: ô Phòng ban (bắt buộc) + ô Bộ phận (chỉ hiện khi phòng có bộ phận, tuỳ chọn); ẩn Người phụ trách + `V2BaseAssignToMe`. Đổi phòng/bộ phận ⇒ gọi receivers (debounce 300ms, huỷ request cũ) ⇒ rỗng: lỗi đỏ dưới ô (câu Global Constraints); có: dòng xám `#6b7280` "Sẽ gửi tới: A, B".
- `person`: ô Người phụ trách bắt buộc (`Tên - Mã phòng - Mã NV`), ẩn Phòng ban / Bộ phận.
- Đổi chế độ xoá giá trị chế độ kia; không gửi `status`.
- Bấm Lưu khi còn lỗi ⇒ mọi ô đỏ cùng lúc (form-validate).

- [x] **Step 1:** Mở `/assign/issues` bằng Playwright MCP (`http://127.0.0.1:3000`, tài khoản namdangit) **trên bản code mới** (hỏi user trước khi đổi checkout / restart server — [[hoi-truoc-khi-restart-server-user-dang-dung]]); chụp hiện trạng form.
- [x] **Step 2:** Sửa form.
- [x] **Step 3:** Đo bằng DOM: số ô hiện ở mỗi chế độ, text lỗi khi chọn đơn vị không có người tiếp nhận, payload POST (bắt request) không có `status`, `handling_*` null khi Đích danh.
- [x] **Step 4: Commit** `feat(issue-web): ô đối tượng xử lý + kiểm người tiếp nhận`

### Task 11: Web — hộp bước + nhãn nút

**Files:** Modify `IssueStepModal.vue`, `IssuePanel.vue`, `IssueDetailTab.vue`, `issuePanelHelpers.js`

**Interfaces:** Consumes `allowed_next_statuses[].action`, `GET assign/issues/{issue}/assignable-employees`.

- Nhãn nút theo `action`: `assign` "Phân công" · `reassign` "Đổi người phụ trách" · `transfer` "Chuyển người khác" · `recall` "Thu hồi" · `close` "Đóng" (chữ/màu/icon theo skill `button-convention`).
- `requires === 'assignee'` ⇒ options từ `assignable-employees` (gọi khi mở hộp, không ở mounted).
- `close` ⇒ lý do bắt buộc (BE trả `requires 'reason'`); `recall` ⇒ lý do tuỳ chọn.

- [x] **Step 1:** Tái hiện hiện trạng: mở panel 1 vấn đề `assigned` bằng tài khoản người tạo, đếm nút bước.
- [x] **Step 2:** Sửa.
- [x] **Step 3:** Đo DOM với 4 vai (người tạo, người có mã bộ phận, người phụ trách, người không liên quan): danh sách nút, số option trong hộp chọn người = số `assignable-employees`.
- [x] **Step 4: Commit** `feat(issue-web): bước thu hồi / đổi người / chuyển việc theo quyền giao việc`

### Task 12: E2E web

**Files:** Modify `HRM/e2e/tests/assign/issue-panel-v2.spec.ts`; Create `HRM/e2e/tests/assign/issue-unit-assign.spec.ts`

- Ca: tạo giao bộ phận không có người tiếp nhận ⇒ bị chặn; tạo giao bộ phận có người ⇒ "Mới ghi nhận"; người có mã bộ phận phân công trong đơn vị; người phụ trách chuyển việc; người tạo thu hồi; đóng thiếu lý do bị chặn; người không quyền không thấy nút (ca có quyền + không quyền — [[always-test-permission-cases]]). Role tạm cấp trên DB local được phép ([[local-dev-duoc-cap-quyen-de-test]]), gỡ + xoá cache khi xong.
- [x] **Step 1:** Viết ca.
- [x] **Step 2:** `cd HRM/e2e && PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH" npx playwright test issue-unit-assign issue-panel-v2` → đọc dòng tổng kết: không có "failed", không có "did not run".
- [x] **Step 3: Commit** (repo chứa e2e) `test(issue): e2e giao việc theo đơn vị`

### Task 13: App — form tạo / sửa

**Files:** Modify `TPE_APP/app/lib/ui/work/issue/work_issue_form_page.dart`, `work_models.dart`, `work_api_service.dart` (thêm `getWorkAssignReceivers(departmentId, partId)`)

- Khớp Task 10: chọn chế độ, ẩn/hiện ô, kiểm người tiếp nhận khi chọn đơn vị, bỏ ô Trạng thái và trường `status` trong body (dòng ~537), không gửi `handling_*` khi Đích danh. Theo `TPE_APP/CLAUDE.md`; nút tầm ngón cái, có icon.
- [x] **Step 1:** Mobile MCP (máy ảo, flavor tpeLocal) chụp form hiện tại.
- [x] **Step 2:** Sửa.
- [x] **Step 3:** Kiểm trên máy ảo: 2 chế độ, lỗi đơn vị không có người tiếp nhận, tạo được cả 2 kiểu (đối chiếu bản ghi DB local).
- [x] **Step 4: Commit** `feat(app-issue): đối tượng xử lý + kiểm người tiếp nhận`

### Task 14: App — bước trong chi tiết

**Files:** Modify `TPE_APP/app/lib/ui/work/issue/work_issue_detail_page.dart` (khối bước ~dòng 140–185, ~577), `work_models.dart`, `work_api_service.dart` (`getIssueAssignableEmployees(issueId)`)

- Đọc `requires` + `action` từ `allowed_next_statuses` (thay `reasonRequired: id == rejected` bằng `requires == 'reason'`); `requires == 'assignee'` ⇒ sheet chọn người từ `assignable-employees`; nhãn nút như Task 11.
- [x] **Step 1:** Tái hiện: vấn đề `assigned` mở bằng người tạo / người phụ trách, ghi danh sách nút hiện tại.
- [x] **Step 2:** Sửa.
- [x] **Step 3:** Kiểm 4 vai như Task 11 trên máy ảo.
- [x] **Step 4: Commit** `feat(app-issue): thu hồi / đổi người / chuyển việc / đóng bắt buộc lý do`

### Task 15: Danh sách cấp quyền cho admin (tài liệu, chỉ đọc DB)

**Files:** Create `HRM/.plans/gop-db/phan-he-cong-viec/giao-viec-theo-don-vi/danh-sach-cap-quyen.xlsx`

- Cột: Công ty · Phòng ban · Bộ phận · Trưởng theo `*_lead_id` · Có dòng `employee_manage_departments` đúng đơn vị? · Vai trò hiện có · Mã cần cấp (cấp Bộ phận / cấp Phòng ban) · Đơn vị sẽ bị chặn nếu chưa cấp.
- [x] **Step 1:** Truy vấn chỉ đọc trên DB **prod/rehearsal do user chỉ định** (hỏi trước — không tự kết nối prod).
- [x] **Step 2:** Xuất xlsx, đếm đơn vị không có ai đủ điều kiện, báo user trước deploy.

---

### Checkpoint — 2026-11-21
Vừa hoàn thành: spec duyệt (B1–B6) + plan.
Đang làm dở: —
Bước tiếp theo: user chọn cách thực thi + cho phép code (repo · nhánh tách từ origin · migration Task 3 vào DB nào · catalog-sync Task 1 vào DB nào).
Blocked: chưa có lệnh code.

### Checkpoint — 2026-11-21 (cuối ngày)
Vừa hoàn thành: Task 1–14 code xong + review từng task + review toàn nhánh + 1 đợt sửa (N+1 WorkAssignScope, câu chữ). Commit LOCAL, CHƯA push:
- hrm-api `gop_db-giao-viec-theo-don-vi` (worktree websites/wt-giao-viec-don-vi/hrm-api): 3de9d5ada..c89002ba6 (13 commit)
- hrm-client cùng tên nhánh (worktree .../hrm-client): 30497ca79..91c9a8a7c (4 commit)
- TPE_APP `feature/issue-giao-viec-don-vi` (worktree websites/wt-tpe-app-giao-viec-don-vi): 6f881ea..05130bc (2 commit)
- E2E (ngoài git) HRM/e2e/tests/assign: issue-unit-assign.spec.ts mới + sửa issue-panel-v2 / workspace-issues / issue-detail-access
Đang làm dở: Task 15 (danh sách cấp quyền cho admin) — cần DB prod/rehearsal, chờ user chỉ định.
Bước tiếp theo: user kiểm trên :3075 / app; quyết các điểm mở (xem sdd-ledger.md + tin nhắn tổng kết 21/11); deploy phải chạy permission:catalog-sync (cả dev hrm_crm).
Blocked: Task 15 chờ quyền truy vấn DB thật.

### Checkpoint — 2026-11-22
User chốt: Task 15 BỎ (admin tự cấp 2 quyền trước deploy) · thu hồi đích danh rồi sửa phải chọn phòng = chấp nhận (spec C1) ·
skill deploy-hrm dev đã thêm `permission:catalog-sync` · thứ tự nút sheet app `[Hủy | chính]` ĐÚNG skill app-ui-convention 1c
(user chốt 30/10) — không sửa code, đã đính chính memory cũ.
Đang làm dở: —
Bước tiếp theo: user tự kiểm :3075 / app; khi user báo thì commit/push + deploy web + app đồng thời; dọn môi trường thử
(tắt :8075/:3075, .env QUEUE_CONNECTION về sync, 2 dòng quyền chèn tay + vấn đề thử 10513, 10514, 11070–11076).
Blocked: —
