# API app CSKH trước bán — Đợt 3a (Nhu cầu · Khách hàng · Tổng quan · Tạo nhanh KH) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Cung cấp API hrm-api cho các màn app CSKH trước bán: danh sách nhu cầu 3 chế độ xem, Tổng quan (khối đầu + 8 ô + Chăm sóc hôm nay), Khách hàng tôi đã từng đăng ký + chi tiết, Tìm KH, Tạo nhanh KH.

**Architecture:** Mở rộng `CustomerDemandService` (thêm tham số sắp xếp / nhóm / lọc, dùng chung web) và thêm 1 controller mới `CustomerCareAppController` (prefix `assign/customer-care-app`), gọi 2 service mới: `CustomerCareOverviewService` (đếm Tổng quan) và `MyCareCustomerService` (KH tôi đã từng đăng ký + tình trạng). Mọi phép "đang đăng ký" tính trong PHP bằng đúng các hàm đang dùng cho ràng buộc (`effectiveDueDays`, `trackingStartDate`, `deadlineDate`), không viết lại bằng SQL. Tạo nhanh KH là route mới, dựng đủ payload rồi đi qua `SaveCustomerRequest` + `CustomerService::save` có sẵn.

**Tech Stack:** Laravel 8 (nwidart modules), PHPUnit trên DB local `db_gop_6_11`.

**Spec:** `../app-cskh-truoc-ban/design.md` (A10–A24; A24 là bản chốt cuối cho CS-30/32, T5b, T8) · `../app-cskh-truoc-ban/plan.md` (bảng tồn T1–T9) · `../rang-buoc-dang-ky-cham-soc/design.md` (R1–R5) · `../muc-do-uu-tien-cham-soc/design.md`. Bản vẽ Pen `meeting-mobile.pen` khu CSKH (duyệt 06/12).

**Repo / nhánh:** hrm-api · `gop_db-tao-nhu-cau-doc-lap` (worktree `websites/wt-tao-nhu-cau-doc-lap/hrm-api`). Không đụng hrm-client, TPE_APP.

**Ngoài phạm vi (Đợt 3b, plan riêng):** báo giá nhanh (lưu báo giá phẳng từ app, Loại xe cho báo giá Toyota + `assertSubmittable` theo cổng, bảng `quotation_product_picker`, API tìm hàng của app).

## Global Constraints

- Không đổi hành vi web đang chạy: tham số mới chỉ có tác dụng khi được gửi; không gửi thì danh sách / xuất / in như cũ.
- Toyota tách theo cấu hình cổng `CUSTOMER_DEMAND_FORM=toyota`; không đổi TPE vì Toyota.
- "Đang đăng ký chăm sóc" (giữ KH) = nhu cầu Đang theo dõi, chưa gắn dự án TKT, `effectiveDueDays() > 0`, hôm nay trong [`trackingStartDate()`, `deadlineDate()`] — đúng luật `CustomerCareLockService::activeLock` (R1–R5).
- Người phụ trách = `CustomerDemandSql::OWNER` / `currentOwnerId()`; người chủ trì gốc = `CustomerDemandSql::ORIGINAL_HOST`.
- "KH tôi đã từng đăng ký" = KH của nhu cầu (mọi trạng thái) mà tôi là chủ trì gốc, HOẶC đang phụ trách, HOẶC là người nhận một lần bàn giao (`customer_demand_histories.action = 'handover'` và `to_employee_id = tôi`).
- "Hết hạn 7 ngày qua" = nhu cầu `status = DA_DONG`, `closed_at >= hôm nay − 7 ngày`, có dòng lịch sử `action = 'close'` với `note = CustomerDemandHistory::AUTO_CLOSE_NOTE`.
- "Đã chốt hợp đồng" (ô Tổng quan, T8): `hrm_contracts.type = 1` (HĐ gốc), trạng thái từ "KH đã ký" trở đi = `status IN (17, 6, 19, 20, 21, 22, 12, 11, 10, 18, 7, 8, 9)` (tức KHÔNG thuộc 3 Đang tạo · 13 Không duyệt · 2/14/15 Chờ duyệt · 16 Chờ KH ký · 1 Đã duyệt cũ), `sign_date` trong tháng hiện tại, `quotation_id` → `quotations.customer_demand_id` → nhu cầu có `created_by` = tôi.
- Báo giá "của tôi" = `quotations.created_by` = id nhân viên HRM của tôi.
- Mọi danh sách khách hàng ra app đi qua đúng luật che SĐT của web (`CustomerListResource`) khi KH không phải "của mình".
- Test: PHPUnit chạy trên DB local thật, tự dọn dữ liệu (khuôn `tests/Feature/CustomerDemand/*Fixture`). Không để sót dòng.
- Chạy migration: CHỈ `2026_11_28_000001_add_annex_columns_to_hrm_contracts` (thêm 7 cột phụ lục vào `hrm_contracts`, có `type` mặc định 1), chạy lẻ bằng `--path`, sau khi user cho phép. Các migration pending khác KHÔNG chạy.

## Review Focus

1. Nhân viên nhiều công ty: "đang đăng ký" và Tổng quan phải tính theo công ty CỦA NHU CẦU, không theo công ty đang chọn.
2. Nhu cầu từ meeting (meeting_id có giá trị): KH, công ty, chủ trì gốc lấy từ `meetings` — mọi truy vấn mới phải JOIN qua `CustomerDemandSql::joinMeetings`.
3. Nhu cầu N = 0 (không thời hạn) không bao giờ "đang đăng ký" và không bao giờ "Hết hạn".
4. Nhân viên đã nghỉ / không có nhu cầu nào: mọi endpoint trả số 0 / danh sách rỗng, không lỗi 500.
5. KH cá nhân của người khác lọt qua CS-31 chi tiết bằng cách dò id (phải 404 nếu không thuộc "đã từng đăng ký" và không nằm trong phạm vi xem KH của web).

---

### Task 0: Chuẩn bị DB local (xin phép trước)

- [x] **Step 1:** `php artisan migrate --path=database/migrations/2026_11_28_000001_add_annex_columns_to_hrm_contracts.php --pretend` → đọc SQL: chỉ `ALTER TABLE hrm_contracts ADD ...`.
- [x] **Step 2:** (sau khi user cho phép) chạy đúng lệnh trên không `--pretend`. Expected: `Migrated: 2026_11_28_000001_add_annex_columns_to_hrm_contracts`. `Schema::hasColumn('hrm_contracts','type')` → true.

### Task 1: Danh sách nhu cầu — sắp theo lịch chăm sóc, sắp theo nhóm, lọc Loại xe, lọc Hết hạn 7 ngày qua

**Files:**
- Modify: `Modules/Assign/Services/CustomerDemandService.php` (`applySort`, `applyFilters`, `attachCustomer`)
- Modify: `Modules/Assign/Transformers/CustomerDemand/CustomerDemandListResource.php` (thêm trường)
- Test: `tests/Feature/CustomerCareApp/DemandListAppTest.php` (mới)

**Interfaces:**
- Produces (tham số GET `assign/customer-demands`):
  - `sort=care_schedule` → `ORDER BY meeting_investment_demands.next_care_date IS NULL, next_care_date ASC, id DESC`.
  - `group_by=owner` → trước khi sắp như trên, xếp theo họ tên người phụ trách (`employee_infos.fullname` của `OWNER`) `ASC`, rồi `OWNER` (để nhóm trùng tên không trộn).
  - `group_by=ward` → xếp theo tên phường/xã của KH (`wards.name`, KH có `ward_id` NULL xuống cuối), rồi `ward_id`.
  - `vehicle_brand_ids` (mảng hoặc chuỗi phẩy, dùng `listParam`) → `whereIn('meeting_investment_demands.vehicle_brand_id', …)`.
  - `expired_recent=1` → điều kiện "Hết hạn 7 ngày qua" (Global Constraints); BỎ QUA tham số `status` khi có cờ này.
- Produces (trường mới trên mỗi dòng): `ward_id`, `ward_name`, `province_name`, `owner_name` (nếu đã có thì giữ nguyên tên trường đang dùng), `next_care_date` (đã có từ Đợt 2).

- [x] **Step 1: Viết test fail** — `DemandListAppTest`:
  - `test_sort_care_schedule_nearest_first_nulls_last`: 3 nhu cầu của HOST 27 với `next_care_date` = +5, +1, NULL → `?only_mine=1&sort=care_schedule` trả đúng thứ tự [+1, +5, NULL].
  - `test_group_by_owner_orders_by_owner_name`: nhu cầu của 27 và 28 → `?group_by=owner&sort=care_schedule` các dòng của người tên đứng trước theo bảng chữ cái nằm liền nhau ở đầu.
  - `test_group_by_ward_null_ward_last`: KH có ward và KH `ward_id` NULL → dòng KH không phường/xã ở cuối.
  - `test_filter_vehicle_brand_ids`: 2 nhu cầu brand khác nhau → lọc 1 brand ra đúng 1.
  - `test_expired_recent_only_auto_closed_within_7_days`: (a) cron đóng 3 ngày trước → có; (b) cron đóng 10 ngày trước → không; (c) đóng tay 2 ngày trước → không; (d) gửi kèm `status=1` vẫn ra (a).
  - `test_without_new_params_order_unchanged`: không gửi tham số mới → thứ tự `created_at DESC` như cũ.
- [x] **Step 2:** `php -d error_reporting=0 artisan test tests/Feature/CustomerCareApp/DemandListAppTest.php` → Expected: FAIL (thứ tự / số dòng sai).
- [x] **Step 3:** Cài đặt. JOIN cần cho `group_by`: `employee_infos` qua `employees.employee_info_id` của `OWNER`; `customers` + `wards` qua `CustomerDemandSql::CUSTOMER_ID` — dùng LEFT JOIN và chỉ thêm khi có `group_by` để câu COUNT phân trang của web không đổi. Cờ `expired_recent` dùng `whereExists` trên `customer_demand_histories`.
- [x] **Step 4:** Chạy lại test → PASS; chạy `tests/Feature/CustomerDemand/ListTest.php` → PASS (web không đổi).
- [x] **Step 5:** Commit `feat(customer-care-app): danh sách nhu cầu sắp theo lịch chăm sóc, nhóm KD/phường xã, lọc loại xe + hết hạn 7 ngày`.

### Task 2: Đầu nhóm cho chế độ Kinh doanh / Thị trường

**Files:**
- Modify: `Modules/Assign/Services/CustomerDemandService.php` (method mới `groups(Request): array`)
- Modify: `Modules/Assign/Http/Controllers/Api/V1/CustomerDemandController.php` (`groups`)
- Modify: `Modules/Assign/Routes/api.php` (`GET /assign/customer-demands/groups`, khai TRƯỚC `/{id}`)
- Test: `tests/Feature/CustomerCareApp/DemandGroupsTest.php`

**Interfaces:**
- Produces: `GET assign/customer-demands/groups?group_by=owner|ward&<mọi bộ lọc của danh sách>` → `data: [{key, name, sub_name, count, nearest_deadline}]`, cùng thứ tự với Task 1. `owner`: `key` = employee id, `name` = họ tên, `is_me` bool. `ward`: `key` = ward_id hoặc `null`, `name` = tên phường/xã hoặc "Chưa có phường/xã", `sub_name` = tỉnh/TP. `nearest_deadline` = hạn đăng ký chăm sóc gần nhất (Y-m-d) trong nhóm, tính bằng `deadlineDate()` của các nhu cầu còn hạn; không có thì `null`.
- Consumes: `baseQuery()` của Task 1 (cùng bộ lọc + phân quyền).

- [x] **Step 1: Viết test fail** — `test_groups_owner_counts_match_list` (tổng `count` = `total` của danh sách cùng bộ lọc); `test_groups_ward_null_group_last`; `test_groups_respects_filters` (lọc `care_priority_ids` thì số trong nhóm giảm theo); `test_group_by_invalid_returns_422`.
- [x] **Step 2:** Chạy → FAIL (404 route).
- [x] **Step 3:** Cài đặt: lấy id + khoá nhóm từ `baseQuery` (không phân trang), gom trong PHP; `nearest_deadline` nạp model theo lô (khuôn `attachDueDate`).
- [x] **Step 4:** Chạy → PASS.
- [x] **Step 5:** Commit `feat(customer-care-app): API đầu nhóm danh sách nhu cầu theo KD / phường xã`.

### Task 3: Tổng quan — khối đầu + 8 ô

**Files:**
- Create: `Modules/Assign/Services/CustomerCareApp/CustomerCareOverviewService.php`
- Create: `Modules/Assign/Http/Controllers/Api/V1/CustomerCareAppController.php` (`overview`)
- Modify: `Modules/Assign/Routes/api.php` (group `/assign/customer-care-app`, `GET /overview`)
- Test: `tests/Feature/CustomerCareApp/OverviewTest.php`

**Interfaces:**
- Produces: `CustomerCareOverviewService::heldDemands(int $employeeId): Collection` (nhu cầu tôi ĐANG đăng ký, đã nạp `meeting`, `internalBusinessScope`, `carePriority`) — Task 5 dùng lại.
- Produces: `GET assign/customer-care-app/overview` →
  ```
  data: {
    held: { customers: int, by_priority: [{id|null, name, color, count}] },   // id null = "Chưa đặt"
    tiles: {
      care_today: {count, overdue},           // nhắc chăm sóc chưa xong của tôi, start_date <= hôm nay; overdue = start_date < hôm nay
      no_priority: {count},                   // nhu cầu tôi phụ trách, Đang theo dõi, care_priority_id NULL
      due_soon: {count},                      // = danh sách only_mine=1&is_due_soon=1 (cùng applyDueSoon)
      expired_recent: {count},                // = danh sách employee_id=tôi&expired_recent=1
      quotations_draft: {count},              // quotations created_by tôi, status 1
      quotations_pending: {count},            // status 2, 3
      no_quotation: {count},                  // nhu cầu tôi phụ trách Đang theo dõi, không có quotations.customer_demand_id trỏ tới
      contracts_signed_month: {count}         // T8, Global Constraints
    }
  }
  ```
  `by_priority` xếp theo `sort_order` của mức, "Chưa đặt" cuối; chỉ gồm mức có count > 0.

- [x] **Step 1: Viết test fail** — mỗi ô 1 test, đối chiếu số với danh sách tương ứng khi có:
  - `test_held_counts_distinct_customers_and_priority_split` (2 nhu cầu cùng KH → 1 KH; nhu cầu N = 0 không tính; nhu cầu của 28 không tính).
  - `test_care_today_counts_overdue`; `test_no_priority`; `test_due_soon_matches_list_total`; `test_expired_recent_matches_list_total`.
  - `test_quotation_tiles` (tạo báo giá tạm status 1, 2, 3 của 27).
  - `test_no_quotation_excludes_demand_with_quotation`.
  - `test_contracts_signed_month`: HĐ status 17 ký trong tháng từ báo giá gắn nhu cầu 27 tạo → 1; status 6 → vẫn tính; status 16 → không; ký tháng trước → không; nhu cầu do 28 tạo → không; phụ lục `type = 2` → không.
  - `test_multi_company_uses_demand_company` (Review Focus 1).
  - `test_employee_without_data_returns_zeros`.
- [x] **Step 2:** Chạy → FAIL (404).
- [x] **Step 3:** Cài đặt. `due_soon` / `expired_recent` gọi `CustomerDemandService::list` với Request dựng sẵn và lấy `total()` để chắc khớp số với danh sách.
- [x] **Step 4:** Chạy → PASS.
- [x] **Step 5:** Commit `feat(customer-care-app): API Tổng quan (khối KH đang đăng ký + 8 ô)`.

### Task 4: Chăm sóc hôm nay

**Files:**
- Modify: `CustomerCareOverviewService.php` (`careToday(int $employeeId): array`), `CustomerCareAppController.php` (`careToday`), routes (`GET /assign/customer-care-app/care-today`)
- Test: `tests/Feature/CustomerCareApp/CareTodayTest.php`

**Interfaces:**
- Produces: `data: [{todo_id, demand_id, customer_id, customer_name, priority: {id,name,color}|null, contact_method, contact_method_text, contact_name, contact_phone, start_date, days_overdue}]` — nhắc chưa xong của tôi có `customer_demand_id`, `start_date <= hôm nay`. Xếp: trễ hẹn trước (`start_date` tăng dần), rồi theo `sort_order` của mức (Chưa đặt cuối), rồi `todo_id`. Tối đa 50 dòng.

- [x] **Step 1: Viết test fail** — `test_overdue_first_then_priority_order`; `test_excludes_completed_and_future_and_others`; `test_contact_fields_from_demand`.
- [x] **Step 2:** Chạy → FAIL.
- [x] **Step 3:** Cài đặt (eager-load `customerDemand.carePriority`, tránh N+1).
- [x] **Step 4:** Chạy → PASS.
- [x] **Step 5:** Commit `feat(customer-care-app): API Chăm sóc hôm nay`.

### Task 5: Khách hàng tôi đã từng đăng ký (CS-30 / CS-30b)

**Files:**
- Create: `Modules/Assign/Services/CustomerCareApp/MyCareCustomerService.php`
- Modify: `CustomerCareAppController.php` (`customers`), routes (`GET /assign/customer-care-app/customers`)
- Test: `tests/Feature/CustomerCareApp/MyCustomersTest.php`

**Interfaces:**
- Produces: `MyCareCustomerService::everCustomerIds(int $employeeId): array` và `MyCareCustomerService::careStatus(int $customerId, int $employeeId): array` — Task 6 dùng lại.
- Tình trạng mỗi KH (xét MỌI nhu cầu của KH, mọi Kinh doanh), lấy theo thứ tự ưu tiên:
  1. `mine_active` — tôi đang đăng ký (nếu nhiều nhu cầu, lấy hạn xa nhất): `{from, to, days_left, priority, contact_method}`.
  2. `other_active` — KD khác đang đăng ký: `{from, to, owner_name}`.
  3. `contracted` — KH có HĐ gốc trạng thái từ "KH đã ký" trở đi, lập từ báo giá gắn một nhu cầu của KH này (mọi KD), lấy HĐ ký gần nhất: `{contract_code, sign_date, total_after_vat, owner_name}`.
  4. `expired` / `closed` — nhu cầu không còn giữ gần nhất (theo `closed_at`, rồi `id`): `expired` khi đóng tự động do hết hạn HOẶC còn Đang theo dõi nhưng đã quá `deadlineDate()`; `closed` khi đóng tay (`{closed_at, owner_name, note}`) hoặc đã lập dự án TKT (`closed` kèm `reason: 'project'`).
- Produces: `GET assign/customer-care-app/customers?province_id=&customer_type=&care_status=a,b&only_active=1&current_page=&per_page=` → phân trang kiểu web (`data`, `meta.total`, `current_page`). Mỗi dòng: `id, code, fullname, customer_type, tax_code, mobile, province_name, ward_name, care_status {key, …}, active_demand_count, my_quotation_count`. `only_active=1` = chỉ `mine_active`. Xếp: `mine_active` theo `to` tăng dần, rồi các KH còn lại theo `fullname`.
- SĐT: KH trong tập "đã từng đăng ký" là KH của mình ⇒ không che.

- [x] **Step 1: Viết test fail**:
  - `test_ever_registered_includes_original_host_current_owner_and_handover_recipient` (nhu cầu 28 tạo rồi bàn giao cho 27 → KH có trong danh sách của 27; và vẫn có trong danh sách của 28).
  - `test_excludes_customers_never_registered`.
  - `test_status_priority_mine_active_over_contracted` / `test_other_active` / `test_contracted` / `test_expired_auto_closed` / `test_expired_still_open_past_deadline` / `test_closed_manual` / `test_closed_project`.
  - `test_n_zero_never_active_nor_expired` (Review Focus 3).
  - `test_filter_care_status_and_only_active`; `test_sort_mine_active_by_deadline_then_name`.
  - `test_meeting_demand_customer_from_meeting` (Review Focus 2).
- [x] **Step 2:** Chạy → FAIL.
- [x] **Step 3:** Cài đặt: `everCustomerIds` bằng 1 câu SQL (`CUSTOMER_ID` của nhu cầu thoả 1 trong 3 điều kiện); tình trạng tính trong PHP theo lô cho cả tập (nạp nhu cầu + HĐ của các KH 1 lượt), lọc / xếp / phân trang trong PHP.
- [x] **Step 4:** Chạy → PASS.
- [x] **Step 5:** Commit `feat(customer-care-app): API khách hàng tôi đã từng đăng ký + tình trạng`.

### Task 6: Chi tiết khách hàng (CS-31 / CS-31b)

**Files:**
- Modify: `MyCareCustomerService.php` (`detail(int $customerId, int $employeeId): ?array`), `CustomerCareAppController.php` (`customer`), routes (`GET /assign/customer-care-app/customers/{id}`)
- Test: `tests/Feature/CustomerCareApp/MyCustomerDetailTest.php`

**Interfaces:**
- Produces: `data: {customer: {id, code, fullname, customer_type, tax_code, mobile, address, province_name, ward_name, contact: {fullname, phone, role}|null}, care_status: {…như Task 5}, care_lock: {locked, message}, my_quotations: [{id, code, status, status_text, total_after_vat, created_at}] (tối đa 20, mới nhất trước)}`.
- Quyền xem: KH thuộc `everCustomerIds` HOẶC `CustomerService::isVisible($id)` (phạm vi xem KH của web) — ngoài cả hai ⇒ 404. KH không thuộc tập của mình ⇒ SĐT che theo luật `CustomerListResource`.
- Danh sách NHU CẦU của KH: app gọi danh sách có sẵn `GET assign/customer-demands?customer_id={id}` (phạm vi xem nhu cầu) — không làm ở đây.
- `care_lock`: dùng `CustomerCareLockService::activeLock` với công ty đang chọn + tôi, câu báo `lockMessage`.

- [x] **Step 1: Viết test fail** — `test_detail_of_ever_customer`; `test_detail_visible_via_web_scope`; `test_detail_hidden_customer_404` (Review Focus 5: KH cá nhân của người khác, không trong phạm vi); `test_care_lock_when_other_holds`; `test_my_quotations_only_mine`.
- [x] **Step 2:** Chạy → FAIL.
- [x] **Step 3:** Cài đặt.
- [x] **Step 4:** Chạy → PASS.
- [x] **Step 5:** Commit `feat(customer-care-app): API chi tiết khách hàng cho app`.

### Task 7: Tìm khách hàng (CS-32) — dùng lại API danh sách KH của web

**Files:**
- Test: `tests/Feature/CustomerCareApp/CustomerSearchContractTest.php` (chỉ test, không sửa code nếu xanh)

**Interfaces:**
- Consumes: `GET assign/customers?keyword=&current_page=&per_page=` (CustomerController::index → `CustomerService::index` + `CustomerListResource`). App dùng nguyên API này cho CS-32.

- [x] **Step 1: Viết test** ghi lại hợp đồng app dựa vào: `test_keyword_finds_organization_in_scope`; `test_individual_of_other_hidden_unless_exact_phone` (gõ đúng trọn SĐT → hiện); `test_individual_of_other_phone_masked` (SĐT trả về che); `test_own_individual_visible_with_phone`.
- [x] **Step 2:** Chạy. Expected: PASS ngay (đây là test hợp đồng cho hành vi có sẵn — ghi `Ruling` vào ledger). Nếu FAIL: dừng, báo user (lệch luật bảo mật web là việc ngoài đợt này).
- [x] **Step 3:** Commit `test(customer-care-app): khoá hợp đồng API tìm KH cho app (CS-32)`.

### Task 8: Tạo nhanh khách hàng (CS-18 / CS-18b)

**Files:**
- Create: `Modules/Assign/Http/Requests/Customer/QuickCreateCustomerRequest.php`
- Modify: `Modules/Assign/Http/Controllers/Api/V1/CustomerController.php` (`quickStore`)
- Modify: routes: `POST /assign/customers/quick` + `erpPermission:master_data.khach_hang.create` (cùng quyền nút Thêm khách hàng web), khai TRƯỚC `POST /{id}`
- Test: `tests/Feature/CustomerCareApp/QuickCreateCustomerTest.php`

**Interfaces:**
- Payload: `customer_type` * (1 = Cá nhân; 2–5 = Tổ chức theo 4 loại web), `fullname` *, Cá nhân: `phone` *; Tổ chức: `tax_code` *, `contact: {fullname *, phone *, role *}`; `province_id` *, `ward_id` *, `address` (không bắt buộc).
- BE dựng payload đủ rồi merge vào request trước khi `app(SaveCustomerRequest::class)`: `nation_id = 1`; Cá nhân `phones = [phone]`; Tổ chức `contacts = [{fullname, phones: [phone], role}]`, `deputies = [{name: contact.fullname, role: contact.role}]`, `invoice_export_address` = "address, tên phường/xã, tên tỉnh/TP" (bỏ phần rỗng); `apartment_number = address`. Gọi `CustomerService::save` trong transaction như `store`.
- Response 200: `data: {id, code, fullname, customer_type, contact: {id, fullname, phone}|null}` (đủ để app điền form nhu cầu).
- Lỗi 422: đổi khoá lỗi về ô của app (`phones.0` → `phone`, `contacts.0.phones.0` → `contact.phone`, …). SĐT / MST trùng ⇒ thêm `duplicate_customer: {id, fullname}` (tra theo khớp ĐÚNG trọn SĐT / MST — cùng mức lộ thông tin như luật web cho phép khi gõ đúng SĐT).

- [x] **Step 1: Viết test fail** (actor có quyền `master_data.khach_hang.create` — kiểm bằng tinker trước; thiếu thì gán vai trò tạm theo memory "local dev được cấp quyền để test", dọn sau): `test_quick_create_individual`; `test_quick_create_organization_fills_deputy_and_invoice_address`; `test_missing_fields_422_with_app_keys`; `test_duplicate_phone_returns_duplicate_customer`; `test_without_permission_403`. tearDown xoá KH + liên hệ + người đại diện đã tạo.
- [x] **Step 2:** Chạy → FAIL (404).
- [x] **Step 3:** Cài đặt.
- [x] **Step 4:** Chạy → PASS; chạy lại test màn KH web đang có (nếu có trong `tests/`) → PASS.
- [x] **Step 5:** Commit `feat(customer-care-app): API tạo nhanh khách hàng cho app`.

### Task 9: Chạy toàn bộ + tài liệu API

- [x] **Step 1:** `php -d error_reporting=0 artisan test tests/Feature/CustomerCareApp tests/Feature/CustomerDemand` → toàn bộ PASS; đếm lại bảng `personal_todos`, `meeting_investment_demands`, `customers`, `hrm_contracts`, `quotations` không sót dòng test.
- [x] **Step 2:** Viết `api-app-cskh/api.md` (danh sách endpoint, tham số, mẫu response) cho Đợt 4 (TPE_APP) — tài liệu, không phải source.
- [x] **Step 3:** Cập nhật `../app-cskh-truoc-ban/plan.md` (Đợt 3a CODE XONG + commit) và memory.

## Câu hỏi còn mở (chốt khi user duyệt plan)

1. Nhu cầu đã **lập dự án TKT** (chỉ TPE) hiện ở CS-30 là tình trạng nào? Plan đang để: nhóm **Đã đóng**, ghi "Đã lập dự án TKT".
2. Ô Tổng quan "Sắp hết hạn", "KH vừa hết hạn", "Chưa có báo giá", "Chưa đặt mức" đếm **số nhu cầu** (khớp số dòng khi chạm mở danh sách nhu cầu), không đếm số KH. "Đã chốt hợp đồng" đếm số hợp đồng.
3. Tạo nhanh KH dùng **cùng quyền "Thêm khách hàng"** như web; Kinh doanh không có quyền này thì app ẩn nút Tạo khách hàng mới.

### Checkpoint — 06/12/2026
Vừa hoàn thành: Task 0–9 CODE XONG — api ab3cc97ac · 3c235a2de · 48b4e32e2 · 25a7c0b00 + fix review 048935765 (chưa push). Migration 2026_11_28_000001 đã chạy lẻ vào db_gop_6_11.
Test: tests/Feature/CustomerCareApp 49/49 · CustomerDemand 151/151 · MyTodo 9/9. Quyết định + lỗi nhỏ để lại: `ledger.md`. Tài liệu API cho app: `api.md`.
Bước tiếp theo: user chốt các điểm còn mở (tình trạng `tracking`, thứ tự với HĐ) → Đợt 3b (báo giá nhanh) hoặc Đợt 4 (app).
Blocked:
