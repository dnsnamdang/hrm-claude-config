# Meeting theo công ty đang làm + sửa test Agent nhắc việc — plan

Nhánh `gop_db-meeting-cong-ty-dang-lam` (hrm-api + hrm-client), worktree `websites/wt-agent-cai-dat-nv`. Phụ trách: Claude (theo yêu cầu user 23/11/2026).

## Quyết định đã chốt (user 23/11/2026)
- Meeting thuộc **CÔNG TY ĐANG LÀM** (`CurrentCompany::id()`), không theo công ty gốc của người tạo.
- Phòng / bộ phận = **phòng gốc** của người tạo (như mọi phiếu). Phương án "để trống" bị chặn bởi hook
  `creating`/`saving` của `BaseModel` (tự điền phòng gốc khi trống, kể cả mỗi lần sửa) — user chọn KHÔNG sửa BaseModel.
- Ô Người chủ trì (web + app) = NV đang làm việc của công ty đang làm (gốc HOẶC `company_employees`).

## Tasks
- [x] Agent: `UuTien1ToolsTest::makeTodo()` ghi `start_date/start_time` (nhắc việc thường đọc start_* từ commit 0b39aefc0) — 4 ca đỏ → module Agent 441/441
- [x] BE `MeetingController::creatorOrgScope()` — company = CurrentCompany, phòng/bộ phận gốc
- [x] BE `getListEmployee?scope=host` lọc theo công ty đang làm (+ company_employees) — app dùng chung, không sửa app
- [x] FE `GeneralInfo.vue`: ô Người chủ trì lấy API `scope=host` (thay store activeCompanyEmployeeOptions); nhãn người tạo lấy store `employeeOptions`
- [x] FE `MeetingParticipants.vue`: nhãn mã phòng/mã NV lấy store `employeeOptions` (toàn hệ thống)
- [x] PHPUnit `tests/Feature/Meeting/MeetingActiveCompanyTest.php` (5 ca, có ca lưu thật qua BaseModel)
- [x] e2e `HRM/e2e/tests/meeting/meeting-host-active-company.api.spec.ts` (3/3; với code cũ đỏ ca 1)
- [x] Playwright tay: TK 13 làm TPSG → ô chủ trì 122 option = DB (trước 408 NV TPE); meeting thử lưu company_id 4 (đã xoá)

## Ngoài luồng (chưa làm)
- Bộ test có sẵn lỗi fixture vai trò kiểu cũ (roles thiếu company_id / role_has_permissions.company_id): MeetingTarget 16, ReportMeetingView 6, Rbac/MeetingCodesTest 6, PotentialCustomerTracking/MeetingViewPermissionTest 3, ServiceDemand 6 — y hệt trước khi sửa.
- Còn nhiều chỗ Assign gán/lọc theo `auth()->user()->info->company_id` (công ty GỐC): ProductExportRequest*, ProductExportController, WarehouseExportRequestController, AssignBusinessService (phiếu công tác), PaymentBusinessRequestRepository — cần rà theo quy ước CurrentCompany.

### Checkpoint — 23/11/2026
Vừa hoàn thành: ĐÃ DEPLOY TPE 23/11/2026 — api `f07d62d07` (gồm 79bda3080 test Agent) · client `1a74ad10c`; Nothing to migrate, site 200
Đang làm dở: —
Bước tiếp theo: user thử tay trên prod (TK TPE đang làm ETEKPOWER tạo meeting); xử lý mục Ngoài luồng khi user yêu cầu
Blocked:

### Checkpoint — 23/11/2026 (wrap up)
Vừa hoàn thành: ĐÃ DEPLOY TPE api `f07d62d07` · client `1a74ad10c`; design.md + spec + STATUS gop-db cập nhật
Đang làm dở: —
Bước tiếp theo: user thử tay trên prod; nếu user yêu cầu thì rà các chỗ Assign còn dùng `info->company_id`
Blocked:
