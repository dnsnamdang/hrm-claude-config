# Đợt 1 — Web: cấu hình + danh mục CSKH trước bán — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Trên web có sẵn danh mục **Nguồn khách hàng**, màn cấu hình **Mức độ ưu tiên chăm sóc** (theo công ty) và đường vào **Thời gian đăng ký chăm sóc** (đổi nhãn TPE), nằm trong menu CSKH trước bán, trước khi form nhu cầu (Đợt 2) và app (Đợt 4) bắt buộc chọn.

**Architecture:** Nguồn KH là bảng mới dựng trên nền `BaseCatalog*` (Modules/MasterData), route theo khuôn danh mục xe. Mức ưu tiên chăm sóc là bảng mới theo công ty, API + màn sửa tại chỗ chép khuôn "Cấu hình mức độ ưu tiên" (dự án) ở `pages/assign/settings`, có lịch sử qua SettingHistory adapter. Đợt này thêm sẵn 2 cột khoá ngoại trên nhu cầu để kiểm "đang dùng ⇒ không xoá" — chưa đổi form nhu cầu.

**Tech Stack:** Laravel (hrm-api, nwidart modules, PHPUnit trên DB local), Nuxt 2 + Vue 2 (hrm-client, V2Base*), Playwright.

**Spec:** `../danh-muc-nguon-khach-hang/design.md` · `../muc-do-uu-tien-cham-soc/design.md` (§3, §5) · lộ trình `../app-cskh-truoc-ban/plan.md`

## Global Constraints
- Repo/nhánh: `hrm-api` + `hrm-client`, nhánh `gop_db-tao-nhu-cau-doc-lap`, worktree `websites/wt-tao-nhu-cau-doc-lap/`. Code chỉ khi user nói "làm" cho đúng đợt này.
- Migration chỉ chạy lẻ bằng `--path`, đúng các file liệt kê ở Task 1/3, vào DB local đã hỏi.
- Quyền khai ở Catalog `app/Support/Permissions/Catalog/presale.php` rồi `php artisan permission:catalog-sync`; KHÔNG khai vào seeder quyền.
- Nhãn: "Nguồn khách hàng", "Mức độ ưu tiên chăm sóc", nhóm menu "Thiết lập". Nút "Tạo mới" (button-convention).
- Giá trị khởi tạo mỗi công ty: Hot · 1 ngày · `#DC2626` · Warm · 3 ngày · `#D97706` · Cold · 7 ngày · `#0EA5E9` (thứ tự 1–3).
- Trạng thái Nguồn KH: 1 Hoạt động · 2 Khoá. Nguồn KH **không có mã** — chỉ Tên (T2 chốt 05/12); bảng không có cột `code`.
- **Theo từng công ty** (user 05/12): Mức ưu tiên chăm sóc lưu `company_id`, đọc/ghi theo công ty đang chọn. Thời gian đăng ký chăm sóc TPE giữ theo Lĩnh vực dùng chung (T1b chốt), Toyota theo công ty như cũ. Danh mục Nguồn KH **dùng chung mọi công ty** trong cổng (T1c chốt) — không lọc theo công ty.
- Chạy cho cả cổng TPE và Toyota (mỗi cổng DB riêng tự khai giá trị).

## Review Focus
1. Tên Nguồn KH trùng khác hoa/thường hoặc có khoảng trắng đầu/cuối ⇒ phải báo trùng (422), không lưu 2 dòng "Facebook".
2. Xoá Nguồn KH / Mức ưu tiên đang có nhu cầu dùng ⇒ 422 kèm câu báo, chỉ cho Khoá / Ngừng dùng.
3. Công ty mới chưa có dòng mức nào ⇒ mở màn cấu hình thấy ngay 3 mức mặc định (không rỗng), gọi 2 lần không sinh trùng.
4. Người không có quyền cấu hình gọi thẳng API ghi ⇒ 403; ô chọn (getAll) vẫn đọc được để form nhu cầu dùng.
5. Đổi công ty đang làm (session) ⇒ màn mức ưu tiên đọc/ghi đúng công ty đang chọn, không lẫn công ty khác.

---

### Task 0: Gộp `origin/gop_db` vào nhánh

**Files:** không sửa file — chỉ git.

- [ ] **Step 1:** Hỏi user (repo · nhánh · số commit) rồi mới chạy. `git -C hrm-api merge origin/gop_db`, `git -C hrm-client merge origin/gop_db`.
- [ ] **Step 2:** Xung đột dự kiến ở `components/subsystem-menu/presale.js` (gop_db đã sắp lại menu 04/12): lấy bản gop_db, giữ mục "Nhu cầu khách hàng".
- [ ] **Step 3:** Chạy `php artisan test tests/Feature/CustomerDemand` ⇒ toàn bộ PASS như trước khi gộp.

---

### Task 1: BE danh mục Nguồn khách hàng

**Files:**
- Create: `hrm-api/Modules/MasterData/Database/Migrations/2026_12_06_000001_create_customer_sources_table.php` (bảng + thêm `meeting_investment_demands.customer_source_id` unsignedBigInteger nullable index, `customer_source_name` varchar(255) nullable)
- Create: `hrm-api/Modules/MasterData/Entities/Presale/CustomerSource.php` (`extends BaseCatalogModel`, `STATUS_ACTIVE = 1`, `STATUS_LOCKED = 2`, `BANG_THAM_CHIEU = ['meeting_investment_demands']`)
- Create: `hrm-api/Modules/MasterData/Services/Presale/CustomerSourceService.php` (`extends BaseCatalogService`, `use ImportsCatalogRows`)
- Create: `hrm-api/Modules/MasterData/Http/Requests/Presale/CustomerSourceRequest.php`
- Create: `hrm-api/Modules/MasterData/Http/Controllers/V1/Presale/CustomerSourceController.php` (khuôn `V1/Vehicle/FuelController.php`)
- Modify: `hrm-api/Modules/MasterData/Routes/api.php` — khối mới giống `$vehicleCatalogs`, slug `customer-sources`, namespace `V1\\Presale\\`, mã quyền `presale.danh_muc_nguon_khach_hang.{view|manage}`; thêm route `/import` + `/import-template`.
- Modify: `hrm-api/app/Support/Permissions/Catalog/presale.php` — 2 mã: `presale.danh_muc_nguon_khach_hang.manage` "Quản lý danh mục nguồn khách hàng" (kind action), `.view` "Xem danh mục nguồn khách hàng" (kind view); `feature` = "Danh mục"; khuôn mục "nguyên nhân thất bại dự án".
- Test: `hrm-api/tests/Feature/CustomerSource/CustomerSourceCatalogTest.php`

**Interfaces:**
- Produces: bảng `customer_sources(id, name, description, status, company_id, department_id, part_id, created_by, updated_by, timestamps)`; API `GET/POST /api/v1/master-data/customer-sources`, `PUT|DELETE /{id}`, `GET /{id}/lock|unlock`, `GET /getAll?include_ids[]=` ⇒ `[{id, code, name, is_locked}]` (chỉ Hoạt động + id được include). Đợt 2 dùng `getAll` cho ô chọn và cột `customer_source_id`.

- [ ] **Step 1: Viết test hỏng** — `CustomerSourceCatalogTest`, đăng nhập NV có quyền manage (role tạm, dọn ở tearDown theo khuôn `StoreUpdateTest`):
  - `test_store_without_code`: POST `{name:"Facebook"}` ⇒ 200, bản ghi không có khoá `code`; tìm nhanh `q=face` ra đúng dòng.
  - `test_name_unique_case_insensitive`: POST `"facebook "` sau `"Facebook"` ⇒ 422 lỗi ở `name`.
  - `test_cannot_delete_when_used`: gán `customer_source_id` vào 1 nhu cầu tạm ⇒ DELETE ⇒ 422; `index` trả `is_can_delete=false`.
  - `test_get_all_hides_locked_unless_included`: khoá nguồn ⇒ `getAll` không có; `getAll?include_ids[]=id` có, `is_locked=true`.
  - `test_write_requires_manage`: NV chỉ có `.view` ⇒ POST 403, GET index 200; NV không quyền ⇒ GET `getAll` 200.
- [ ] **Step 2:** `php artisan test tests/Feature/CustomerSource` ⇒ FAIL (route không tồn tại).
- [ ] **Step 3:** Viết migration + model + service + request + controller + route + catalog quyền.
  - Service: `hasCodeField()` **false** (khuôn `FuelService`); `childrenExistsSql()` = `existsIn('meeting_investment_demands','customer_source_id')`; `catalogLabel()` "nguồn khách hàng".
  - Request: `name` required|max:255, unique theo `LOWER(TRIM(name))` bỏ qua chính nó; `description` nullable|max:1000.
  - Route `getAll` chỉ cần đăng nhập (form nhu cầu dùng).
- [ ] **Step 4:** Chạy migration đã được cho phép: `php artisan migrate --path=Modules/MasterData/Database/Migrations/2026_12_06_000001_create_customer_sources_table.php`; `php artisan permission:catalog-sync`.
- [ ] **Step 5:** `php artisan test tests/Feature/CustomerSource` ⇒ PASS; `php artisan test tests/Feature/CustomerDemand` ⇒ PASS.
- [ ] **Step 6: Commit** `feat(customer-source): danh mục Nguồn khách hàng (BE)`.

---

### Task 2: FE màn danh mục Nguồn khách hàng

**Files:**
- Create: `hrm-client/pages/presale/customer-sources/index.vue` + `AddCustomerSourceModal.vue` (khuôn `pages/master-data/fuels/` — bảng KHÔNG có mã; cột Tên · Mô tả · Trạng thái; popup chỉ Tên * + Mô tả)
- Modify: `hrm-client/components/subsystem-menu/presale.js` — nhóm "Danh mục" thêm `{ label: 'Nguồn khách hàng', link: '/presale/customer-sources', codes: ['presale.danh_muc_nguon_khach_hang.manage','presale.danh_muc_nguon_khach_hang.view'] }` sau "Nguyên nhân thất bại dự án".
- Test: `hrm-client/tests/e2e/presale-customer-sources.spec.js`

**Interfaces:** Consumes API Task 1.

- [ ] **Step 1:** Viết e2e (tài khoản namdangit): mở menu CSKH trước bán › Danh mục › Nguồn khách hàng; Tạo mới "Hotline" ⇒ dòng mới hiện đầu bảng; tạo trùng "hotline" ⇒ lỗi dưới ô Tên; Khoá ⇒ trạng thái Khoá; Xoá nguồn chưa dùng ⇒ mất dòng; Lịch sử ⇒ có dòng Tạo mới. Ca không quyền: menu không hiện mục, vào thẳng URL ⇒ trang 403.
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Copy màn khuôn; soát 4 chỗ hay sót khi copy (entity-type lịch sử, thẻ kebab modal, `unique` đúng bảng, khai cột xuất Excel).
- [ ] **Step 4:** Chạy lại toàn bộ spec ⇒ PASS; đo DOM: nút Tạo mới, bảng có cột Tên/Mô tả/Trạng thái, không có cột Mã.
- [ ] **Step 5: Commit** `feat(customer-source): màn danh mục Nguồn khách hàng`.

---

### Task 3: BE cấu hình Mức độ ưu tiên chăm sóc

**Files:**
- Create: `hrm-api/Modules/Assign/Database/Migrations/2026_12_06_000002_create_customer_care_priorities_table.php` (bảng + thêm `meeting_investment_demands.care_priority_id` unsignedBigInteger nullable index)
- Create: `hrm-api/Modules/Assign/Entities/CustomerCarePriority.php` (`extends BaseModel`; `isCanDelete()` = không nhu cầu nào trỏ tới)
- Create: `hrm-api/Modules/Assign/Services/CustomerCarePriorityService.php`
- Create: `hrm-api/Modules/Assign/Http/Requests/CustomerCarePriorityRequest.php`
- Create: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/CustomerCarePriorityController.php`
- Modify: `hrm-api/Modules/Assign/Routes/api.php` — nhóm `/assign/customer-care-priorities` (khuôn `/assign/priority-levels`).
- Create: `hrm-api/app/Services/SettingHistory/Adapters/CustomerCarePriorityAdapter.php` (khuôn `PriorityLevelAdapter`, type `customer_care_priority`)
- Modify: `hrm-api/config/company_migration.php` — thêm `customer_care_priorities` vào nhóm danh mục nhỏ per-company (như `priority_levels`).
- Modify: `hrm-api/app/Support/Permissions/Catalog/presale.php` — `presale.thiet_lap_cskh_truoc_ban.configure` "Cấu hình phân hệ CSKH trước bán" (kind action, feature "Thiết lập") — T3 chốt 05/12; dùng chung cho mọi cấu hình sau này của phân hệ.
- Test: `hrm-api/tests/Feature/CustomerDemand/CarePriorityConfigTest.php`

**Interfaces:**
- Produces: bảng `customer_care_priorities(id, company_id, name, color, remind_days, sort_order, is_active, created_by, updated_by, timestamps)`.
- `CustomerCarePriorityService::ensureDefaults(int $companyId): void` — tạo 3 mức mặc định khi công ty chưa có dòng nào.
- `CustomerCarePriorityService::activeOptions(int $companyId, array $includeIds = []): Collection` ⇒ `[{id, name, color, remind_days, is_active}]` theo `sort_order` (Đợt 2 dùng cho form + tính ngày nhắc).
- API: `GET /assign/customer-care-priorities` (cấu hình, gọi `ensureDefaults`), `GET /getAll` (đăng nhập là đọc được), `POST /`, `PUT /{id}`, `DELETE /{id}`, `POST /bulk-update-sort-order` `{ids: int[]}`; công ty = công ty đang làm trong session.

- [ ] **Step 1: Viết test hỏng** — `CarePriorityConfigTest`:
  - `test_defaults_created_once`: xoá dòng của công ty test ⇒ GET 2 lần ⇒ đúng 3 dòng Hot/Warm/Cold, `remind_days` 1/3/7, màu như Global Constraints.
  - `test_remind_days_validation`: PUT `remind_days` 0 ⇒ 422; 366 ⇒ 422; `color` "đỏ" ⇒ 422; `name` trùng trong cùng công ty ⇒ 422.
  - `test_cannot_delete_used_level`: nhu cầu tạm có `care_priority_id` ⇒ DELETE 422; PUT `is_active=0` ⇒ 200.
  - `test_scoped_to_current_company`: tạo mức ở công ty 1 ⇒ đổi công ty đang làm sang 2 ⇒ GET không thấy.
  - `test_write_requires_configure`: không quyền ⇒ POST/PUT/DELETE 403, `getAll` 200.
  - `test_history_written`: sửa `remind_days` 3→2 ⇒ `GET setting-histories/customer_care_priority/{companyId}` có dòng đổi "Số ngày nhắc".
- [ ] **Step 2:** `php artisan test tests/Feature/CustomerDemand/CarePriorityConfigTest.php` ⇒ FAIL.
- [ ] **Step 3:** Viết migration + model + service + request + controller + route + adapter + config + quyền. Request: `name` required|max:50, `color` regex `/^#[0-9A-Fa-f]{6}$/`, `remind_days` integer|between:1,365.
- [ ] **Step 4:** Chạy migration đã được cho phép (`--path=Modules/Assign/Database/Migrations/2026_12_06_000002_create_customer_care_priorities_table.php`) + `permission:catalog-sync`.
- [ ] **Step 5:** Test ⇒ PASS; `php artisan test tests/Feature/CustomerDemand tests/Feature/ConfigPerCompanyMigrationTest.php` ⇒ PASS.
- [ ] **Step 6: Commit** `feat(customer-care): cấu hình Mức độ ưu tiên chăm sóc (BE)`.

---

### Task 4: FE màn Mức độ ưu tiên chăm sóc + nhóm menu "Thiết lập"

**Files:**
- Create: `hrm-client/pages/presale/settings/care-priorities.vue` — chép phần bảng "Cấu hình mức độ ưu tiên" của `pages/assign/settings/index.vue` (dòng 793–1117: sửa tại chỗ, chọn màu, kéo đổi thứ tự, nút Lịch sử) và các hàm `addPriorityRow`/lưu/xoá/`bulk-update-sort-order`, đổi URL sang `assign/customer-care-priorities`; thêm cột "Số ngày nhắc" (V2BaseInput số, hậu tố "ngày") và "Đang dùng" (nút gạt). Dòng có `is_can_delete=false` ẩn nút Xoá.
- Modify: `hrm-client/components/subsystem-menu/presale.js` — nhóm mới CUỐI menu `{ label: 'Thiết lập', icon: 'ri-settings-3-line', subItems: [{ label: 'Mức độ ưu tiên chăm sóc', link: '/presale/settings/care-priorities', codes: ['presale.thiet_lap_cskh_truoc_ban.configure'] }] }` + mục thứ 2 `{ label: 'Thời gian đăng ký chăm sóc', link: '/presale/settings/care-registration' }` (T1 chốt 05/12).
- Test: `hrm-client/tests/e2e/presale-care-priorities.spec.js`

**Interfaces:** Consumes API Task 3.

- [ ] **Step 1:** Viết e2e: mở Thiết lập › Mức độ ưu tiên chăm sóc ⇒ 3 dòng Hot/Warm/Cold đúng màu (đo `getComputedStyle` ô màu); sửa Warm 3→2 Lưu ⇒ tải lại vẫn 2; nhập 0 ⇒ báo lỗi dưới ô; kéo Cold lên đầu ⇒ tải lại đúng thứ tự; Lịch sử có dòng đổi; tài khoản không quyền ⇒ không thấy nhóm Thiết lập.
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Dựng màn + menu.
- [ ] **Step 4:** Chạy lại TOÀN BỘ 2 spec Đợt 1 ⇒ PASS (đọc dòng tổng kết, không có "did not run"); kiểm màn "Cấu hình mức độ ưu tiên" dự án cũ ở `/assign/settings` vẫn chạy (không đụng file đó).
- [ ] **Step 5: Commit** `feat(customer-care): màn Mức độ ưu tiên chăm sóc, nhóm menu Thiết lập`.

---

### Task 5: Mục "Thời gian đăng ký chăm sóc" + đổi nhãn TPE (T1 chốt 05/12, phương án 2)

Không đổi dữ liệu, không đổi cách tính hạn / cron / báo cáo — chỉ đường vào và chữ hiển thị.

**Files:**
- Create: `hrm-client/pages/presale/settings/care-registration.vue` — trang chuyển hướng theo cổng: đọc `variant` từ `GET assign/customer-demands/form-options` (đã có, `'tpe' | 'toyota'`); `tpe` ⇒ `router.replace('/assign/internal-business-scopes')`; `toyota` ⇒ `router.replace('/assign/settings?tab=quan-ly-du-an&sub=cau-hinh-han')`. Lỗi API ⇒ hiện thông báo + 2 link thay vì trang trắng.
- Modify: `hrm-client/pages/assign/settings/index.vue` — đọc `$route.query.tab/sub` để mở sẵn tab "Quản lý dự án › Cấu hình hạn" (chỉ thêm, không đổi gì khác).
- Modify: `hrm-client/components/subsystem-menu/presale.js` — mục thứ 2 nhóm Thiết lập: `codes` = quyền đang gác 2 màn đích (`/assign/internal-business-scopes` và `/assign/settings`) — tra ở `master-data.js` / `sale.js`, không đặt quyền mới.
- Modify (đổi nhãn, TPE): `hrm-client/pages/assign/internal-business-scopes/AddScopeModal.vue` (nhãn ô dòng 63, `data-vv-as` dòng 78, nội dung popover ⓘ: "Trong thời gian này khách hàng được giữ cho Kinh doanh đã đăng ký; hết hạn mà chưa lập Dự án TKT thì nhu cầu tự đóng. Để 0 = không giới hạn, không giữ khách."), `index.vue` cột dòng 442–443 ⇒ "Thời gian đăng ký chăm sóc (ngày)"; `hrm-client/components/assign/CustomerDemandFormModal.vue` dòng 208 "Thời hạn theo dõi" ⇒ "Thời gian đăng ký chăm sóc" (TPE trùng nhãn Toyota).
- Modify: `hrm-api/Modules/Assign/Http/Requests/InternalBusinessScope/InternalBusinessScopeRequest.php` dòng 91–93 câu báo ⇒ "Thời gian đăng ký chăm sóc …"; `hrm-api/app/Services/CatalogHistoryService.php:906` `'demand_due_days' => 'Thời gian đăng ký chăm sóc (ngày)'`.
- Test: thêm vào `hrm-client/tests/e2e/presale-care-priorities.spec.js` (2 ca) + sửa ca e2e/PHPUnit nào đang khớp chữ cũ (grep "hiệu lực nhu cầu", "Thời hạn theo dõi" trong `tests/`).

- [ ] **Step 1:** Viết e2e: bấm Thiết lập › Thời gian đăng ký chăm sóc trên cổng TPE ⇒ URL `/assign/internal-business-scopes`, mở popup Sửa 1 lĩnh vực ⇒ nhãn "Thời gian đăng ký chăm sóc (ngày)"; nhập -1 Lưu ⇒ lỗi "Thời gian đăng ký chăm sóc không được là số âm". Ca Toyota: chặn API form-options trả `variant:'toyota'` ⇒ tới `/assign/settings` đang mở tab Cấu hình hạn, thấy ô "Thời gian đăng ký chăm sóc".
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Sửa các file trên; `grep -rn "hiệu lực nhu cầu\|Thời hạn theo dõi" hrm-client/pages hrm-client/components hrm-api/Modules hrm-api/app hrm-api/tests` ⇒ chỉ còn trong comment.
- [ ] **Step 4:** Chạy toàn bộ spec Đợt 1 + `php artisan test tests/Feature/CustomerDemand` ⇒ PASS.
- [ ] **Step 5: Commit** `feat(presale): mục Thời gian đăng ký chăm sóc, đổi nhãn Thời gian hiệu lực nhu cầu`.

---

## Xong Đợt 1
- Báo user: commit hai repo, migration đã chạy vào DB nào, quyền mới cần cấp ở `/admin/roles`.
- KHÔNG tự push / merge. Hỏi tiếp: viết plan Đợt 2.

---

### Checkpoint — 2026-12-05 21:30 (ĐỢT 1 XONG, chưa push)
- hrm-api `gop_db-tao-nhu-cau-doc-lap`: merge 31f3072aa · 050bb9757 Nguồn KH · ca4462f64 mức ưu tiên · 242e79f87 đổi nhãn · 063891062 fix include_ids (IDOR).
- hrm-client: merge cc009d622 · 6ff2d0098 · 2e38b17e0 · e8b8b424e · 1a51368da (fix 3 lỗi rà soát: tab Toyota, thiếu quyền đích, bấm Lưu 2 lần).
- Test: BE 106 passed + CarePriorityConfigTest 8/8; e2e `HRM/e2e/tests/presale/presale-config-catalogs.spec.ts` 10/10 (server worktree :8091/:3091).
- DB local db_gop_6_11: migration 2026_12_06_000001 + 000002 đã chạy; user tự chạy permission:catalog-sync (thêm 3 · sửa 992 · ngừng dùng 4 quyền lắp đặt).
- Lệch plan (ruling): xoá đang dùng ⇒ 400 (khuôn nền); thêm bảng customer_care_priority_histories; bulk sort nhận {items}.
- Minor hoãn: validate items reorder; chặn xoá/ngừng mức cuối; chặn company id 0; PUT khác công ty 422 trước 404; import tên khác dấu lỗi SQL (nền); nút Import FE Nguồn KH; kéo thứ tự khi đang sửa mất dữ liệu; thiếu test ensureDefaults song song.
- Ngoài luồng: e2e `tests/assign/internal-business-scope.spec.ts` lệch từ trước (#11377 thêm cột, tiền tố LVCTKD) — ca "Tạo mới" còn đọc sai vị trí cột.
- Lên server: cấp 3 quyền mới ở /admin/roles; kiểm Cài đặt phân hệ (mục menu mới không tự ẩn).
Bước tiếp: user báo push/merge; viết plan Đợt 2 (hỏi T4, T9 trước).
