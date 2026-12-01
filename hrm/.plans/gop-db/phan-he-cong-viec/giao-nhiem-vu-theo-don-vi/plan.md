# Giao Nhiệm vụ theo đơn vị + công tắc nhóm Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nhiệm vụ cụ thể giao được về Phòng ban / Bộ phận (trạng thái mới "Chờ phân công", đơn vị phân công / đổi người, người làm chuyển việc / từ chối về đơn vị) và nhóm trao đổi có công tắc "Cho phép giao Nhiệm vụ / Vấn đề cho người ngoài nhóm" — BE + web + app.

**Architecture:** Dùng lại `WorkAssignScope` + 2 mã quyền của đợt Vấn đề (nhánh nền). Luật bước nằm trong `Task` (thêm `nextActions()` khuôn `Issue::nextStatusTransitions`, giữ `getAllowedNextStatuses()` cũ cho app store 113); bước mới đi qua `PUT assign/tasks/{task}` như đổi trạng thái hiện nay, kèm khoá `action`. Công tắc nhóm là 1 cột `workspaces.allow_outside_assignee`, đọc ở `WorkspaceTaskRules` / `WorkspaceIssueRules` / `WorkspaceMemberService`.

**Tech Stack:** Laravel 8 (PHP 7.4/8.1), PHPUnit · Nuxt 2 / Vue 2, V2Base*, Playwright · Flutter (TPE_APP).

**Spec:** `HRM/docs/superpowers/specs/gop-db/2026-11-22-giao-nhiem-vu-theo-don-vi-design.md` (mã quyết định T1–T9, A–C ở bảng §3). Nền: spec + plan đợt Vấn đề `../giao-viec-theo-don-vi/`.

## Global Constraints

- Nhánh **`gop_db-giao-nhiem-vu-theo-don-vi`** tách từ **`gop_db-giao-viec-theo-don-vi`** (hrm-api `c89002ba6`, hrm-client `91c9a8a7c`); app nhánh **`feature/task-giao-viec-don-vi`** tách từ **`feature/issue-giao-viec-don-vi`** (`05130bc`). Worktree riêng `websites/wt-giao-nhiem-vu-don-vi/{hrm-api,hrm-client}`, `websites/wt-tpe-app-giao-nhiem-vu-don-vi`. Nhánh + worktree + migration hỏi user trước khi code.
- `Task::AWAITING_ASSIGN = 11`, tên `Chờ phân công`, màu `#0EA5E9`.
- Cột: `tasks.handling_department_id`, `tasks.handling_part_id`, `tasks.assigned_by` (unsignedBigInteger nullable, index); `workspaces.allow_outside_assignee` (boolean NOT NULL default 0).
- Nhãn công tắc (chép nguyên): `Cho phép giao Nhiệm vụ / Vấn đề cho người ngoài nhóm`.
- Câu lỗi dùng lại của đợt Vấn đề (hằng trong `WorkAssignScope` / Issue request): chưa có người tiếp nhận · `Người được chọn không thuộc đơn vị được giao` · `Bộ phận không thuộc phòng ban đã chọn` · đã phân công phải thu hồi trước khi đổi đơn vị. Câu mới (chép nguyên): `Nhiệm vụ chung không giao về phòng ban / bộ phận.` · `Nhóm chưa cho phép giao về phòng ban / bộ phận.` · câu thành viên nhóm dùng lại `WorkspaceTaskRules::MSG_ASSIGNEE`.
- Chữ nút dùng lại đợt Vấn đề: `Phân công` · `Đổi người` · `Chuyển người khác` · `Thu hồi`; từ chối giữ chữ hiện có của Nhiệm vụ.
- Không thêm mã quyền. Kiểm theo mã, không bypass Super Admin. `CurrentCompany::id()`; không `mysql2`.
- `allowed_next_statuses` **giữ nguyên** dạng cũ; thêm `next_actions` = `[{action, to_status, requires, label}]`, `action ∈ {send, assign, reassign, transfer, recall, refuse}` (các bước khác vẫn theo `allowed_next_statuses`).
- FormRequest chỉ khai `rules()`; rethrow `ValidationException`; cờ quyền FE fail-closed. Thông báo theo `notification-convention`, gửi qua `TaskService::notifyTask()`. Test chạm thông báo gọi `fakeNotify()` trước.
- TPE_APP: subagent chỉ code + `fvm dart analyze`, **không** `make gen` / build / simulator (phiên chính làm). Sheet nút `[Hủy | nút chính]` (skill `app-ui-convention` 1c).
- Không commit/push khi user chưa cho; migration chạy lẻ `--path` sau khi user cho phép đúng file.

## Review Focus

1. **Gọi thẳng `PUT tasks/{id}` với `action` không có trong `next_actions` của người gọi** (người ngoài đơn vị, người tạo bấm transfer, đơn vị bấm recall) ⇒ 422, không fail-open. → Task 3.
2. **Việc cũ giao người ngoài nhóm, nhóm tắt công tắc, sửa tiêu đề qua PUT đầy đủ có `children`** ⇒ 200, không 422 thành viên. → Task 7.
3. **App store 113 mở việc `status = 11`, `assignee_id = null`** ⇒ `allowed_next_statuses` vẫn là mảng hợp lệ, `status_name`/`status_color` có giá trị, không lỗi parse. → Task 3 (test resource) + Task 13 (kiểm app cũ trên máy ảo).
4. **Báo cáo / Việc của tôi / Agent đếm việc Chờ phân công** ⇒ vào nhóm chưa bắt đầu, không ra dòng người làm rỗng. → Task 6.
5. **Từ chối việc đơn vị rồi phân công lại** ⇒ `assignee_id` thật sự NULL giữa chừng (code cũ dùng `??`), lịch sử ghi đủ 2 bước. → Task 3.

---

## File Structure

**hrm-api**
- Create `Modules/Assign/Database/Migrations/2026_11_28_000001_add_unit_assign_to_tasks_table.php` (Task 1)
- Create `Modules/Assign/Database/Migrations/2026_11_28_000002_add_allow_outside_assignee_to_workspaces_table.php` (Task 1)
- Modify `Modules/Assign/Entities/Task/Task.php` — hằng, `STATUS`, `$fillable`, `RECALLABLE_STATUSES`, `isUnitTask()`, `isUnitAssigner()`, `nextActions()`, `assigneeCandidatesFor()` (Task 1, 3)
- Modify `Modules/Assign/Entities/Workspace/Workspace.php` — `$fillable`, `$casts`, `allowsOutsideAssignee()` (Task 1)
- Modify `Modules/Assign/Http/Requests/Task/TaskStoreRequest.php`, `TaskUpdateRequest.php`, `TaskFieldUpdateRequest.php` (Task 2, 3)
- Modify `Modules/Assign/Services/TaskService.php` — store/update/updateField, `syncTaskOrgUnits`, `applyPermissionScope`, `checkWorkspaceOnUpdate`, thông báo (Task 2–5, 7)
- Modify `Modules/Assign/Services/Task/TaskAccess.php` (Task 4)
- Modify `Modules/Assign/Http/Controllers/Api/V1/TaskController.php` + `Routes/api.php` — `assignableEmployees` (Task 3)
- Modify `Modules/Assign/Transformers/TaskResource/TaskResource.php` (+ `Workspace/WorkspaceTaskItemResource.php`) — `next_actions`, `handling_*`, `is_unit_assigner` (Task 3)
- Modify các nơi đọc trạng thái (Task 6): `MyJobService.php`, `MyTodo/WorkItemStatusGroup.php`, `Report/EmployeeWorkPerformance/WorkStatusLabel.php`, `SolutionService.php`, `SolutionModuleService.php`, `SolutionMemberWorkloadService.php`, `Workspace/WorkspaceTaskListService.php`, `Modules/Agent/Tools/ViecCuaToiTool.php`, `ChiTietGiaiPhapTool.php` + chỗ grep thêm ra
- Modify `Modules/Assign/Services/Workspace/WorkspaceTaskRules.php`, `WorkspaceIssueRules.php`, `WorkspaceMemberService.php`, `Http/Requests/Workspace/StoreWorkspaceRequest.php`, `UpdateWorkspaceRequest.php`, `IssueService.php` (gọi luật nhóm) (Task 7)
- Test: create `Modules/Assign/Tests/Feature/Task/TaskUnitAssignTest.php`, `Modules/Assign/Tests/Feature/Workspace/WorkspaceOutsideAssigneeTest.php`; `IssueTestHelpers` thêm `makeTask()` dùng chung nếu cần

**hrm-client**
- Modify `components/assign/task/panel/TaskForm.vue` (Task 8)
- Modify `components/assign/task/panel/TaskPanel.vue`, `TaskDetailTab.vue`, `taskPanelHelpers.js`, `group-list/TaskRowActions.vue`, `group-list/TaskStatusMenu.vue`, `utils/assign/workspaceTaskApi.js`, bộ lọc trạng thái màn Nhiệm vụ (Task 9)
- Modify `components/chat/workspace/CreateWorkspaceModal.vue`, `SettingsPanel.vue`, `components/assign/issue/panel/IssueForm.vue` (ẩn chế độ đơn vị trong nhóm tắt) (Task 10)
- E2E `HRM/e2e/tests/assign/task-unit-assign.spec.ts` mới + chạy lại bộ TaskPanel / nhóm / Vấn đề trong nhóm (Task 11)

**TPE_APP** — `app/lib/ui/work/task/work_task_form_page.dart`, `work_task_detail_page.dart`, `work_task_list_page.dart`, `app/lib/ui/work/work_models.dart`, `.../app_server/work_api_service.dart`, `app/lib/ui/chat/workspace/workspace_form_page.dart`, `app/lib/ui/chat/work/group_work_page.dart`, `chat_models.dart` (Task 12–14)

---

### Task 1: Dữ liệu — cột mới, trạng thái mới

**Files:** 2 migration ở File Structure; `Task.php`, `Workspace.php`.

**Interfaces — Produces:**
- `Task::AWAITING_ASSIGN = 11`; `Task::STATUS` thêm `['id' => 11, 'name' => 'Chờ phân công', 'color' => '#0EA5E9']`; `$fillable` thêm 3 cột; quan hệ `assignedBy()`.
- `Task::isUnitTask(): bool` = `handling_department_id !== null`.
- `Workspace::allowsOutsideAssignee(): bool`; `$fillable` + cast `boolean` cho `allow_outside_assignee`.

- [x] **Step 1:** Viết 2 migration (`after('assignee_id')` cho tasks; `after('enabled_tabs')` cho workspaces; down drop index + cột).
- [x] **Step 2:** `migrate --pretend --path=…` từng file → xem SQL. **Hỏi user** (tên 2 file · DB `db_gop_6_11` · chỉ thêm cột + index) → chạy lẻ `--path`.
- [x] **Step 3:** Test trong `TaskUnitAssignTest`: `test_trang_thai_cho_phan_cong_co_ten_va_mau()` — `Task::resolveStatusName(11) === 'Chờ phân công'`, `resolveStatusColor(11) === '#0EA5E9'`. Chạy → PASS.
- [x] **Step 4: Commit** `feat(task): cột giao về đơn vị + trạng thái Chờ phân công + cột công tắc nhóm`

### Task 2: Tạo / sửa nhiệm vụ giao về đơn vị

**Files:** `TaskStoreRequest.php`, `TaskUpdateRequest.php`, `TaskFieldUpdateRequest.php`, `TaskService::store/update/updateField/syncTaskOrgUnits`; test `TaskUnitAssignTest.php`.

**Interfaces:**
- Consumes: `WorkAssignScope::receivers()`, `Workspace::allowsOutsideAssignee()`.
- Chế độ đơn vị khi request có `handling_department_id`: bắt buộc `task_type = TYPE_SPECIFIC`; `status ∈ {DRAFT, AWAITING_ASSIGN}`; bỏ qua `assignee_id` + người duyệt triển khai gửi kèm; `approver_id` giữ. Không có ⇒ luật cũ, `status` không nhận 11.
- `syncTaskOrgUnits`: việc đơn vị thêm 1 dòng `employee_id NULL` + company/department/part của đơn vị.
- `assigned_by` = null khi tạo việc đơn vị; = người tạo khi tạo đích danh có người làm.

- [x] **Step 1: Tests**
```php
test_tao_viec_don_vi_ra_cho_phan_cong_khong_nguoi_lam()       // 201, status 11, assignee_id null, handling_* lưu, task_org_units có dòng employee_id null
test_tao_viec_don_vi_khong_co_nguoi_tiep_nhan_422()          // errors.handling_part_id (hoặc department) đúng câu đợt Vấn đề
test_nhiem_vu_chung_giao_don_vi_422()                         // errors.handling_department_id[0] === 'Nhiệm vụ chung không giao về phòng ban / bộ phận.'
test_bo_phan_khong_thuoc_phong_422()
test_viec_don_vi_gui_status_in_progress_422()
test_app_cu_gui_ca_assignee_va_handling_luu_nhu_don_vi()      // assignee bị bỏ qua, status 11
test_luu_nhap_roi_gui_kiem_lai_nguoi_tiep_nhan()              // DRAFT → 11 khi đơn vị hết người ⇒ 422
test_doi_don_vi_khi_da_phan_cong_422()
test_trong_nhom_tat_cong_tac_giao_don_vi_422()                // errors.workspace_id[0] === 'Nhóm chưa cho phép giao về phòng ban / bộ phận.'
test_trong_nhom_bat_cong_tac_giao_don_vi_duoc()
```
- [x] **Step 2:** chạy `php vendor/bin/phpunit Modules/Assign/Tests/Feature/Task/TaskUnitAssignTest.php` → FAIL.
- [x] **Step 3:** Cài theo Interfaces; ghi lịch sử tạo như hiện tại.
- [x] **Step 4:** chạy `TaskUnitAssignTest` + `TaskV2ApiTest` + `Workspace/WorkspaceTaskTest` → PASS.
- [x] **Step 5: Commit** `feat(task): tạo / sửa nhiệm vụ giao về phòng ban / bộ phận`

### Task 3: Bước Phân công / Đổi người / Chuyển người khác / Thu hồi / Từ chối về đơn vị

**Files:** `Task.php`, `TaskUpdateRequest.php` (khoá `action`), `TaskService::update` (đổi trạng thái), `TaskController::assignableEmployees` + route `GET /{task}/assignable-employees`, `TaskResource`, `WorkspaceTaskItemResource`; test `TaskUnitAssignTest.php`.

**Interfaces — Produces:**
- `Task::isUnitAssigner(): bool` = `isUnitTask() && WorkAssignScope::canAssign(auth()->id(), handling_department_id, handling_part_id)`.
- `Task::nextActions(): array<int, array{action:string, to_status:int, requires:?string, label:string}>` — luật spec §5.5:
  - `send` (DRAFT → 11, Tạo, việc đơn vị) · `assign` (11 → TODO, Giao, requires `assignee`) · `recall` (11/TODO → DRAFT, chỉ Tạo; việc đơn vị xoá `assignee_id`) · `reassign` (TODO → TODO, Giao, việc đơn vị, requires `assignee`) · `transfer` (TODO → TODO, Nhận và không phải Giao, mọi việc, requires `assignee`) · `refuse` (TODO/IN_PROGRESS/PAUSED chưa có kết quả → 11, Nhận, việc đơn vị, requires `reason`).
  - Việc đơn vị: `getAllowedNextStatuses()` KHÔNG trả `PENDING_APPROVAL` / `REJECTED_START`; DRAFT chỉ ra 11.
- `Task::assigneeCandidatesFor(int $actorId, string $action): int[]` — assign/reassign ⇒ `candidates(đơn vị)`; transfer ⇒ `candidates(...transferUnitOf(handling_*, assignee_id))` trừ chính mình.
- `PUT tasks/{id}` body `{action, assignee_id?, status_note?}`: action phải ∈ `nextActions()` của người gọi, sai ⇒ 422 `errors.action`; người chọn ∉ candidates ⇒ 422 `errors.assignee_id` câu `Người được chọn không thuộc đơn vị được giao`. Giao/đổi ⇒ `assigned_by = auth`; transfer giữ `assigned_by`; refuse ⇒ gán `assignee_id = null` tường minh.
- `GET tasks/{task}/assignable-employees?action=` ⇒ danh sách `{id, label}` (khuôn `employeeOptionLabel`), 403 khi action không có trong `nextActions()`.
- Resource: `next_actions`, `handling_department_id`, `handling_part_id` (+ tên), `is_unit_assigner`, `assigned_by`.

- [x] **Step 1: Tests**
```php
test_nguoi_co_ma_bo_phan_phan_cong()                       // 11 → 3, assignee ∈ part, assigned_by = receiver
test_phan_cong_nguoi_ngoai_don_vi_422()
test_nguoi_khong_quyen_goi_action_assign_422()
test_doi_nguoi_khi_cho_bat_dau_boi_don_vi()
test_doi_nguoi_khi_dang_thuc_hien_khong_co_action()
test_chuyen_nguoi_khac_trong_pham_vi_giu_assigned_by()
test_chuyen_nguoi_khac_viec_dich_danh_theo_bo_phan_nguoi_lam()
test_chuyen_nguoi_khac_o_cho_phe_duyet_trien_khai_khong_co()
test_nguoi_vua_giao_vua_lam_chi_co_reassign()
test_thu_hoi_viec_don_vi_xoa_nguoi_lam_gui_lai_ra_cho_phan_cong()
test_don_vi_khong_thu_hoi_duoc()
test_tu_choi_viec_don_vi_tu_dang_thuc_hien_ve_cho_phan_cong()   // assignee_id null, status_note lưu, lịch sử 1 dòng
test_tu_choi_viec_don_vi_da_co_ket_qua_khong_co_action()
test_viec_don_vi_khong_co_buoc_duyet_trien_khai()
test_assignable_employees_403_khi_khong_co_action()
test_resource_viec_cho_phan_cong_van_co_allowed_next_statuses_hop_le()   // Review Focus 3
```
- [x] **Step 2:** chạy → FAIL.
- [x] **Step 3:** Cài theo Interfaces; `RECALLABLE_STATUSES` thêm 11; ghi `TaskHistoryService` mỗi bước.
- [x] **Step 4:** chạy `TaskUnitAssignTest` + `TaskV2ApiTest` + `Workspace/*Task*` → PASS.
- [x] **Step 5: Commit** `feat(task): phân công / đổi người / chuyển việc / thu hồi / từ chối về đơn vị`

### Task 4: Ai thấy nhiệm vụ — danh sách + chi tiết

**Files:** `TaskService::applyPermissionScope`, `TaskAccess.php`; test `TaskUnitAssignTest.php`.

**Interfaces:** Consumes `WorkAssignScope::managedUnits(me, CurrentCompany::id())` ⇒ Tầng 1 thêm `handling_part_id IN parts` / `handling_department_id IN departments`; `TaskAccess` (xem chi tiết) cùng điều kiện.

- [x] **Step 1: Tests** `test_nguoi_co_ma_bo_phan_thay_viec_bo_phan_ke_ca_sau_phan_cong()`, `test_ma_phong_ban_thay_viec_cap_bo_phan_trong_phong()`, `test_nguoi_khong_quyen_khong_thay_viec_don_vi()` (danh sách + `GET tasks/{id}` 403), `test_danh_sach_10_viec_don_vi_khong_n_cong_1()` (đếm truy vấn không tăng theo số dòng).
- [x] **Step 2–4:** FAIL → cài → PASS (kèm `TaskV2ApiTest`, `Workspace/TaskAccessTest`).
- [x] **Step 5: Commit** `feat(task): bên giao việc thấy nhiệm vụ của đơn vị mình`

### Task 5: Thông báo

**Files:** `TaskService` (chỗ gọi `notifyTask`, `notifyFieldChange`); test `TaskUnitAssignTest.php`.

Bảng người nhận: spec §5.9 (trừ người bấm). Nội dung theo `notification-convention`, prefix + nhóm hành động như các thông báo Nhiệm vụ đang có.

- [x] **Step 1: Tests** (đều `fakeNotify()`): `test_gui_viec_don_vi_bao_moi_nguoi_tiep_nhan()`, `test_doi_nguoi_bao_nguoi_moi_nguoi_bi_thay_va_don_vi()`, `test_chuyen_nguoi_khac_bao_nguoi_giao()`, `test_thu_hoi_bao_nguoi_bi_thu_hoi_va_don_vi()`, `test_tu_choi_viec_don_vi_bao_don_vi_va_nguoi_tao_kem_ly_do()`, `test_doi_nguoi_viec_dich_danh_bao_ca_nguoi_cu()` (sửa lỗi ngoài luồng).
- [x] **Step 2–4:** FAIL → cài → PASS.
- [x] **Step 5: Commit** `feat(task): thông báo giao việc theo đơn vị + báo người bị thay khi đổi người làm`

### Task 6: Trạng thái mới ở mọi nơi đọc trạng thái

**Files:** danh sách ở File Structure + kết quả `git grep -n "Task::STATUS\|Task::TODO\|Task::PENDING_APPROVAL\|status_name" Modules app` (liệt kê từng chỗ vào report, ghi chỗ nào sửa / chỗ nào không cần).

Luật spec §5.7: 11 xếp nhóm chưa bắt đầu; thống kê theo người làm bỏ việc `assignee_id` null; Việc của tôi hiện việc 11 với người tạo + người tiếp nhận; nhắc quá hạn việc 11 ⇒ người tạo + receivers.

- [x] **Step 1: Tests** `test_viec_cua_toi_nguoi_tiep_nhan_thay_viec_cho_phan_cong()`, `test_bao_cao_hieu_suat_bo_qua_viec_chua_co_nguoi_lam()`, `test_dem_giai_phap_xep_cho_phan_cong_vao_chua_bat_dau()`, `test_agent_viec_cua_toi_khong_loi_voi_viec_khong_nguoi_lam()`.
- [x] **Step 2–4:** FAIL → cài → PASS; chạy cả thư mục `Modules/Assign/Tests/Feature/Task`, `MyTodo`, `Report`, `Modules/Agent/Tests` (ghi lại 5 ca đỏ có sẵn từ đợt trước, không tính).
- [x] **Step 5: Commit** `feat(task): Chờ phân công ở Việc của tôi / báo cáo / giải pháp / Agent`

### Task 7: Công tắc nhóm — BE

**Files:** `StoreWorkspaceRequest.php`, `UpdateWorkspaceRequest.php`, `WorkspaceTaskRules.php`, `WorkspaceIssueRules.php`, `WorkspaceMemberService.php`, `TaskService::checkWorkspaceOnUpdate` (`:1240-1256` origin), `IssueService` (chỗ gọi `WorkspaceIssueRules`), resource nhóm trả `allow_outside_assignee`; test `WorkspaceOutsideAssigneeTest.php`.

**Interfaces:**
- Request nhóm: `allow_outside_assignee` `sometimes|boolean`; chỉ Quản lý nhóm sửa (theo luật sửa nhóm hiện có).
- `WorkspaceTaskRules`: bật ⇒ bỏ kiểm thành viên người làm. `checkWorkspaceOnUpdate`: người làm CHÍNH chỉ đưa vào kiểm khi đổi (`assignee_id` khác cũ, rời Nháp, action assign/reassign/transfer); dòng con giữ luật cũ.
- `WorkspaceIssueRules`: thêm tham số người phụ trách đích danh `?int $assigneeId` (+ cờ "người phụ trách có đổi") — tắt ⇒ người phụ trách mới phải ∈ `assignableIds()`, sai ⇒ 422 `errors.assignee_id` câu `MSG_ASSIGNEE`; vấn đề giao về đơn vị (đã có) không xét (B); tạo mới vấn đề giao đơn vị trong nhóm tắt ⇒ 422 `errors.workspace_id` `Nhóm chưa cho phép giao về phòng ban / bộ phận.`
- `WorkspaceMemberService::assertNoOpenTasks`: bỏ qua khi nhóm bật; Vấn đề không thêm chặn (C).

- [x] **Step 1: Tests**
```php
test_nhom_moi_mac_dinh_tat()
test_chi_quan_ly_doi_duoc_cong_tac()
test_tat_giao_nhiem_vu_nguoi_ngoai_422_bat_thi_duoc()
test_viec_cu_nguoi_ngoai_sua_tieu_de_put_day_du_co_children_khong_422()   // Review Focus 2
test_tat_giao_van_de_dich_danh_nguoi_ngoai_422()
test_van_de_cu_giao_don_vi_trong_nhom_tat_van_phan_cong_trong_don_vi()     // B
test_tat_tao_van_de_giao_don_vi_trong_nhom_422()
test_bat_bot_thanh_vien_con_nhiem_vu_do_khong_chan()
test_tat_bot_thanh_vien_con_van_de_do_khong_chan()                         // C
test_tat_cong_tac_khi_nguoi_ngoai_con_viec_do_van_tat_duoc()               // T5
```
- [x] **Step 2–4:** FAIL → cài → PASS; chạy cả `Modules/Assign/Tests/Feature/Workspace` + `Issue`.
- [x] **Step 5: Commit** `feat(workspace): công tắc cho phép giao Nhiệm vụ / Vấn đề cho người ngoài nhóm`

### Task 8: Web — form Nhiệm vụ "Đối tượng xử lý"

**Files:** `components/assign/task/panel/TaskForm.vue` (copy khuôn ô Đối tượng xử lý + receivers từ `components/assign/issue/panel/IssueForm.vue` của nhánh nền).

- Chỉ hiện khi Nhiệm vụ cụ thể; mặc định **Đích danh**; chế độ đơn vị ẩn Người thực hiện + duyệt triển khai, nút chỉ `Lưu nháp` / nút gửi; đổi sang Nhiệm vụ chung xoá đơn vị; trong nhóm tắt công tắc ẩn ô; nhóm bật ⇒ Người thực hiện chọn toàn công ty (`work-assign/company-employees`).
- [x] **Step 1:** Sửa form theo trên; lỗi BE gắn đúng ô (validate báo đồng thời).
- [x] **Step 2:** Playwright MCP trên `:3075` (server của nhánh): đo DOM — ô hiện/ẩn theo 4 ca (cụ thể/chung × trong nhóm bật/tắt), câu đỏ "chưa có người tiếp nhận", dòng "Sẽ gửi tới".
- [x] **Step 3: Commit** `feat(task-web): form nhiệm vụ chọn đối tượng xử lý`

### Task 9: Web — nút bước + trạng thái mới

**Files:** `TaskPanel.vue`, `TaskDetailTab.vue`, `taskPanelHelpers.js`, `group-list/TaskRowActions.vue`, `group-list/TaskStatusMenu.vue`, `utils/assign/workspaceTaskApi.js`, bộ lọc trạng thái màn Nhiệm vụ.

- Nút Phân công / Đổi người / Chuyển người khác / Thu hồi / Từ chối dựng từ `next_actions` (khuôn `IssueStepModal.vue` nhánh nền, data-test `act-<action>`); ô người lấy từ `assignable-employees?action=`; lý do bắt buộc theo `requires`. Menu đổi trạng thái cũ giữ cho các bước khác; `can_handle`/nút "Xử lý" ở danh sách khớp panel.
- [x] **Step 1:** Sửa; [ ] **Step 2:** Playwright MCP đo số nút theo vai (tạo / đơn vị / làm / vừa giao vừa làm) khớp `next_actions` BE; [ ] **Step 3: Commit** `feat(task-web): nút phân công / đổi người / chuyển việc / thu hồi`

### Task 10: Web — công tắc nhóm

**Files:** `CreateWorkspaceModal.vue`, `SettingsPanel.vue` (khuôn công tắc "Tab sử dụng" lưu ngay 1 trường), `IssueForm.vue` (ẩn chế độ đơn vị + lọc người phụ trách theo thành viên khi nhóm tắt).
- [x] **Step 1:** Sửa; [ ] **Step 2:** Playwright MCP: chỉ Quản lý thấy công tắc sửa được; bật/tắt lưu và form Nhiệm vụ / Vấn đề trong nhóm đổi theo; [ ] **Step 3: Commit** `feat(workspace-web): công tắc giao cho người ngoài nhóm`

### Task 11: E2E web

**Files:** create `HRM/e2e/tests/assign/task-unit-assign.spec.ts`; sửa bộ đang có nếu đổi hành vi (TaskPanel, nhóm, Vấn đề trong nhóm).
- Ca: tạo việc đơn vị → người tiếp nhận phân công → người làm chuyển → người tạo thu hồi; từ chối về Chờ phân công; người không quyền không thấy nút; nhóm tắt/bật công tắc (cả Vấn đề).
- [x] **Step 1:** Viết ca; [ ] **Step 2:** chạy toàn bộ các bộ liên quan trên `:3075`, đọc dòng tổng kết (serial ⇒ "did not run" không phải pass); [ ] **Step 3:** ghi kết quả vào report.

### Task 12: App — form + model + API

**Files:** `work_task_form_page.dart` (khuôn ô đối tượng xử lý `work_issue_form_page.dart` nhánh nền), `work_models.dart` (`nextActions`, `handlingDepartmentId/PartId`, `isUnitAssigner`), `work_api_service.dart` (`taskAssignableEmployees`), `chat_models.dart` (`allowOutsideAssignee`).
- [x] **Step 1:** Code + `fvm dart analyze` (không thêm lỗi so với mức chuẩn); [ ] **Step 2: Commit** `feat(app-task): form nhiệm vụ chọn đối tượng xử lý`

### Task 13: App — bước trong chi tiết + danh sách

**Files:** `work_task_detail_page.dart` (nút từ `nextActions`, sheet `work_status_sheet.dart`), `work_task_list_page.dart` (lọc "Chờ phân công").
- [x] **Step 1:** Code + analyze; [ ] **Step 2: Commit** `feat(app-task): phân công / đổi người / chuyển việc / thu hồi / từ chối`
- [x] **Step 3 (phiên chính, không subagent):** máy ảo flavor tpeLocal — đi đủ vai như đợt Vấn đề; **cài bản develop cũ (không có code mới) mở việc status 11** để kiểm Review Focus 3.

### Task 14: App — công tắc nhóm

**Files:** `workspace_form_page.dart`, `group_work_page.dart` (ẩn chế độ đơn vị khi nhóm tắt, cả Vấn đề).
- [x] **Step 1:** Code + analyze; [ ] **Step 2: Commit** `feat(app-workspace): công tắc giao cho người ngoài nhóm`; [ ] **Step 3 (phiên chính):** máy ảo kiểm.

### Task 15: Số liệu báo trước deploy (tài liệu, chỉ đọc DB)

- [x] **Step 1:** Truy vấn chỉ đọc trên DB **user chỉ định** (hỏi trước): số nhóm + số Vấn đề trong nhóm đang giao người ngoài nhóm / giao về phòng ban; số nhóm đang có Nhiệm vụ.
- [x] **Step 2:** Ghi vào `design.md` mục "Báo người dùng trước deploy".

---

### Checkpoint — 2026-11-22
Vừa hoàn thành: spec duyệt (T1–T9, A–C) + plan.
Đang làm dở: —
Bước tiếp theo: user duyệt plan + chọn cách thực thi + cho phép code (repo · nhánh tách từ nhánh Vấn đề · 2 migration vào `db_gop_6_11`).
Blocked: chưa có lệnh code.

### Checkpoint — 2026-11-22 (cuối ngày)
Vừa hoàn thành: Task 1–14 code xong (subagent-driven, mỗi task review + fix loop), review toàn nhánh + 1 đợt sửa (I1–I3, M-a…M-f), re-review sạch. Commit LOCAL, CHƯA push:
- hrm-api `gop_db-giao-nhiem-vu-theo-don-vi` (websites/wt-giao-nhiem-vu-don-vi/hrm-api): c89002ba6..19ae41737
- hrm-client cùng tên nhánh (…/hrm-client): 91c9a8a7c..e83320286
- TPE_APP `feature/task-giao-viec-don-vi` (websites/wt-tpe-app-giao-nhiem-vu-don-vi): 05130bc..a00b34f
- E2E (ngoài git): HRM/e2e/tests/assign/task-unit-assign.spec.ts mới; workspace-issues.spec.ts sửa chooseTargetPerson
- 2 migration đã chạy db_gop_6_11: 2026_11_28_000001_add_unit_assign_columns_to_tasks_table, 2026_11_28_000002_add_allow_outside_assignee_to_workspaces_table
Đang làm dở: Task 15 (số liệu báo trước deploy) — chờ user chỉ DB.
Bước tiếp theo: user kiểm :3075 / app; trả lời các câu hỏi tồn (nhãn "Được giao", nhắc hạn sắp đến cho Chờ phân công, bàn giao Vấn đề); deploy cùng đợt Vấn đề, web + app đồng thời.
Blocked: —
Chi tiết rulings / minor hoãn: sdd-ledger.md.

### Checkpoint — 2026-11-22 (chốt tồn)
User chốt D1–D4 (spec §3): D1 tách nhãn vai trò "Đã giao" / "Chờ tôi phân công"; D2 thêm nhắc sắp đến hạn cho việc Chờ phân công; D3 bàn giao giữ ngoại lệ; D4 Task 15 chạy SELECT chỉ đọc trên prod (câu lệnh: /private/tmp/claude-501/t15.sql, đã chạy thử local).
Sửa bố cục form Nhiệm vụ (tạo/sửa/xem) + form Vấn đề theo góp ý user — CHƯA commit (4 file hrm-client), e2e xanh.
Task 15 XONG (1 nhóm/1 VĐ người ngoài; 4 nhóm/13 VĐ giao đơn vị; 6 nhóm/32 VĐ mở — ghi design.md). Bước tiếp theo: xin lệnh code cho D1 + D2 (hrm-api + hrm-client + TPE_APP, nhánh hiện tại, không migration).

### Checkpoint — 2026-11-22 (D1 + D2)
Vừa hoàn thành: D1 nhãn vai (delegated "Đã giao" #0EA5E9 · to_assign "Chờ tôi phân công" #0D9488) + D2 nhắc sắp đến hạn việc Chờ phân công — hrm-api 49c95386b, 7b9fb274c (local). Web/app không đổi (đọc role_text/role_color BE). Test Task 102 OK, MyTodo 9 OK, Agent chỉ 4 đỏ có sẵn. Review sạch.
Còn: 4 file bố cục hrm-client chưa commit (chờ user xem); push + deploy cùng nhánh Vấn đề.

### Checkpoint — 2026-11-22 (DEPLOY PROD TPE)
ĐÃ DEPLOY prod TPE 22/11: api 7b9fb274c (gồm nhánh Vấn đề + Nhiệm vụ) · client 2fcd5c5a5 (gồm d3dc98ba6 bố cục + GĐ39 chat của phiên khác merge ngay sau). 3 migration đã chạy (assigned_by issues; handling_*+assigned_by tasks; allow_outside_assignee workspaces). catalog-sync thêm 2 mã assign.giao_viec_nhan_su_{bo_phan,phong_ban}.assign. Site 200, không còn migration chờ.
App: TPE_APP develop 6f881ea..a00b34f (chưa build store).
Việc tay: admin cấp 2 quyền ở /admin/roles; báo Quản lý 1 nhóm có Vấn đề giao người ngoài nhóm.

### Checkpoint — 2026-11-22 (wrap up)
Vừa hoàn thành: toàn bộ T1–T15 + D1/D2 + sửa bố cục form; ĐÃ DEPLOY prod TPE (api 7b9fb274c · client 2fcd5c5a5); app develop a00b34f; đã báo phiên GĐ39 (erp-hrm-04) việc GĐ39 lên prod cùng đợt.
Đang làm dở: —
Bước tiếp theo: admin cấp 2 quyền giao việc ở /admin/roles; báo Quản lý 1 nhóm có Vấn đề giao người ngoài nhóm; build app store khi user báo; dọn môi trường thử local (server :8075/:3075, 3 worktree) khi user đồng ý.
Blocked: —
Nợ đã ghi (sdd-ledger.md): M-c còn lỗ nhỏ API biến việc đơn vị thành việc con; logic người tiếp nhận còn bản sao ở IssueDetailTab + 2 nơi app; lỗi ngoài luồng (danh sách sắp đến hạn rỗng khi task_due_days=0; nút Sửa nhóm đóng 423; app tràn chữ "Người thực hiện (nhiều)"; bớt thành viên hàng loạt không xét công tắc).
