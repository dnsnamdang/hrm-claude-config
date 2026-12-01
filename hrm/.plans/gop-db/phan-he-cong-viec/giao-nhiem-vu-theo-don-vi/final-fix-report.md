# Báo cáo sửa lỗi review toàn nhánh — Giao Nhiệm vụ theo đơn vị + công tắc nhóm (22/11/2026)

## Commit
- hrm-api `gop_db-giao-nhiem-vu-theo-don-vi`: **19ae41737** (trên 57a1061a0)
- TPE_APP `feature/task-giao-viec-don-vi`: **a00b34f** (trên 48ef633)

## Từng lỗi

### I1a — bỏ đơn vị lọt khoá (fail-open)
- `Http/Requests/Concerns/ValidatesTaskHandlingUnit.php::validateTaskUnitOnUpdate`: ở nhánh `!$next[0]`, nếu đang có đơn vị, đơn vị đổi và trạng thái cũ ∉ {Nháp, Chờ phân công} ⇒ `MSG_UNIT_LOCKED` ở `handling_department_id`. Áp cho cả PUT và PATCH `handling_unit` (cùng hàm).
- Test `TaskUnitAssignTest::test_bo_don_vi_khi_da_phan_cong_422`: Chờ bắt đầu / Đang thực hiện / Hoàn thành × PUT + PATCH ⇒ 422, giữ đơn vị + người làm; Nháp đơn vị vẫn bỏ được đơn vị (200).
- RED: `Expected response status code [422] but received 200.` → GREEN.

### I1b — `is_import_result` đọc `handling_*`
- Chọn phương án an toàn hơn: `TaskService::unitAfterSave` trả `unitKey($task)` (giá trị đang lưu) khi `is_import_result` ⇒ `allowedNextAfterSave`, `$data['handling_*']`, `$recallsUnit` đều theo đơn vị đang lưu.
- Test `test_duong_is_import_result_khong_doc_don_vi_gui_kem`: nháp đích danh + `{is_import_result:1, status:11, handling_department_id}` ⇒ 403 (đích danh không có bước Chờ phân công), giữ nguyên; việc đơn vị Chờ bắt đầu, người giao gửi kèm phòng khác ⇒ 200 nhưng giữ đơn vị cũ.
- RED: `Expected response status code [403] but received 200.` → GREEN.

### I2 — đề nghị gia hạn của người cũ không bị huỷ
- Thêm `TaskExtensionService::cancelPending(Task, string $note)` (khuôn `IssueExtensionService::cancelPending`: status=Đã huỷ, `decided_at`, `reject_reason`=lý do, `updated_by`). Không ghi lịch sử riêng (bước gây huỷ đã có dòng của nó; giữ luật 1 dòng / bước).
- `TaskService` gọi qua helper `cancelPendingExtensions()`:
  - `applyAction`: có người cũ và (người làm đổi/bỏ hoặc action=recall) — lý do riêng cho Thu hồi / Từ chối / Đổi người–Chuyển.
  - `update()` (PUT form + đường status cũ): người làm đổi/bị xoá (gồm thu hồi việc đơn vị bằng PUT status cũ), hoặc thu hồi về Nháp từ trạng thái thu hồi được.
  - `updateField()`: PATCH đổi người làm đích danh / đổi nháp sang đơn vị xoá người làm.
- Test `test_doi_bo_nguoi_lam_huy_de_nghi_gia_han_dang_cho`: reassign (và người mới `canRequestExtension()` = true), transfer, refuse, recall action, PUT status cũ thu hồi, PATCH + PUT đích danh đổi người ⇒ huỷ; sửa tên không đổi người ⇒ vẫn chờ.
- RED: `Failed asserting that 1 is identical to 4.` → GREEN.

### I3 — Gửi từ Nháp báo nhầm người chọn ở nháp
- `TaskService::update`: truyền `oldAssigneeId = null` vào `notifyAssigneeChanged` khi trạng thái cũ là Nháp.
- Test `test_gui_nhap_doi_nguoi_khong_bao_nguoi_cu`: nháp chọn A, PUT sang B + Chờ bắt đầu ⇒ A không nhận thông báo, B có.
- RED: `Failed asserting that an array does not have the key 9273.` → GREEN.

### M-a — tin hệ thống khi bật/tắt công tắc
- `Listeners/Chat/SyncWorkspaceChat.php` nhánh `updated`: thêm phần "bật/tắt cho phép giao Nhiệm vụ / Vấn đề cho người ngoài nhóm" (gộp chung câu với các thay đổi khác như tab).
- Test `WorkspaceTaskTest::test_toggle_allow_outside_assignee_posts_system_message`: "{tên} đã bật …" / "… đã tắt …"; gửi lại giá trị cũ ⇒ không ra tin.
- RED: `Failed asserting that null is identical to 'DNS Admin đã bật cho phép giao …'` → GREEN.

### M-b — Vấn đề đổi sang đơn vị trong nhóm tắt + việc đơn vị không chặn bớt thành viên
- `ValidatesHandlingUnit::validateIssueWorkspaceAllowsUnitChange()` (mới): vấn đề có nhóm, đơn vị sau khi lưu khác rỗng và khác đang lưu, nhóm tắt ⇒ 422 `workspace_id` `WorkspaceIssueRules::MSG_NO_UNIT` ('Nhóm chưa cho phép giao về phòng ban / bộ phận.'). Gọi ở `IssueFieldUpdateRequest` (handling_unit, keepMissing=false) và `IssueUpdateRequest` (keepMissing=true). Báo cùng lúc với lỗi đơn vị khác (khoá riêng).
- `WorkspaceMemberService::openTasksOf` và nhánh hàng loạt (~:446) thêm `whereNull('handling_department_id')` (quyết định B).
- Test `WorkspaceOutsideAssigneeTest::test_tat_doi_van_de_sang_don_vi_trong_nhom_422` (PATCH + PUT ⇒ 422; gửi lại đúng đơn vị ⇒ 200; bật ⇒ đổi được) và `test_tat_bot_thanh_vien_con_viec_don_vi_khong_chan`.
- RED: `Failed asserting that 422 is identical to 200.` / `200 is identical to 422` → GREEN.

### M-c — việc con giao đơn vị
- `ValidatesTaskHandlingUnit::$MSG_CHILD_NO_UNIT = 'Việc con không giao về phòng ban / bộ phận.'`; `TaskStoreRequest::validateStoreUnit` báo khi có `parent_id`; `validateTaskUnitOnUpdate` cũng chặn đổi sang đơn vị khi việc có cha (đang lưu hoặc PUT gửi kèm).
- Test `test_viec_con_khong_giao_don_vi_422` (POST + PUT nháp con).
- RED: `Expected response status code [422] but received 200.` → GREEN.

### M-d — hai người cùng Phân công
- `TaskService::applyAction`: đầu hàm `Task::query()->whereKey($task->id)->lockForUpdate()->firstOrFail()` (controller đã bọc `DB::transaction`), rồi xét lại `nextAction()` trên bản mới ⇒ không còn bước ⇒ `ValidationException` `errors.action` `MSG_ACTION_NOT_ALLOWED` (controller rethrow ⇒ 422).
- Test `test_phan_cong_dong_thoi_request_sau_422`: giữ bản Task cũ (đã qua validator), request 1 phân công m1, gọi service với bản cũ phân công m2 ⇒ ValidationException ở `action`, người làm vẫn m1.
- RED: `Request sau phải bị chặn` → GREEN.

### M-f — TPE_APP lý do tối đa 1000
- `lib/ui/work/widget/work_status_sheet.dart`: `WorkStatusChoice.reasonMaxLength` (mặc định 500 — màn khác không đổi), ô lý do dùng `picked.reasonMaxLength`.
- `lib/ui/work/task/work_task_steps.dart`: lựa chọn bước giao việc truyền `reasonMaxLength: 1000`.
- Không make gen / build / simulator / dart format (agent nền).

## Lệnh kiểm + kết quả
- `php vendor/bin/phpunit Modules/Assign/Tests/Feature/Task` → `OK (98 tests, 916 assertions)`
- `php vendor/bin/phpunit Modules/Assign/Tests/Feature/Issue` → `OK (111 tests, 1062 assertions)`
- `php vendor/bin/phpunit Modules/Assign/Tests/Feature/Workspace` → `Tests: 338, Assertions: 3518, Failures: 1` — đúng ca đỏ có sẵn `WorkspaceTaskListTest::test_start_approval_matches_detail_when_assignee_company_inactive`.
- `fvm dart analyze lib/ui/work lib/ui/chat` → `No issues found!`
- Test chạy trong transaction (DatabaseTransactions), thông báo fakeNotify().

## Ghi chú / tồn
- Nhánh bớt/hạ thành viên HÀNG LOẠT (`WorkspaceMemberService` ~:445, `$checkTasks`) không xét công tắc `allow_outside_assignee` (đường lẻ `assertNoOpenTasks` có xét) — có từ trước, ngoài phạm vi; chỉ ghi lại, chưa sửa. (Đã thêm loại việc đơn vị ở nhánh này cho khớp B.)
- Khoá dòng chỉ áp ở bước `action`; PUT form / PATCH field chưa khoá (ngoài phạm vi M-d).
- Huỷ đề nghị gia hạn tự động không ghi dòng lịch sử riêng (giống Vấn đề).
