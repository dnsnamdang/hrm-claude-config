# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/hrm-claude-config/hrm/.plans/gop-db/phan-he-cong-viec/giao-viec-theo-don-vi/plan.md

Spec: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/docs/superpowers/specs/gop-db/2026-11-21-giao-viec-theo-don-vi-design.md
Worktrees: api /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-giao-viec-don-vi/hrm-api (gop_db-giao-viec-theo-don-vi @3de9d5ada)
           client /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-giao-viec-don-vi/hrm-client (gop_db-giao-viec-theo-don-vi @30497ca79)
           app /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-tpe-app-giao-viec-don-vi (feature/issue-giao-viec-don-vi @6f881ea)
DB local: db_gop_6_11 (1 migration pending KHÔNG liên quan: 2026_11_26_000001_move_personal_todo_due_to_start — không chạy)
User permission (21/11): tạo nhánh + worktree, kiểm DB chỉ đọc, commit local trên nhánh mới, KHÔNG push. Mọi ghi DB (sync, migrate) hỏi riêng.

## Pre-flight scan

| Hàng | Phát hiện | Ruling |
|---|---|---|
| T1 tự kiểm | Test T1 đòi mã có trong bảng permissions sau `catalog-sync`; dry-run sync trên DB local = thêm 8 · sửa 851 · ngừng 1 mã của người khác ⇒ không chạy được khi chưa hỏi | Ruling: T1 test kiểm Catalog có 2 mục + Catalog hợp lệ (bộ kiểm PermissionCatalog), KHÔNG sync — test xanh không cần ghi DB — sai thì T10 thiếu dòng quyền thật, hỏi user lúc đó |
| T1 ↔ T2 | T2 `makeReceiver` cần dòng `permissions` cho 2 mã | Ruling: trait `IssueTestHelpers::ensureAssignCodes()` chèn 2 dòng permissions trong transaction nếu chưa có — test tự đủ — giá: nếu cột NOT NULL khác thì implementer đọc schema |
| T2 tự kiểm | `actWith($companyId, [$code => 0])` — quyền action, scope nên là NULL | Ruling: implementer đọc `role_has_permissions.scope` (nullable?) + `PermissionChecker::holdersQuery`, dùng giá trị mà `holders()` nhận cho quyền action — giá: chọn sai thì holders rỗng, test T2 bắt ngay |
| T3 ↔ T4–T8 | Test T4+ ghi `assigned_by` ⇒ cột phải có trong db_gop_6_11; DDL MySQL không rollback | STOP-ASK: xin user chạy đúng migration `2026_11_27_000001_add_assigned_by_to_issues_table` vào db_gop_6_11 trước T4 |
| T5 ↔ T8/T11/T14 | T5 đổi kiểu `nextStatusTransitions()` → `[status => {requires, action}]`; T8/T11/T14 đọc `action` | khớp (tên `action`, giá trị assign/reassign/recall/transfer/start/resolve/approve/reject/reopen/close) |
| T5 ↔ T9 | T9 xoá `handlingLeadId`/`isHandlingLead`; T5–T7 đã thay mọi chỗ gọi | khớp; T9 giữ `is_handling_lead` trong Resource trỏ `isUnitAssigner()` |
| T6 ↔ T2 | T6 dùng `managedUnits()` | khớp chữ ký T2 |
| T7 ↔ T3 | T7 dùng `assigned_by` | khớp |
| T10–T14 | cần server chạy code mới + dòng quyền thật | STOP-ASK lúc tới T10 |


Task 1: complete (commits 3de9d5a..af4a41b, review clean — 2 Minor ghi nhận, không sửa)
Note: phpunit.xml không quét Modules ⇒ chạy test theo đường dẫn file
User permission (21/11, sau T1): "cho phép chạy mọi migration cần thiết trong khi làm" ⇒ chạy lẻ bằng --path, --pretend trước; KHÔNG chạy 2026_11_26_000001_move_personal_todo_due_to_start (không liên quan). catalog-sync vẫn chưa được phép.
Task 2: complete (commits af4a41b..5ad610d, review clean — Minor: (1) import thừa IssueV2ApiTest → dọn ở T9; (2) loadReceivers N truy vấn/holder lần đầu mỗi đơn vị — chấp nhận, đệm request; (3) receivers không kiểm P∈D → Request T4/T8 phải kiểm; (4) transferUnitOf trả [0,…] khi NV không có phòng → T5 coi 0 = không có đơn vị; (5) managedUnits không lọc status — chỉ gọi cho người đăng nhập)
Task 3: complete (commits 5ad610d..4989883, review clean; migration Ran batch 524 trên 127.0.0.1/db_gop_6_11, đã tự kiểm migrate:status)
Task 4: complete (commits 4989883..4c93964, review clean — Minor → dọn ở T9: (1) CurrentCompany null ⇒ câu "Phòng ban không thuộc công ty đang thao tác"; (2) ValidatesHandlingUnit::unitId "0"→0 nên chuẩn hoá falsy→null; (3) chưa sync mã ⇒ UnknownPermissionCode ném trong FormRequest = 500 trên local/testing — deploy phải catalog-sync)
Task 5: complete (commits 4c93964..3c5e125, review clean — Minor → T9: (1) IssueUpdateStatusRequest tập null không lọc công ty ⇒ lọc CurrentCompany; (2) WorkspaceIssueListService.php:57 câu ⓘ "trưởng đơn vị xử lý" → "người có quyền giao việc"; (3) not_in áp mọi trạng thái, chỉ khác câu báo — để nguyên; (4) T8 assignable-employees PHẢI 403 khi không có bước assign/reassign/transfer. Note: IssueAccess::assertWritable chặn người có quyền đơn vị cho tới T6)
Task 6: complete (commits 3c5e125..f3c872b, review clean — Minor: test lead_id chấp nhận 403|422; rà nơi gọi applyPermissionScope → T9 Step 4)
Task 7: complete (commits f3c872b..a8be9f6, review clean — Minor → T9: thêm ca chuyển việc khi assigned_by ≠ người tiếp nhận; Mở lại phân công người khác báo cả người cũ (theo §5.7); thu hồi không có tin chat nhóm — spec không đòi)
Task 8: complete (commits a8be9f6..eebbe92, review clean — Minor: receivers không kiểm phòng hoạt động (chấp nhận); DetailIssueResource gán inline → T9)
Ruling: nguồn "NV công ty đang thao tác" cho tập null (API assignable-employees + PATCH validator) = company_employees.company_id = CurrentCompany::id() + employee_infos.status=1 — cùng định nghĩa PermissionChecker dùng — sai thì NV làm chéo công ty hiện/ẩn lệch form tạo
User permission (21/11, trước T10): mở cặp cổng api :8075 + client :3075 từ worktree (tắt đúng PID khi xong); chèn tay ĐÚNG 2 dòng permissions + vai trò tạm + dòng quản lý cho tài khoản thử trên db_gop_6_11 (gỡ + xoá cache khi xong); chặn/tránh push thật.
DB write: permissions id 1000003185 (assign.giao_viec_nhan_su_bo_phan.assign), 1000003186 (…_phong_ban.assign) — chèn tay 21/11. Servers: api :8075 PID 60251 (php artisan serve), client :3075 (npm run dev, PID xem lsof).
Note: UuTien1ToolsTest 4 ca test_viec_tong_hop_* đỏ — có sẵn: nhánh không đụng Agent/MyTodo (diff --stat 3de9d5a..HEAD), liên quan migration chưa chạy 2026_11_26_000001_move_personal_todo_due_to_start (commit 0b39aefc0) — không sửa
Task 9: complete (commits eebbe92..bfc4a3e, review clean — Minor: isActiveEmployee lặp điều kiện status, chỉ chọn câu báo)
BE T1–T9 xong. FE bắt đầu: client worktree HEAD 30497ca79
Safety: worktree .env FIREBASE_CREDENTIALS trỏ file không tồn tại (push lỗi = an toàn); đặt QUEUE_CONNECTION=database (cũ: sync) — trả lại khi xong; 0 queue:work đang chạy. Kiểm FE: xoá job sinh ra trong khung giờ kiểm.
DB rows (T10, gỡ khi xong FE): roles 1000002871 + role_has_permissions (perm phong_ban, scope NULL) + employee_has_roles (NV 13, cty 1); issues 10513, 10514 (dữ liệu thử)
Task 10: review → 2 Important (I1 ô Người phụ trách không lọc công ty đang thao tác + BE store chỉ exists; I2 phòng/bộ phận ngừng hoạt động không hiện 🔒 khi Sửa). Minor deferred: (m3) departmentOptions không fail-closed khi thiếu current_company; (m4) receivers 422 có thể bắn toast toàn cục; (m5) watcher formError chết. IssueDetailTab sửa đơn vị tại chỗ chưa kiểm người nhận → T11.
Ruling (I1): thêm API BE GET assign/work-assign/company-employees dùng EmployeeOptions::activeOfCurrentCompany (cùng nguồn PATCH) + IssueStoreRequest/IssueUpdateRequest assignee_id kiểm cùng nguồn (422 "Người được chọn không thuộc đơn vị được giao") — form dùng API này thay store.allEmployeesOptions cho ô Người phụ trách — giá: thêm 1 API gọi khi mở chế độ Đích danh
Task 10: fix round 1/5 (2 addressed, 0 open; commits api bfc4a3e..b015e87, client 62809752..c0e4144)
Task 10: complete (client 30497ca..c0e4144, api thêm b015e87) — minor (deferred): phòng công ty khác cũng hiện 🔒; companyEmployeesLoading không khai data(); lỗi tải company-employees không báo; m4 receivers 422 có thể bắn toast toàn cục. Vai trò tạm T10 đã xoá; issues 10513/10514 còn (dữ liệu thử).
Task 11: review → 2 Important. I1 e2e issue-panel-v2.spec.ts dùng mã cũ act-<status> + chữ "Đổi người phụ trách" ⇒ Ruling: chuyển vào T12 (plan T12 vốn sửa file này) — kèm danh sách dòng :256 :290 :453 :469 :470 :473 :500 :512-515 :528 :532 :536 :594 :595 :608 — giá: không. I2 list lệch panel với người tạo ⇒ Ruling: Issue::canHandle() = !empty(nextStatusTransitions()) (CLAUDE.md bắt list = detail) — giá: người tạo thấy nút Xử lý trên gần mọi vấn đề mở; đổi lại 1 hàm. Minor deferred: receivers lỗi 500 không báo; nút đầu luôn primary; assignable 403/rỗng không giải thích dưới ô.
Task 11: fix round 1/5 (1 addressed, 0 open; api b015e87..276c9f4)
Task 11: complete (client c0e4144..5d28d7d, api 276c9f4) — minor deferred: canHandle mỗi dòng tính nextStatusTransitions (đệm request); xem Minor review T11. Note: WorkItemPeriodTest test_meeting_va_personal đỏ có sẵn (commit 0b39aefc0, nhánh không đụng MyTodo)
Task 12: review → 2 Important (I1 issue-unit-assign gọi API thật không chặn worker + không assert jobs còn lại = 0; I2 issue-panel-v2 gỡ vai trò tạm không flush cache quyền). Minor deferred: [403,422] ở :449; afterAll không try/catch; ca 10 thiếu dòng danh sách người không quyền; beforeAll ≤30 tinker. Note: controller đã kiểm FIREBASE_CREDENTIALS worktree trỏ file không tồn tại ⇒ hiện không push được; workspace-issues 6a + 5 ca sau chưa chạy với hành vi mới (cần socket).
Task 12: fix round 1/5 (2 addressed, 0 open; e2e ngoài git)
Task 12: complete (e2e: issue-unit-assign 10/10 + issue-panel-v2 11/11 = 21 passed; workspace-issues 11 passed trừ 6a cần socket; issue-detail-access 3 passed 1 skipped marker vá quyền đọc) — minor: regex horizon rộng
Task 13: implementer DONE (app b8a95c5). VI PHẠM: brief controller bảo subagent nền build+simulator, trái TPE_APP/CLAUDE.md:36 — đã báo user, ghi memory. Từ T14: subagent chỉ code+analyze; controller tự kiểm simulator T13+T14.
Task 13: code review clean (minor: app không chặn Lưu khi không có người tiếp nhận — đúng skill app-form, BE 422; lỗi handling_department_id treo khi đổi bộ phận → sửa trong T14; Sửa đích danh không gửi handling_* — an toàn). Chờ controller kiểm simulator.
Task 14: code review clean (minor: sheet giữ lựa chọn cũ sau 422 status; lỗi tải assignable không thử lại; icon riêng qua WorkStatusChoice thay appButtonIcon (custom_view cần hỏi); app tự kiểm bắt buộc (câu trùng BE); maxLength 500 vs BE 1000; thứ tự [Hủy|chính] mâu thuẫn memory — cần user chốt)
Controller simulator check T13+T14 (21/11 ~22:05–22:16, flutter PID 26444 đã kill): chi tiết 5 vai khớp API (A người tạo: Đổi người/Thu hồi/Đóng; B phụ trách: Đang xử lý/Chuyển người khác/Đóng; C quyền đơn vị: Đổi người, 4 người = API; D: không nút; E: Phân công); Đổi người chạy thật (11074 assignee 1155, assigned_by 13); Thu hồi chạy thật (11072 → new); Đóng thiếu lý do bị chặn; chọn người trống bị chặn; Chuyển người khác 0 người = API (phòng 111 chỉ có NV 13). Form: chế độ đơn vị mặc định, lỗi chưa có người tiếp nhận đúng câu (phòng 45, phòng 5, phòng 36), Bộ phận hiện khi phòng có bộ phận, chọn BP20 ⇒ lỗi phòng mất + "Sẽ gửi tới: DNS Admin", Đích danh ẩn phòng/bộ phận. Chưa kết luận: 3 lần chạm giữa ô Phòng ban không mở picker (chạm mép phải thì mở) — có thể do MCP chạm lúc trôi. Dọn: role 1000003108 + rhp + ehr + emd 1916, notifications 3, jobs 6; để lại issues 11072–11076 [APPTEST].
Task 13: complete (app 6f881ea..b8a95c5)
Task 14: complete (app b8a95c5..05130bc)
Final review: verdict merge sau khi sửa I1 (N+1 loadReceivers) + việc deploy I2 (catalog-sync, cả dev hrm_crm) + I3 (= Task 15 danh sách cấp quyền, cần DB prod/rehearsal — hỏi user). Fix wave: I1 + minor 1 (câu BE/web lệch) + 2 (câu đích danh "không thuộc công ty đang thao tác") + 3 (ghi chú Catalog). Minor 4–8 + nút sheet app → báo user.
Final fix wave: c89002ba6 (api) + 91c9a8a7c (client) — re-review: I1 m1 m2 m3 ADDRESSED, không lỗi mới. Minor: thiếu test cờ all_department ở company_employees / part_ids có dấu cách / dòng quản lý công ty khác; câu báo NV đã nghỉ lệch giữa store và PATCH.
