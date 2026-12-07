# Đợt 2 — Nhu cầu KH: trường chăm sóc, ràng buộc đăng ký, nhắc + lịch sử chăm sóc (BE + web) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nhu cầu KH độc lập (web, sau này app) bắt buộc có Nguồn KH, Mức ưu tiên chăm sóc, Phương thức liên hệ (Toyota thêm Màu xe chọn nhiều); KD khác không tạo được nhu cầu cho KH đang được giữ; mỗi nhu cầu đang theo dõi có đúng 1 nhắc chăm sóc trong "Việc công ty" của KD, xong nhắc ⇒ ghi lịch sử chăm sóc và tự tạo nhắc kế tiếp.

**Architecture:** Thêm cột vào `meeting_investment_demands` + 2 bảng mới (`customer_demand_vehicle_colors`, `customer_care_logs`) + cột `personal_todos.customer_demand_id`. Logic dồn vào 2 service mới: `CustomerCareLockService` (luật giữ KH) và `CustomerCareService` (nhắc, danh bạ, lịch sử, dời lịch); các luồng có sẵn (tạo/sửa, bàn giao, đóng, lập TKT, cron hết hạn, tick nhắc việc) chỉ GỌI vào service này. Nhắc việc thường (không có `customer_demand_id`) giữ nguyên hành vi.

**Tech Stack:** Laravel 8 (hrm-api, PHPUnit trên DB local `db_gop_6_11`), Nuxt 2 + Vue 2 (hrm-client, V2Base*), Playwright (`HRM/e2e`).

**Spec:** `../muc-do-uu-tien-cham-soc/design.md` (P1–P7, §3, §5, §6) · `../rang-buoc-dang-ky-cham-soc/design.md` (R1–R5) · `../danh-muc-nguon-khach-hang/design.md` (N1–N3) · `../app-cskh-truoc-ban/design.md` (A15, A16, A19, A23) · chốt T4/T9 trong `../app-cskh-truoc-ban/plan.md`.

## Global Constraints
- Repo/nhánh: `hrm-api` + `hrm-client`, nhánh `gop_db-tao-nhu-cau-doc-lap` (worktree `websites/wt-tao-nhu-cau-doc-lap/`). Code chỉ khi user nói "làm" cho Đợt 2; migration chạy lẻ `--path` đúng các file liệt kê.
- **Không đổi luồng nhắc việc thường**: mọi nhánh mới trong my-todo chỉ chạy khi `customer_demand_id` có giá trị. Không đổi form meeting.
- Toyota tách theo `MeetingInvestmentDemand::formVariant()`; Màu xe chỉ Toyota; không đổi TPE vì Toyota.
- Phương thức liên hệ cố định: `1 Gọi điện · 2 Nhắn tin · 3 Trực tiếp`. Nhãn: "Phương thức liên hệ với KH".
- Màu xe cố định (mã ⇒ nhãn): `white Trắng · pearl Trắng ngọc trai · black Đen · silver Bạc · grey Xám · red Đỏ · blue Xanh · brown Nâu · beige Be`.
- Câu báo giữ KH nguyên văn: `KH {tên KH} đã được Kinh doanh {họ tên} đăng ký chăm sóc từ ngày {dd/mm/yyyy} tới ngày {dd/mm/yyyy}`.
- Luật giữ KH (R1–R5): cả TPE + Toyota; N = 0 không giữ; nhu cầu meeting CÓ giữ; cùng công ty (`companyIdValue()`); chính KD đang giữ tạo thêm được; chỉ chặn ở TẠO nhu cầu độc lập.
- Nhắc chăm sóc: giao `currentOwnerId()` (= `employees.id` = `personal_todos.user_id`, không cần ánh xạ), list `system_key='company'`, giờ 08:00, tiêu đề `{Phương thức} {Tên KH} – {SĐT}` (không SĐT ⇒ bỏ ` – {SĐT}`). Tối đa 1 nhắc chưa xong / nhu cầu.
- "Sắp hết hạn" dùng `warningDays` có sẵn (T4) — KHÔNG thêm số 7 ngày ở đợt này.
- Nhu cầu cũ (trước tính năng) để trống mức, không tạo nhắc (P6).

## Review Focus
1. 2 KD bấm Tạo cùng lúc cho cùng 1 KH ⇒ chỉ 1 nhu cầu lưu, người sau nhận đúng câu báo (khoá dòng `customers`).
2. Nhu cầu bị bàn giao giữa chừng ⇒ người giữ KH (câu báo, nhắc, danh bạ) là người NHẬN bàn giao, không phải người tạo.
3. Tick nhắc chăm sóc bằng API toggle cũ (web/app cũ chưa cập nhật) ⇒ bị từ chối rõ ràng, không lặng lẽ đánh xong mà không có lịch sử.
4. Nhu cầu Đóng / Lập TKT / tự hết hạn ⇒ không còn nhắc chưa xong nào treo trong Việc công ty.
5. KD không có tài khoản đăng nhập / KH không có SĐT ⇒ vẫn lưu nhu cầu; nhắc tạo không gắn danh bạ (hoặc bỏ qua nhắc + log cảnh báo nếu không có employee hợp lệ).

---

### Task 1: Dữ liệu — cột nhu cầu, màu xe, lịch sử chăm sóc, liên kết nhắc

**Files:**
- Create: `hrm-api/Modules/Assign/Database/Migrations/2026_12_07_000001_add_care_fields_to_customer_demands.php`
  - `meeting_investment_demands`: `care_contact_method` tinyint nullable · `last_cared_at` datetime nullable · `next_care_date` date nullable index (ngày nhắc đang chờ — để Đợt 3 xếp "lịch chăm sóc gần nhất").
  - `customer_demand_vehicle_colors`: id, demand_id (FK cascade, index), color_code varchar(20), unique(demand_id, color_code).
  - `customer_care_logs`: id, company_id, customer_id (index), customer_demand_id nullable (index), employee_id, contact_method tinyint nullable, result text, care_priority_id nullable, care_priority_name varchar(50) nullable, source tinyint (1 Hoàn thành nhắc · 2 Ghi tay · 3 Hệ thống), todo_id nullable, cared_at datetime, created_by, timestamps.
  - `personal_todos`: `customer_demand_id` unsignedBigInteger nullable index.
- Modify: `MeetingInvestmentDemand.php` — thêm vào `$fillable`: `customer_source_id, customer_source_name, care_priority_id, care_contact_method, last_cared_at, next_care_date`; cast `last_cared_at` datetime, `next_care_date` date; quan hệ `vehicleColors()` hasMany, `careLogs()` hasMany, `carePriority()` belongsTo; hằng `CONTACT_METHODS = [1=>'Gọi điện',2=>'Nhắn tin',3=>'Trực tiếp']`, `VEHICLE_COLORS` (mã ⇒ nhãn như Global Constraints).
- Create: `Modules/Assign/Entities/CustomerCareLog.php`, `Modules/Assign/Entities/Meeting/CustomerDemandVehicleColor.php`.
- Modify: `Modules/Assign/Entities/MyTodo/PersonalTodo.php` — fillable `customer_demand_id`, quan hệ `customerDemand()`.
- Test: `tests/Feature/CustomerDemand/CareSchemaTest.php`

- [x] **Step 1:** Test hỏng: `test_columns_exist` (Schema::hasColumn cho 4 cột nhu cầu, `personal_todos.customer_demand_id`, 2 bảng mới); `test_vehicle_colors_cascade_on_demand_delete`.
- [x] **Step 2:** Chạy ⇒ FAIL. **Step 3:** Viết migration + model. **Step 4:** Chạy migration đã cho phép (`--path=…2026_12_07_000001…`) ⇒ test PASS + `php artisan test tests/Feature/CustomerDemand` PASS.
- [x] **Step 5: Commit** `feat(customer-demand): cột chăm sóc, màu xe, lịch sử chăm sóc, liên kết nhắc`.

---

### Task 2: Ràng buộc đăng ký chăm sóc (giữ KH)

**Files:**
- Create: `Modules/Assign/Services/CustomerCareLockService.php`
- Modify: `CustomerDemandWriteService::create()` (L22) — đầu transaction: `DB::table('customers')->where('id',$cid)->lockForUpdate()->first()` rồi `assertNotLocked`.
- Modify: `Modules/Assign/Routes/api.php` (nhóm `/assign/customer-demands`, TRƯỚC `/{id}`) + `CustomerDemandController::careLock`.
- Test: `tests/Feature/CustomerDemand/CareLockTest.php`

**Interfaces:**
- Produces: `CustomerCareLockService::activeLock(int $customerId, int $companyId, int $ownerEmployeeId): ?array` ⇒ `['demand_id'=>int,'owner_id'=>int,'owner_name'=>string,'from'=>Carbon,'to'=>Carbon]` (nhu cầu giữ có hạn xa nhất) · `assertNotLocked(int $customerId, int $companyId, int $ownerEmployeeId, string $customerName): void` ném `ValidationException` key `customer_id` với câu nguyên văn · `lockMessage(array $lock, string $customerName): string`.
- API: `GET /assign/customer-demands/care-lock?customer_id=&host_employee_id=` ⇒ `{locked:bool, message:?string, owner_name, from:'dd/mm/yyyy', to:'dd/mm/yyyy'}` (host mặc định = người đăng nhập). KH ngoài phạm vi xem ⇒ `{locked:false}` (không lộ thông tin).
- Lọc ứng viên bằng SQL (cùng KH theo biểu thức `CustomerDemandSql` có sẵn, DANG_THEO_DOI, chưa gắn dự án), rồi lọc PHP: `effectiveDueDays() > 0`, `trackingStartDate() <= today <= deadlineDate()`, `companyIdValue() === $companyId`, `currentOwnerId() !== $ownerEmployeeId`.

- [x] **Step 1: Test hỏng** (`makeIndependentDemand` + ca nhu cầu meeting qua `makeDemand`):
  - `test_other_salesperson_blocked_with_exact_message` — 422 `errors.customer_id` = câu nguyên văn (tên KH, họ tên KD, `from`/`to` dd/mm/yyyy).
  - `test_same_salesperson_can_create_again` (R5) · `test_zero_due_days_does_not_hold` (R2) · `test_expired_or_closed_or_project_does_not_hold` · `test_meeting_demand_holds` (R3) · `test_other_company_does_not_hold` (R4).
  - `test_after_handover_holder_is_new_owner` (Review Focus 2).
  - `test_care_lock_endpoint_returns_message` + `test_care_lock_endpoint_hides_customer_outside_scope`.
  - `test_update_not_blocked` (sửa nhu cầu cũ không kiểm).
- [x] **Step 2:** FAIL. **Step 3:** Viết service + gắn create + route. **Step 4:** PASS + cả thư mục CustomerDemand PASS.
- [x] **Step 5: Commit** `feat(customer-demand): ràng buộc đăng ký chăm sóc — 1 KH 1 Kinh doanh trong thời gian đăng ký`.

---

### Task 3: Trường mới trên form tạo/sửa (BE)

**Files:**
- Modify: `Modules/Assign/Http/Requests/CustomerDemand/CustomerDemandWriteRequest.php` — chung 2 biến thể: `customer_source_id` required, tồn tại + Hoạt động hoặc đúng id đang lưu (khuôn `vehicle_brand_id`); `care_priority_id` required, thuộc công ty đang làm + đang dùng hoặc đúng id đang lưu; `care_contact_method` required in:1,2,3. Toyota: `vehicle_colors` nullable array, `vehicle_colors.*` distinct in: 9 mã.
- Modify: `CustomerDemandWriteService::variantValues()` (L201) — ghi `customer_source_id` + snapshot `customer_source_name`, `care_priority_id`, `care_contact_method`; Toyota: `syncVehicleColors(MeetingInvestmentDemand $d, array $codes): string` (khuôn `syncProducts` L124, trả ghi chú lịch sử). `FIELD_LABELS` (L169) thêm: Nguồn khách hàng · Mức ưu tiên chăm sóc · Phương thức liên hệ với KH · Màu xe.
- Modify: `CustomerDemandController::formOptions` (L52) — thêm `customer_sources` (getAll Nguồn KH), `care_priorities` (`CustomerCarePriorityService::activeOptions`), `contact_methods`, `vehicle_colors` (Toyota).
- Modify: `CustomerDemandDetailResource` — trả 4 trường + `vehicle_colors` (mã + nhãn) + `customer_source_is_locked`, `care_priority_is_locked`.
- Test: thêm vào `tests/Feature/CustomerDemand/StoreUpdateTest.php`.

**Interfaces:** Consumes Task 1 (cột), Đợt 1 (`customer_sources`, `CustomerCarePriorityService::activeOptions(int,array)`).

- [x] **Step 1: Test hỏng:**
  - `test_create_requires_source_priority_method` — thiếu cả 3 ⇒ 422 có đủ 3 key CÙNG LÚC (validate-form-bao-dong-thoi).
  - `test_create_rejects_locked_source_and_other_company_priority`.
  - `test_toyota_saves_multiple_colors_and_history` — `['pearl','black']` ⇒ 2 dòng; sửa còn `['red']` ⇒ 1 dòng + lịch sử "Màu xe".
  - `test_tpe_ignores_vehicle_colors`.
  - `test_update_keeps_locked_source_id` (nguồn đã khoá mà đang dùng vẫn lưu được).
  - `test_form_options_has_new_lists`.
  - Cập nhật payload mẫu `tpePayload()`/`toyotaPayload()` thêm 3 trường bắt buộc (các ca cũ vẫn xanh).
- [x] **Step 2–4:** FAIL ⇒ code ⇒ PASS cả thư mục CustomerDemand.
- [x] **Step 5: Commit** `feat(customer-demand): Nguồn KH, mức ưu tiên, phương thức liên hệ, màu xe trên nhu cầu độc lập (BE)`.

---

### Task 4: Nhắc chăm sóc + lịch sử chăm sóc (BE lõi)

**Files:**
- Create: `Modules/Assign/Services/CustomerCareService.php`
- Modify: `CustomerDemandWriteService::create()` / `update()` — sau khi lưu gọi `CustomerCareService::scheduleAfterSave($demand, $priorityChanged)`.
- Modify: `Modules/Assign/Services/MyTodo/MyTodoService::toggleTodo()` (L678) — nếu todo có `customer_demand_id` ⇒ ném 422 `"Nhắc chăm sóc khách hàng: dùng Hoàn thành chăm sóc để ghi kết quả"`; todo thường giữ nguyên.
- Routes (`api.php`): `POST /assign/my-todo/todos/{id}/complete-care` · `GET /assign/customer-demands/{id}/care-logs` · `POST /assign/customer-demands/{id}/care-logs`.
- Test: `tests/Feature/CustomerDemand/CareReminderTest.php`

**Interfaces:**
- `CustomerCareService::scheduleAfterSave(MeetingInvestmentDemand $d, bool $priorityChanged): void` — có mức + DANG_THEO_DOI: chưa có nhắc chờ ⇒ tạo; đổi mức ⇒ dời `start_date = max(today, (last_cared_at ?? tracking_start_date) + N mới)`.
- `pendingTodo(MeetingInvestmentDemand $d): ?PersonalTodo`.
- `createReminder(MeetingInvestmentDemand $d, Carbon $date): ?PersonalTodo` — user = `currentOwnerId()` (không có employee hoạt động ⇒ null + `Log::warning`); list `system_key='company'` của user (tạo nếu thiếu qua `MyTodoService::ensureDefaultLists`); `contact_id` = `PersonalContactService::resolveOrCreate($userId, ['name'=>…, 'phone'=>…, 'source'=>PersonalContact::SOURCE_CUSTOMER, 'source_customer_id'=>…])` khi có SĐT; `company_id` = `companyIdValue()`; cập nhật `next_care_date`.
- `completeReminder(PersonalTodo $t, array $data /* result*, contact_method, care_priority_id */): CustomerCareLog` — chỉ `currentOwnerId()` của nhu cầu (403); đánh xong todo; ghi log source 1; cập nhật mức/phương thức/`last_cared_at`; còn DANG_THEO_DOI ⇒ nhắc mới today + N.
- `logManual(MeetingInvestmentDemand $d, array $data): CustomerCareLog` — source 2; dời nhắc chờ về today + N (không có thì tạo). Cho cả nhu cầu meeting (P6: chọn mức lần đầu ⇒ bắt đầu nhắc).
- `cancelPending(MeetingInvestmentDemand $d): void` — xoá nhắc chưa xong, `next_care_date = null`.
- `moveToOwner(MeetingInvestmentDemand $d, int $fromId, int $toId): void` — đổi `user_id` + list + danh bạ của nhắc chờ; ghi log source 3 "Bàn giao chăm sóc từ A sang B".
- `logs(MeetingInvestmentDemand $d): Collection` — mới → cũ, kèm tên NV, nhãn phương thức, mức (snapshot).

- [x] **Step 1: Test hỏng:**
  - `test_create_with_priority_creates_one_company_list_reminder_with_contact` — start_date = today + N, 08:00, tiêu đề đúng khuôn, `contact_id` trỏ danh bạ source 3; `next_care_date` khớp.
  - `test_existing_contact_reused_by_phone`.
  - `test_toggle_rejects_care_todo_but_normal_todo_unchanged` (Review Focus 3).
  - `test_complete_care_requires_result_logs_and_schedules_next` — mức đổi Hot→Cold ⇒ nhắc mới today + 7.
  - `test_complete_care_by_non_owner_forbidden`.
  - `test_manual_log_moves_pending_reminder_to_today_plus_n`.
  - `test_change_priority_on_update_reschedules`.
  - `test_no_phone_creates_reminder_without_contact` (Review Focus 5).
  - `test_care_logs_visible_to_viewer_of_demand_only`.
- [x] **Step 2–4:** FAIL ⇒ code ⇒ PASS + `Modules/Assign/Tests/Feature/MyTodo` + `Modules/Assign/Tests/Feature/PersonalContact` PASS (không đổi luồng nhắc việc thường).
- [x] **Step 5: Commit** `feat(customer-care): nhắc chăm sóc qua Việc công ty + lịch sử chăm sóc (BE)`.

---

### Task 5: Móc vào các luồng kết thúc / chuyển người

**Files:**
- Modify: `CustomerDemandHandoverService::handover()` (L86, trong transaction) ⇒ `CustomerCareService::moveToOwner`.
- Modify: `CustomerDemandCloseService::close()` (L49–55) ⇒ `cancelPending`.
- Modify: `ProspectiveProjectService::syncCustomerDemand()` — nhu cầu chuyển DA_LAP_DU_AN (L1264) ⇒ `cancelPending`; nhu cầu trả về DANG_THEO_DOI (~L1251) ⇒ `scheduleAfterSave($d, false)`.
- Modify: `CloseExpiredCustomerDemandsCommand::handle()` (L87–90) ⇒ `cancelPending`.
- Test: thêm vào `tests/Feature/CustomerDemand/ExpiryHandoverTest.php` + `ProjectQuotationLinkTest.php`.

- [x] **Step 1: Test hỏng:** `test_handover_moves_pending_reminder_and_contact`, `test_close_cancels_pending_reminder`, `test_auto_expire_cancels_pending_reminder`, `test_project_creation_cancels_and_unlink_reschedules` (Review Focus 4).
- [x] **Step 2–4:** FAIL ⇒ code ⇒ PASS cả CustomerDemand.
- [x] **Step 5: Commit** `feat(customer-care): bàn giao chuyển nhắc chăm sóc; đóng / lập TKT / hết hạn huỷ nhắc`.

---

### Task 6: Danh sách nhu cầu — cột + bộ lọc (BE)

**Files:**
- Modify: `CustomerDemandService::applyFilters()` (L288) — `customer_source_ids[]`, `care_priority_ids[]` (giá trị `0` = "Chưa đặt"), `vehicle_colors[]` (Toyota, `exists` bảng màu), `is_due_soon=1` (dùng `warningDays` như `attachDueDate` L70).
- Modify: `CustomerDemandListResource` — `customer_source_name`, `care_priority{id,name,color}`, `care_contact_method(+_text)`, `next_care_date`, `vehicle_colors[]`.
- Modify: `app/ExcelExport/ExportColumnRegistry.php` (L1374) — cột Nguồn KH · Mức ưu tiên · Phương thức liên hệ · Lịch chăm sóc kế tiếp; Toyota (L2338) thêm Màu xe.
- Test: `tests/Feature/CustomerDemand/ListTest.php` + `ExportColumnsTest.php`.

- [x] **Step 1: Test hỏng:** lọc nguồn, lọc mức gồm "Chưa đặt", lọc màu xe Toyota (≥1 màu trùng), `is_due_soon`, cột mới trong resource + export.
- [x] **Step 2–4:** FAIL ⇒ code ⇒ PASS. **Step 5: Commit** `feat(customer-demand): lọc + cột Nguồn KH, mức ưu tiên, màu xe, sắp hết hạn`.

---

### Task 7: Web — form nhu cầu + cảnh báo giữ KH ngay khi chọn KH

**Files:**
- Modify: `hrm-client/components/assign/CustomerDemandFormModal.vue`
  - Hàng "Kinh doanh chủ trì" (L188–211) → giữ; thêm hàng **Nguồn khách hàng *** (V2BaseSelectInModal, 🔒 khi khoá) + **Thời gian đăng ký chăm sóc** (chỉ xem) theo A15/N4; hàng **Mức ưu tiên chăm sóc *** (nút chọn đặc màu theo mức) + **Phương thức liên hệ với KH *** (3 nút icon); Toyota thêm **Màu xe** chọn nhiều (chip chấm màu + ×) ngay sau Loại xe.
  - `watch` khách hàng + Kinh doanh chủ trì ⇒ gọi `GET care-lock`; `locked` ⇒ ô Khách hàng viền đỏ + câu báo nguyên văn dưới ô (không đợi Lưu); 422 `customer_id` khi Lưu hiện cùng chỗ.
  - `requiredErrors` (~L1004) thêm 3 trường bắt buộc (báo đồng thời); `variantPayload` (L976) gửi trường mới.
- Test: `HRM/e2e/tests/assign/customer-demand-care.spec.ts` (+ chạy lại `customer-demand-create.spec.ts`, `customer-demand-toyota.spec.ts`).

- [x] **Step 1: Test hỏng (e2e, namdangit + vai trò tạm):** Lưu form rỗng ⇒ đỏ cùng lúc Nguồn / Mức / Phương thức (và các ô cũ), không gọi API; chọn KH đang được KD khác giữ (fixture SQL tạo nhu cầu của NV khác) ⇒ câu báo hiện NGAY dưới ô KH trước khi bấm Lưu; Toyota (chặn form-options `variant:'toyota'`): chọn 2 màu ⇒ payload `vehicle_colors` đúng 2 mã; tạo đủ ⇒ 200, mở Sửa thấy lại đủ giá trị.
- [x] **Step 2–4:** FAIL ⇒ code ⇒ PASS + chạy lại 2 spec cũ (cập nhật bước điền form cho trường bắt buộc mới).
- [x] **Step 5: Commit** `feat(customer-demand): form nhu cầu — Nguồn KH, mức ưu tiên, phương thức liên hệ, màu xe, cảnh báo giữ KH`.

---

### Task 8: Web — danh sách: cột, bộ lọc, Ghi chăm sóc, Lịch sử chăm sóc

**Files:**
- Modify: `hrm-client/components/assign/CustomerDemandList.vue` — cột (L543–563): Nguồn KH, Mức ưu tiên (nhãn đặc màu HOT/WARM/COLD; trống = "Chưa đặt"), Phương thức, Lịch chăm sóc kế tiếp, Toyota: Màu xe; `filterFields()` (L479): Nguồn KH, Mức ưu tiên (chọn nhiều + Chưa đặt), Sắp hết hạn, Toyota: Màu xe; `getRowActions` (L882): **Ghi chăm sóc** (chỉ Kinh doanh hiện tại, DANG_THEO_DOI) + **Lịch sử chăm sóc**.
- Create: `hrm-client/components/assign/CustomerCareLogModal.vue` (form Ghi chăm sóc / Hoàn thành chăm sóc dùng chung: Phương thức · Kết quả * · Mức sau lần này) + `CustomerCareHistoryModal.vue` (dòng thời gian mới → cũ).
- Test: `HRM/e2e/tests/assign/customer-demand-care.spec.ts`.

- [x] **Step 1: Test hỏng:** lọc theo Mức "Hot" ra đúng nhu cầu; Ghi chăm sóc thiếu Kết quả ⇒ báo dưới ô; đủ ⇒ Lịch sử chăm sóc có dòng mới đúng người/phương thức/kết quả; người không phải Kinh doanh hiện tại không thấy nút Ghi chăm sóc.
- [x] **Step 2–4:** FAIL ⇒ code ⇒ PASS cả spec + `customer-demand-*.spec.ts`.
- [x] **Step 5: Commit** `feat(customer-care): danh sách nhu cầu — cột, lọc, Ghi chăm sóc, Lịch sử chăm sóc`.

---

### Task 9: Web — Việc của tôi: tick nhắc chăm sóc mở Hoàn thành chăm sóc

**Files:**
- Modify: `hrm-client/pages/assign/my-todo/index.vue` — `doToggle(item)` (L463): `item.customer_demand_id` ⇒ mở `CustomerCareLogModal` chế độ hoàn thành (gọi `complete-care`), KHÔNG gọi toggle; todo thường giữ nguyên.
- Modify: `components/TodoItem.vue` (L13) — nhãn nhỏ "Chăm sóc nhu cầu" + bấm tên mở nhu cầu.
- Modify BE resource danh sách todo (nơi trả item cho `my-todo`) — thêm `customer_demand_id`.
- Test: `HRM/e2e/tests/assign/customer-demand-care.spec.ts` + chạy lại spec my-todo hiện có (`HRM/e2e/tests/**/my-todo*`).

- [x] **Step 1: Test hỏng:** nhắc chăm sóc tick ⇒ mở modal (không đánh xong ngay); nhập kết quả, đổi mức Cold ⇒ nhắc cũ xong, nhắc mới ngày today + 7; nhắc thường tick 1 chạm như cũ.
- [x] **Step 2–4:** FAIL ⇒ code ⇒ PASS toàn bộ spec my-todo.
- [x] **Step 5: Commit** `feat(customer-care): Việc của tôi — hoàn thành nhắc chăm sóc ghi kết quả`.

---

## Thứ tự & phụ thuộc
1 → 2, 3 (song song được) → 4 → 5 → 6 → 7 → 8 → 9. Đợt 3 (API app) dùng `next_care_date`, `CustomerCareLockService`, `CustomerCareService::logs`.

## Ngoài phạm vi Đợt 2
Màn app (Đợt 4) · API riêng cho app: danh sách 3 chế độ, KH 6 tình trạng, Tổng quan (Đợt 3) · báo cáo theo kênh nguồn · các minor hoãn của Đợt 1.

## Migration sẽ xin chạy (DB local `db_gop_6_11`)
- `Modules/Assign/Database/Migrations/2026_12_07_000001_add_care_fields_to_customer_demands.php` — thêm 3 cột nhu cầu, cột `personal_todos.customer_demand_id`, 2 bảng mới. Không UPDATE/DELETE dữ liệu cũ.

### Checkpoint — 06/12/2026
Vừa hoàn thành: Task 1–9 (nhánh gop_db-tao-nhu-cau-doc-lap, chưa push).
- hrm-api: 1bb1ffb85 (T1) · c51a164cf (T2) · 239fdb825 (T3) · a1d939869 (T4) · ccafb6f82 (T5) · e48101479 (T6) · 7dfce6a50 (T8 BE) · c15b180b3 (T9 BE)
- hrm-client: 2d83d1f31 (T7) · a65f3b57a (T8) · a5063a0c4 (T9)
- Migration `2026_12_07_000001_add_care_fields_to_customer_demands` đã chạy lẻ `--path` vào db_gop_6_11.
- Test: tests/Feature/CustomerDemand 145+ passed; MyTodo 9 passed; e2e `HRM/e2e/tests/assign/customer-demand-care.spec.ts` 9/9, `customer-demand-create.spec.ts` 8/8 (đã cập nhật).
- Rà soát toàn nhánh xong, sửa 1 lượt C1 · I1–I4 · M1: api 81e9b74d8 · client f365e51b7. Test cuối: CustomerDemand 151 · MyTodo 9 · e2e care 10/10 · create 8/8.
- Rulings + minor hoãn (M3–M5): `ledger.md` cùng thư mục.
Đang làm dở: —
Bước tiếp theo: user kiểm tay trên web; push khi user cho; Đợt 3 (tồn T5–T8).
Blocked:
