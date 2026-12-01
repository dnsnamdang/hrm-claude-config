# Đăng ký cơm nhanh qua TPE SMART AGENT (BGĐ) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** BGĐ bấm câu gợi ý "Đăng ký cơm trưa hôm nay" trong AGENT (web + app) → thẻ chọn địa điểm → 1 chạm đặt suất (kể cả sau giờ chốt), thẻ "Vé mời VIP" + câu kính ngữ, người tiếp nhận nhận thông báo.

**Architecture:** Thao tác nhanh là 1 lượt `agent_turns` `kind=action` do BE tạo, KHÔNG qua AI; `blocks[0]` là thẻ `rice_quick` mang trạng thái. Nghiệp vụ nằm ở service mới trong `Modules/Rice` (bỏ qua hạn giờ / trần số lượng, đánh dấu `source='agent'`, không chiếm slot nhân viên). Thông báo qua `EmployeeInfoService::sendNotification` trong job.

**Tech Stack:** Laravel 8 / PHP 7.4 (hrm-api) · Nuxt 2 / Vue 2 (hrm-client) · Flutter (TPE_APP) · Playwright e2e.

**Spec:** `docs/superpowers/specs/agent-chat/2026-11-29-dang-ky-com-nhanh-design.md` · tóm tắt `design.md` · mockup `mockup-the-ket-qua.html` (kiểu "Phương án 2 · Vé mời VIP").

## Global Constraints

- **Chưa được phép code.** Trước Task 1 phải hỏi user rõ ràng: repo · nhánh · file · migration (tên file + DB đích). Phạm vi đổi ⇒ hỏi lại.
- Nhánh: hrm-api + hrm-client tách `gop_db-dang-ky-com-nhanh` từ `origin/gop_db` (worktree riêng); TPE_APP tách `feature/agent-dang-ky-com-nhanh` từ `develop`. Không tự merge.
- Không commit / push — user tự báo. Bước "Commit" trong plan = dừng lại báo user.
- Mã quyền: `rice.dang_ky_com_nhanh_agent.create` — "Đăng ký cơm nhanh qua TPE SMART AGENT (kể cả quá hạn)".
- Key cấu hình `rice_settings` (kiểu array): `agent_quick_location_ids`, `agent_quick_receiver_ids` (employees.id).
- `rice_registrations.source`: `null` = form thường, `'agent'` = qua AGENT (`RiceRegistration::SOURCE_AGENT`).
- `agent_turns.kind` thêm `'action'` (`AgentTurn::KIND_ACTION`); loại khỏi hạn mức, ngân sách, thống kê, lịch sử gửi AI.
- Chỉ cơm thường (`is_regular`), chỉ `date = today`. Mốc "sau giờ chốt" = `rice_settings.regular_time_register_employee`.
- BGĐ ngoại lệ: không `checkPassTime`, không `checkOverQuantityRegister`, không `checkOverQuantityCancelled`, huỷ không gọi `rejectRegister` (không đẩy hàng chờ).
- Thông báo theo skill `notification-convention` (`NotificationMeta::build`, ≤180 ký tự, deep-link kèm ngày).
- Xưng hô: anh/chị theo `employee_infos.gender` (`EmployeeInfo::GENDER`), không đoán theo tên; thiếu ⇒ chức danh (`SignerTitleHelper`).
- FE: V2Base*, `button-convention`, `$confirm` chung cho Huỷ; số/ngày theo quy ước CLAUDE.md. App: nút có icon, theo `app-ui-convention`.
- Mọi ghi DB cơm trong `DB::connection('mysql_tpe')->transaction`.

## Review Focus

1. **2 thiết bị / bấm 2 lần cùng lúc** → chỉ 1 dòng `(rice_employee_info_id, date)`, thẻ trả trạng thái mới nhất — test ở Task 3.
2. **Người KHÔNG có quyền gọi thẳng API** `actions` / `rice-quick` → 403, không ghi gì — test ở Task 5.
3. **Thẻ cũ (hôm qua) hoặc thẻ hôm nay thứ 2 bị bấm** → BE đọc lại trạng thái thật, thẻ ngày cũ trả `actionable=false`, không đổi dữ liệu — test ở Task 5.
4. **Suất đã "Đã ăn"/"Không ăn"/"Bếp huỷ"** → không cho đổi/huỷ, thẻ báo đúng trạng thái — test ở Task 3.
5. **Hàng chờ có người khi BGĐ huỷ** → người chờ vẫn trạng thái 6 (không bị đẩy), trần huỷ không chặn BGĐ — test ở Task 3.

---

## Phase A — BE (hrm-api)

### Task 1: Migration + `kind=action` không bị tính như câu hỏi AI

**Files:**
- Create: `hrm-api/Modules/Agent/Database/Migrations/2026_11_29_000001_add_action_kind_to_agent_turns.php`
- Create: `hrm-api/database/migrations/2026_11_29_000002_add_source_to_rice_registrations_table.php`
- Modify: `hrm-api/Modules/Agent/Entities/AgentTurn.php` (const), `Modules/Agent/Services/AgentQuotaService.php:122` `usedToday` + `monthSpentVnd`, `Modules/Agent/Services/AgentRunner.php:166` `history`, `Modules/Agent/Services/AgentStatsService.php` (mọi chỗ group/đếm theo kind), `Modules/Rice/Entities/RiceRegistration.php` (const + fillable)
- Test: `hrm-api/Modules/Agent/Tests/Feature/AgentQuotaServiceTest.php`, `AgentRunnerTest.php`, `AgentStatsApiTest.php`

**Interfaces:**
- Produces: `AgentTurn::KIND_ACTION = 'action'`; `RiceRegistration::SOURCE_AGENT = 'agent'`; cột `rice_registrations.source varchar(20) null` + index `(date, source)`.

- [x] **Step 1:** Kiểm DB đích của migration cơm: so `DB_DATABASE` với `DB_DATABASE_TPE` trong `.env` local và cách các migration `2025_*_rice_*` đang chạy (không khai connection). Migration 2 dùng `Schema::connection('mysql_tpe')` nếu 2 DB khác nhau; ghi kết luận vào checkpoint.
- [x] **Step 2:** Viết migration 1: `ALTER TABLE agent_turns MODIFY kind ENUM('ok','deny','na','ask','quota','error','action') NULL` (down: bỏ `action`, đổi dòng `action` → `ok` trước). Migration 2: thêm `source` + index.
- [x] **Step 3: Test fail:** `test_action_turn_not_counted_in_used_today` — tạo 2 turn `ok` + 3 turn `action` hôm nay ⇒ `usedToday()` = 2; `test_history_skips_action_turns` — lịch sử gửi model không có câu "Đăng ký cơm trưa hôm nay"; `test_stats_summary_ignores_action` — `by_kind` không có `action`, số "câu hỏi" không đổi.
- [x] **Step 4:** Hỏi user chạy 2 migration (nêu tên file + DB, `migrate --pretend`), được phép thì chạy lẻ `--path`.
- [x] **Step 5:** Thêm `KIND_ACTION` vào các danh sách loại trừ (quota, budget, history, stats). Chạy `php artisan test Modules/Agent/Tests/Feature/AgentQuotaServiceTest.php` (+2 file kia) ⇒ PASS.
- [x] **Step 6:** Dừng, báo user (không commit).

### Task 2: Quyền + cấu hình (BE)

**Files:**
- Modify: `hrm-api/app/Support/Permissions/Catalog/rice.php` (thêm mã, feature "Đăng ký suất ăn", `kind=action`, `scopes=[]`, `platforms=['hrm']`, `depends_on` theo skill `permission-seeder`)
- Modify: `hrm-api/Modules/Rice/Http/Requests/Setting/SettingRequest.php` (rule 2 key: `nullable|array`, `*.integer`, location tồn tại `mysql_tpe.rice_setting_locations,id`, receiver tồn tại `employees,id`)
- Modify: `hrm-api/Modules/Rice/Entities/Setting/RiceSettingHistory.php:20-58` (nhãn: "Địa điểm đăng ký cơm nhanh (BGĐ)", "Người tiếp nhận đăng ký cơm nhanh (BGĐ)")
- Modify: `hrm-api/Modules/Rice/Services/Setting/SettingService.php` (`getCategory` trả `agent_quick` cho 2 key; `index` trả 2 key dạng mảng)
- Test: `hrm-api/Modules/Rice/Tests/Feature/AgentQuickSettingTest.php` (mới)

**Interfaces:**
- Produces: `SettingService::agentQuickLocationIds(): array<int>`, `SettingService::agentQuickReceiverIds(): array<int>` (đọc `column_value_json`, rỗng ⇒ `[]`).

- [x] **Step 1: Test fail:** `test_save_and_read_agent_quick_settings` (POST `/v1/rice/setting` với `agent_quick_location_ids=[4,5]`, `agent_quick_receiver_ids=[<id>]` ⇒ 2 hàm trả đúng mảng, có 1 dòng lịch sử mỗi key); `test_rejects_unknown_location_id` ⇒ 422.
- [x] **Step 2:** Implement. Chạy `php artisan permission:catalog-sync` (chỉ ghi bảng permission local — nêu với user khi xin phép code).
- [x] **Step 3:** Test PASS. Dừng báo user.

### Task 3: Service nghiệp vụ đăng ký nhanh

**Files:**
- Create: `hrm-api/Modules/Rice/Services/AgentQuick/AgentQuickRegistrationService.php`
- Modify: `hrm-api/Modules/Rice/Services/PersonalRegistration/PersonalRegistrationService.php:506` `countRegisterRiceRegistration` — thêm `->where(fn($q)=>$q->whereNull('source')->orWhere('source','!=','agent'))` ⚠️ **hàm dùng chung — hỏi user trước**
- Test: `hrm-api/Modules/Rice/Tests/Feature/AgentQuickRegistrationServiceTest.php`

**Interfaces:**
- Consumes: `SettingService::agentQuickLocationIds()`, `RiceRegistration::SOURCE_AGENT`.
- Produces (`$date` mặc định hôm nay; ném `AgentQuickException(string $message)` cho lỗi nghiệp vụ):
  - `state(): array` → `['date'=>'Y-m-d','status'=>int|null,'location'=>?['id','name','note'],'locations'=>[['id','name','note']],'registered_at'=>?'H:i','is_after_deadline'=>bool,'deadline'=>?'H:i','editable'=>bool]`
  - `register(int $locationId): array` (trả `state()` + `'op'=>'register'|'change'`)
  - `cancel(): array`

- [x] **Step 1:** Rà các nơi đếm `status_regular=1` (`CountSettingFinalizeQuantity`, `MenuBoardService`, `NotificationService`, `ReportService`) — phân loại "slot nhân viên" vs "số bếp nấu"; ghi bảng vào checkpoint, chỗ không rõ hỏi user. Chỉ `countRegisterRiceRegistration` dự kiến đổi.
- [x] **Step 2: Test fail:**
  - `test_register_after_deadline_and_over_quota` — đặt `regular_time_register_employee` = 1 phút trước, `quantity_max` đã đầy ⇒ tạo dòng `status_regular=1`, `source='agent'`, `is_after_deadline=true`.
  - `test_register_does_not_take_employee_slot` — sau khi BGĐ đặt, `countRegisterRiceRegistration` không đổi.
  - `test_cancel_does_not_promote_waiting_queue` — có 1 dòng trạng thái 6 ⇒ BGĐ huỷ ⇒ dòng đó vẫn 6; BGĐ `status_regular=2`; trần huỷ đầy vẫn huỷ được.
  - `test_existing_normal_registration_becomes_agent_on_change` — dòng form thường ⇒ `register(5)` ⇒ `location=5`, `source='agent'`, `op='change'`.
  - `test_locked_statuses_not_editable` — 3/4/5 ⇒ `editable=false`, `register()`/`cancel()` ném `AgentQuickException`.
  - `test_location_not_in_config_rejected`; `test_double_register_keeps_one_row` (gọi 2 lần ⇒ 1 dòng).
  - `test_reregister_from_cancelled_or_waiting` — 2/6 ⇒ 1, `queue_regular=null`.
- [x] **Step 3:** Implement: `auth()->riceUser()` (null ⇒ exception "Chưa có hồ sơ suất ăn"), `updateOrCreate` trong transaction `mysql_tpe`, `receiving_meal` theo địa điểm, `type_sheet=NORMAL`, `rice_created_by`, `syncHistory` mã có sẵn (`STATUS_REGULAR_REGISTER` / `STATUS_REGULAR_CANCEL`). Gọi `UpdateMealCheckinMachineJob` y như `updateByDate` khi ngày = hôm nay.
- [x] **Step 4:** Sửa `countRegisterRiceRegistration` (sau khi user cho phép). Chạy test file + `Modules/Rice/Tests` hiện có ⇒ PASS.
- [x] **Step 5:** Dừng báo user.

### Task 4: Câu kính ngữ + thông báo người tiếp nhận

**Files:**
- Create: `hrm-api/Modules/Rice/Services/AgentQuick/AgentQuickGreeting.php`
- Create: `hrm-api/Modules/Rice/Jobs/NotifyAgentQuickReceivers.php` (queue `rice_notifications`)
- Test: `hrm-api/Modules/Rice/Tests/Unit/AgentQuickGreetingTest.php`, `hrm-api/Modules/Rice/Tests/Feature/NotifyAgentQuickReceiversTest.php`

**Interfaces:**
- Produces: `AgentQuickGreeting::forEmployee(int $employeeId): self`; `->ask(): string`, `->registered(string $locationName, bool $late): string`, `->cancelled(): string`. `NotifyAgentQuickReceivers::dispatch(int $actorEmployeeId, string $op /*register|change|cancel*/, array $state, ?string $fromLocationName)`.

- [x] **Step 1: Test fail (greeting)** — câu đúng nguyên văn spec 6.6:
  - nam "Nguyễn Văn An" ⇒ `registered('Phòng ăn VIP', false)` = "Kính thưa anh An, suất cơm trưa hôm nay của anh đã được đặt tại **Phòng ăn VIP**. Bộ phận bếp đã nhận thông tin và sẽ chuẩn bị chu đáo. Kính chúc anh bữa trưa ngon miệng!"
  - nữ ⇒ "chị"; `late=true` ⇒ câu giữa "Dù đã qua giờ chốt, bộ phận bếp đã được báo ngay và sẽ ưu tiên chuẩn bị chu đáo cho {xưng}."
  - tên địa điểm bắt đầu bằng "Tại " (vd "Tại phòng BGĐ") ⇒ không lặp "tại Tại": kết quả "...đã được đặt tại **phòng BGĐ**".
  - gender null + chức danh "Phó Tổng Giám đốc" ⇒ "Kính thưa Phó Tổng Giám đốc, suất cơm trưa hôm nay đã được đặt…" (bỏ "của {xưng}").
  - `ask()` = "Kính chào anh An, anh muốn dùng bữa trưa hôm nay ở đâu ạ?"; `cancelled()` = "Dạ, em đã huỷ suất cơm trưa hôm nay của anh và báo lại bộ phận bếp. Anh cần đặt lại cứ gọi em ạ."
- [x] **Step 2: Test fail (job)** — fake `EmployeeInfoService`: 2 người nhận ⇒ gọi 2 lần với `employee_info_id` đúng, `$currentUser` truyền vào; nội dung `NotificationMeta::build` prefix cơm, nhóm "Đăng ký suất ăn" / "Đổi địa điểm suất ăn" / "Huỷ suất ăn", tên = họ tên người đặt, ghi chú "{địa điểm} · dd/mm/yyyy · lúc H:i[ · sau giờ chốt]"; `url` = `/rice/report/report-detail?start_date=Y-m-d&end_date=Y-m-d`; danh sách rỗng ⇒ không gọi, có log.
- [x] **Step 3:** Implement. Kiểm màn `pages/rice/report/report-detail/index.vue` có đọc query `start_date/end_date` không — không thì ghi vào Task 6.
- [x] **Step 4:** Test PASS. Dừng báo user.

### Task 5: API AGENT — actions + thao tác thẻ + cờ panel

**Files:**
- Create: `hrm-api/Modules/Agent/Http/Controllers/Api/V1/AgentActionController.php`
- Create: `hrm-api/Modules/Agent/Support/RiceQuickBlock.php` (dựng block từ `state()`)
- Modify: `hrm-api/Modules/Agent/Routes/api.php` (2 route trong nhóm `v1/agent`, thêm `checkPermission:rice.dang_ky_com_nhanh_agent.create`)
- Modify: `hrm-api/Modules/Agent/Services/AgentPanelService.php` (thêm `quick_actions`)
- Test: `hrm-api/Modules/Agent/Tests/Feature/AgentActionApiTest.php`

**Interfaces:**
- `POST v1/agent/conversations/{conversation}/actions` body `{action:'rice_quick'}` ⇒ `{turn_id, status:'done', kind:'action', turn:<TurnResource>}`; `question`="Đăng ký cơm trưa hôm nay", `answer_text` = `ask()` (hoặc câu trạng thái nếu đã đặt), `blocks=[RiceQuickBlock]`. Không gọi `AgentQuotaService`.
- `POST v1/agent/conversations/{conversation}/turns/{turn}/rice-quick` body `{op:'register'|'cancel', location_id?}` ⇒ cập nhật `answer_text` + `blocks` của chính turn, dispatch `NotifyAgentQuickReceivers`, trả `{turn}`. Turn phải `kind=action` của hội thoại mình; `blocks[0].date != today` ⇒ 422 "Thẻ đã hết hiệu lực".
- Block: `{type:'rice_quick', date, state:'pick'|'registered'|'cancelled'|'locked', status, status_text, location:{id,name,note}|null, locations:[{id,name,note}], registered_at, is_after_deadline, deadline, actionable:bool}`.
- `GET me/panel` thêm `quick_actions: ['rice_quick']` khi có mã quyền và `riceUser()` khác null, ngược lại `[]`.

- [x] **Step 1: Test fail:** `test_action_creates_action_turn_without_quota` (hết hạn mức vẫn 200, `usedToday` không tăng); `test_requires_permission` (thiếu mã ⇒ 403, không tạo turn); `test_register_via_turn_updates_block_and_notifies` (Queue fake: job dispatched, block `state=registered`); `test_other_users_turn_404`; `test_old_card_rejected` (block date hôm qua ⇒ 422, DB không đổi); `test_panel_quick_actions_flag` (có/không quyền).
- [x] **Step 2:** Implement (dùng `own()`/`guard()` như `AgentController`; lỗi `AgentQuickException` ⇒ 422 với message).
- [x] **Step 3:** Chạy `php artisan test Modules/Agent` toàn bộ ⇒ PASS (không vỡ test cũ). Dừng báo user.

### Task 6: Báo cáo cơm chi tiết hiện nguồn "Qua AGENT"

**Files:**
- Modify: `hrm-api/Modules/Rice/Services/Report/ReportService.php:621-685` `getAllRegistrations` (select `source`) + resource/blade export chi tiết tương ứng
- Modify: `hrm-client/pages/rice/report/report-detail/index.vue` (nhãn `V2BaseBadge` "Qua AGENT" cạnh trạng thái khi `source==='agent'`; đọc query `start_date/end_date` nếu Task 4 Step 3 thấy thiếu)
- Test: `hrm-api/Modules/Rice/Tests/Feature/ReportDetailSourceTest.php`; Playwright đo DOM ở Task 8

- [x] **Step 1: Test fail:** API chi tiết trả `source='agent'` cho dòng BGĐ, `null` cho dòng thường; tổng số suất gồm cả suất BGĐ.
- [x] **Step 2:** Implement BE + FE. Test PASS. Dừng báo user.

## Phase B — Web (hrm-client)

### Task 7: Khối cấu hình "Đăng ký cơm nhanh (BGĐ)" ở Thiết lập QL cơm

**Files:**
- Create: `hrm-client/pages/rice/setting/components/AgentQuick.vue`
- Modify: `hrm-client/pages/rice/setting/index.vue` (thêm tab theo khuôn 4 tab có sẵn; lưu chung payload `POST /v1/rice/setting`)

- [x] **Step 1:** Rà khuôn `RiceRegular.vue`/`LocationMeal.vue` (cách nhận `form`, emit, lưu). Select nhiều địa điểm từ `/setting/location`; select nhiều nhân viên search server-side, label `utils/employeeOptionText.js`; `V2BaseLabel` + icon ⓘ mô tả ("Chỉ các địa điểm này hiện trên thẻ của BGĐ" / "Nhận thông báo mỗi lần BGĐ đặt, đổi, huỷ suất qua AGENT").
- [x] **Step 2:** Playwright MCP (`127.0.0.1:3000`, tài khoản namdangit): lưu 2 địa điểm + 1 người ⇒ tải lại vẫn còn; Lịch sử ghi 2 dòng nhãn mới. Đo số option/chip trên DOM.
- [x] **Step 3:** Dừng báo user.

### Task 8: Câu gợi ý + thẻ "Vé mời VIP" trong AGENT (web)

**Files:**
- Create: `hrm-client/components/agent/AgentRiceQuickCard.vue`
- Modify: `hrm-client/components/agent/AgentWorkspace.vue:162-216` (gợi ý từ `panel.quick_actions` — đứng đầu cột "Của tôi" + chip; bấm ⇒ `POST …/actions` thay `ask`; cập nhật turn sau thao tác), `components/agent/AgentChat.vue` (emit `quick-action`), `components/agent/AgentResultBlock.vue` (case `type==='rice_quick'` ⇒ `AgentRiceQuickCard`), `components/agent/AgentTurn.vue` (`kind==='action'` không hiện dòng token/chi phí)
- Test: `e2e/tests/agent/agent-rice-quick.spec.ts`

**Interfaces:**
- `AgentRiceQuickCard` props `{block, turnId, conversationId}`; emits `updated(turn)`.

- [x] **Step 1:** Dựng thẻ đúng mockup (CSS lấy từ `mockup-the-ket-qua.html` mục Bước 1 + Phương án 2 + Trạng thái khác): state `pick` = 2 ô địa điểm; `registered` = vé navy/vàng, dấu "Đã xác nhận", vệt sáng 1 lần, dòng "Đặt sau giờ chốt HH:mm" khi `is_after_deadline`, nút Đổi địa điểm (mở lại 2 ô) / Huỷ suất (`$confirm`); `cancelled` = thẻ xám + nút Đặt lại; `actionable=false` ⇒ thẻ xám không nút. Nút V2BaseButton theo `button-convention`, `mr-2 mb-2`.
- [x] **Step 2: E2E** (`serial`; cần API `:8000` + client `:3000`; chuẩn bị quyền theo `local-dev-duoc-cap-quyen-de-test`):
  - không quyền ⇒ không thấy câu gợi ý;
  - có quyền ⇒ bấm gợi ý ⇒ thấy 2 ô địa điểm (đếm = 2) ⇒ bấm "Phòng ăn VIP" ⇒ thẻ `registered`, câu bắt đầu "Kính thưa";
  - đổi sang "Tại phòng BGĐ" ⇒ thẻ đổi tên địa điểm; huỷ ⇒ thẻ `cancelled`;
  - tải lại trang ⇒ thẻ giữ trạng thái; báo cáo chi tiết hôm nay có dòng "Qua AGENT".
  - Đo DOM: thẻ không tràn ngang trong khung chat 360px (ngăn trượt) và 780px; 2 nút cách nhau 12px.
- [x] **Step 3:** Chạy TOÀN BỘ `agent-chat*.spec.ts` + spec mới, đọc dòng tổng kết (không có "did not run"). Dừng báo user.

## Phase C — App (TPE_APP)

### Task 9: Câu gợi ý + thẻ trên app

**Files:**
- Create: `TPE_APP/app/lib/ui/agent/widget/rice_quick_card.dart`
- Modify: `TPE_APP/app/lib/ui/agent/agent_api_service.dart` (2 API), `agent_models.dart` (`quickActions` từ panel, model block `rice_quick`, `kind` action), `agent_bloc.dart` (event `QuickActionPressed`, `RiceQuickOp`), `widget/result_block.dart` (case `rice_quick`), màn chào/chip gợi ý (nơi đọc `agentSuggestions`)
- Test: `TPE_APP/app/test/ui/agent/agent_api_service_test.dart`, `agent_bloc_test.dart`, `agent_widgets_test.dart`

- [x] **Step 1: Test fail:** api gọi đúng path/body; bloc: bấm gợi ý ⇒ turn mới `kind=action` vào danh sách, thao tác ⇒ thay turn cùng id; widget: `pick` có 2 nút địa điểm, `registered` có chữ "Đã xác nhận" + nút Huỷ/Đổi có icon, `actionable=false` không có nút.
- [x] **Step 2:** Implement theo mockup bản điện thoại (nút trong tầm ngón cái, Huỷ có icon; hộp xác nhận Huỷ dùng `showAppConfirm`).
- [x] **Step 3:** `flutter analyze` + `flutter test test/ui/agent` PASS. Phiên chính chạy máy ảo (Mobile MCP, flavor `tpeLocal`): đặt/đổi/huỷ, đối chiếu thẻ cùng trạng thái với web. Dừng báo user.

## Phase D — Bàn giao

### Task 10: Kiểm tổng + ghi trạng thái
- [x] `php artisan test Modules/Agent Modules/Rice` PASS; e2e Task 8 PASS; app test PASS.
- [x] Ghi checklist deploy vào `design.md`: 2 migration (DB chính + DB cơm), `permission:catalog-sync` (build_tpe tự chạy), cấp mã cho vai trò Ban giám đốc ở `/admin/roles`, BGĐ phải có `assign.tpe_agent.use`, hành chính cấu hình địa điểm + người tiếp nhận, phát hành app.
- [x] Cập nhật `.plans/STATUS.md` + checkpoint cuối file này.

---

### Checkpoint — 29/11/2026 tối
Vừa hoàn thành: Task 1–9 code xong + soát từng task + soát tổng; app chạy thử máy ảo đạt; checklist deploy ghi ở design.md.
Đang làm dở: —
Bước tiếp theo: user commit (api + client + app); dọn dữ liệu tạm local khi user thử xong; deploy theo checklist design.md.
Blocked:

### Checkpoint — 29/11/2026 (wrap up sau deploy)
Vừa hoàn thành: Deploy prod TPE (user tự chạy) — đã kiểm: prod api 11ede7f6d · client 3df61cc05 (chứa 40e28226f chặn giờ ăn); migration 2026_11_29_000001 (action kind) + 000002 (source) = Yes; site 200.
Đang làm dở: không.
Bước tiếp theo: việc tay trên prod — cấp `rice.dang_ky_com_nhanh_agent.create` cho vai trò Ban giám đốc ở /admin/roles; hành chính cấu hình tab "Đăng ký cơm nhanh (BGĐ)" (địa điểm + người tiếp nhận); build + phát hành app từ develop 26c465d. Đợt sau: báo qua "My files".
Blocked:

## Video HDSD — vai trò Người đăng ký (29/11/2026)
- [x] App: `video/huong-dan-dang-ky-com-nhanh-app.mp4` (2'59", + bản nhẹ). Quay máy ảo iPhone 18 Pro tpeLocal (develop 26c465d),
  API :8000 từ worktree `websites/wt-video-com/hrm-api` (detached origin/gop_db 11ede7f6d), DB local. Script `video/record_app.py`
  (động cơ `.plans/app-video-huong-dan/video/vc.py` + `build_app.py`), dữ liệu tạm `video/prep.sh up|reset|down`.
  7 chương: Mở đầu · Mở AGENT · Đăng ký · Đổi địa điểm · Hủy và đặt lại · Quá giờ ăn · Kết.
- [ ] Web (Playwright, skill video-creator-docs).
- [ ] Xong cả 2: `prep.sh down` (xoá role SIM_RICE_QUICK, cấu hình, suất, lượt action; check-in về 13:20; bật conn 1), tắt :8000 + flutter run, xoá worktree wt-video-com.

### Checkpoint — 29/11/2026 22:45
Vừa hoàn thành: video app (đã gửi user).
Đang làm dở: —
Bước tiếp theo: user góp ý video app → quay video web.
Blocked:

### Checkpoint — 29/11/2026 23:35
Vừa hoàn thành: video app bản 2 (2'48") theo góp ý: (1) app thêm mục "TPE SMART AGENT" thứ 2 ở màn chọn phân hệ → vào thẳng
AgentRoute, ẩn/hiện theo `resolveAgentEntry` như dòng ghim chat — code ở worktree `websites/wt-video-com/TPE_APP` nhánh
`feature/agent-muc-phan-he` (từ origin/develop 01ffab7), sửa `lib/ui/user_role_menu/user_role_menu_page.dart` + test
`test/ui/user_role_menu/user_role_module_card_test.dart` (4/4 đạt, analyze sạch), CHƯA commit; (2) lời đọc: thuật ngữ tiếng Anh
phiên âm cho HoaiMy (user chọn mẫu 1: "i a pi, ti pi i", "ti pi i, xờ mát ây giần"), BGĐ → "Ban giám đốc" (bảng SPEAK trong
record_app.py, phụ đề giữ chữ gốc); (3) bỏ câu nói về quyền. build_app.py: thêm tpad giữ khung cuối (hết màn đen đoạn kết).
Đang làm dở: —
Bước tiếp theo: user duyệt video app + cho commit app → video web.
Blocked:

## Bổ sung 30/11 — Báo cáo cơm chi tiết hiện địa điểm ăn của suất qua AGENT

User báo: người quản lý bếp nhận thông báo nhưng báo cáo chỉ biết "Qua AGENT", không biết ăn ở đâu. User chốt: chỉ hiện cho suất qua AGENT.
Nhánh `gop_db-bao-cao-com-dia-diem-agent` (tách origin/gop_db 778ee03ba api / 53f2e48b8 client), worktree `websites/wt-bao-cao-com/{hrm-api,hrm-client}`. Không migration. CHƯA commit.

- [x] BE `Modules/Rice/Services/Report/ReportService.php`: `getAllRegistrations` select thêm `rice_registrations.rice_setting_location_name`; `riceDetail` trả `attendance[date].location_name` (chỉ khi `source=agent`, còn lại null)
- [x] FE `pages/rice/report/report-detail/index.vue`: dòng `.rice-agent-location` (11px xám #6c757d, rộng ≤120px, xuống dòng) dưới nhãn "Qua AGENT", `title="Địa điểm ăn: …"`; cùng điều kiện hiện nhãn
- [x] E2E `e2e/tests/agent/agent-rice-quick.spec.ts` ca "Báo cáo cơm chi tiết": thêm kiểm tên địa điểm, title, cùng ô, không tràn ngang — cả bộ 9/9 đạt (client :3010 / API :8010 từ worktree)
- Ngoài phạm vi (note): Xuất Excel báo cáo chi tiết chưa có cả nhãn "Qua AGENT" lẫn địa điểm.

### Checkpoint — 30/11/2026
Vừa hoàn thành: code + Playwright + e2e 9/9 cho địa điểm trong báo cáo chi tiết
Đang làm dở: —
Bước tiếp theo: — (ĐÃ DEPLOY PROD TPE 30/11: api 813d2fe88 · client b9924e331, không migration, site 200)
Blocked: —

## Bổ sung 30/11 (2) — Suất qua AGENT không bị chuyển "Đã ăn" ở giờ giao cơm

Nguyên nhân (prod 30/11): 2 địa điểm BGĐ là "Gián tiếp"; lệnh `rice:update-rice-eat-indirectly` chạy giờ giao cơm (10:36) chuyển mọi suất gián tiếp status 1 → 3 ⇒ thẻ AGENT "Đã ăn", khoá đổi/huỷ từ 10:36. User chọn phương án 2: BGĐ đổi/huỷ tới hạn check-in Face ID.
Nhánh `gop_db-agent-com-an-luc-dong-bep` (từ origin/gop_db fd07570dd), worktree `websites/wt-com-an-luc-dong/hrm-api`. Không migration. ĐÃ lên origin/gop_db 3dfe89bd5 (30/11), ĐÃ CÓ TRÊN PROD TPE 30/11 (prod api 5a794b01c — đợt deploy 14:11 của người khác đã kéo theo; schedule:list prod: non-agent 10:36, agent 13:20 trước not-eat 13:20). Client không đổi (b9924e331).

- [x] `UpdateRiceEatIndirectly`: thêm `--source=all|non-agent|agent` (mặc định all = như cũ; sai giá trị ⇒ exit 1, không cập nhật)
- [x] `RiceKernel::updateRiceEatIndirectly`: có `regular_time_check_in_face_id` ⇒ giờ giao cơm chạy `non-agent`, ĐÚNG phút hạn check-in chạy `agent`, khai TRƯỚC `setKernelNotAte` (cùng phút `rice:update-regular-not-eat` chuyển mọi status 1 → 4); chưa có hạn ⇒ chạy chung như cũ
- [x] Test `Modules/Rice/Tests/Feature/UpdateRiceEatIndirectlyTest.php` 6/6 (lọc nguồn + lịch + thứ tự trước not-eat); AgentQuickRegistrationServiceTest 16/16; `schedule:list` local đúng 10:36 / 13:20 / 13:20
- Ngoài luồng (note, không sửa): suất gián tiếp THƯỜNG đăng ký sau giờ giao cơm vẫn bị not-eat 13:20 chuyển "Không ăn".

## Bổ sung 30/11 (3) — suất gián tiếp thường thêm sau giờ giao cơm bị "Không ăn" (lỗi cũ từ 03/2025)

- Gốc: `rice:update-rice-eat-indirectly` chỉ chạy lúc giờ giao cơm (10:36) ⇒ suất gián tiếp thêm sau đó còn status 1 ⇒ 13:20 `update-regular-not-eat` chuyển 4.
- Sửa (`RiceKernel::updateRiceEatIndirectly`): 10:36 chạy `--source=non-agent`; ở mốc not-eat (hạn check-in Face ID, chưa có thì 23:59) chạy `rice:update-rice-eat-indirectly` (tất cả) khai TRƯỚC not-eat. Thay lượt `--source=agent` 13:20 (lượt "tất cả" đã gồm AGENT).
- Hệ quả: khi chưa thiết lập hạn check-in, suất AGENT thành "Đã ăn" lúc 23:59 thay vì 10:36 (AGENT không khoá theo giờ nên hợp lý).
- Nhánh `gop_db-com-gian-tiep-dang-ky-muon`, ĐÃ lên origin/gop_db 2db7f40d3 (30/11), CHƯA deploy prod. Test `UpdateRiceEatIndirectlyTest` 7/7. Không migration.
