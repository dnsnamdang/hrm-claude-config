# Phiếu giao việc trong ngày: tự tính Hoàn thành / Quá hạn theo dữ liệu chấm công (#12120) — @cuong61n

Nguồn: Redmine #12120 (TPE Lệ tạo, Nguyễn Huyền giao 18/11/2026). Phân hệ Công việc, nền tảng Web App.
Màn: Văn phòng số › Công việc › Giao việc – công tác › Phiếu giao việc trong ngày; liên thông "Lịch làm việc của tôi" (`/assign/my-todo`).

## Quyết định đã chốt (user, 20/11/2026)
- Chấm công hợp lệ = có ≥ 1 lượt check-in thành công (`timesheets.accept = 1`), gắn phiếu qua `job_type='jobassignment'` + `job_id` = id phiếu; KHÔNG cần check-out.
- Tính THEO TỪNG NGƯỜI: ai chấm công thì phiếu của người đó Hoàn thành.
- Đã chấm công mà chưa Nhập kết quả vẫn là Hoàn thành, không bắt buộc nhập kết quả.
- Khớp chấm công theo `timesheets.employee_info_id = employee_infos.ssn` (KHÔNG theo employee_infos.id — xem memory).
- Tính live khi đọc (không thêm cột, không cron). Phiếu không lưu trạng thái Hoàn thành/Quá hạn; `status` chỉ là trạng thái duyệt.

## Phase 1 — BE
- [x] (20/11/2026) `TimesheetWorkItems`: thêm cờ `my_checkin` (EXISTS timesheets của chính người xem), `hasDone()` = có KQ hoặc có chấm công; sửa `statusInfo`/`statusGroup`
- [x] (20/11/2026) `TimesheetWorkItems::listItems`: lọc done/pending theo hasDone (có chấm công → vào "done", rút khỏi "pending")
- [x] (20/11/2026) `TimesheetWorkItems::calendarItems`: `is_overdue` phiếu giao việc so THEO GIỜ (now > giờ "Đến ngày" muộn nhất), không so theo ngày
- [x] (20/11/2026) `WorkReminderService` nhánh `ts_job`: không nhắc nhập KQ / quá hạn với người đã chấm công
- [x] (20/11/2026) Rà chỗ khác tính "xong" của ts_job (Agent tool, MyTodoService…)
- [x] (20/11/2026) Kiểm: php -l; test tinker phiếu có / không chấm công, 2 người cùng phiếu; index `timesheets(job_id, job_type)` đã có (migration 2026_09_16_000002)

## Ghi chú
- Không sửa FE: FE/app đọc `status_group` + `is_overdue` do BE trả.

## Kết quả kiểm (20/11/2026, DB local, tinker trong transaction rồi rollback)
- Phiếu #29970 (1 người, chưa KQ): chưa chấm công → `doing` / "Đã duyệt" / quá hạn, nằm ở list pending; thêm 1 dòng timesheets (accept=1, job_type=jobassignment, employee_info_id=ssn) → `done` / "Hoàn thành", hết quá hạn, chuyển sang list done.
- Phiếu #29272 (2 người): A chấm công → `done`; B chưa chấm → vẫn `doing` ("Đã duyệt"). Truy vấn nhắc việc `ts_job` chỉ còn trả B.
- Test mở rộng (20/11/2026, transaction + rollback): quá hạn theo giờ — kết thúc 1h trước = quá hạn, 2h nữa = chưa, 3 ngày trước = quá hạn; chấm công `accept=0` / `job_type` khác / `job_id` khác / ghi theo `employee_infos.id` (không phải ssn) KHÔNG được tính; chấm công đúng → `done` "Hoàn thành"; chấm công + có KQ → "Đã nhập kết quả"; chỉ có KQ → `done`; `WorkReminderService::collect('ts_job')` thật chỉ trả người chưa chấm; qua `MyTodoService::getAll` (tab pending/done/tất cả, `is_overdue=1`) và `WorkCalendarService::getAll` đều đúng, không lỗi SQL.
- Chưa kiểm: cron nhắc chạy thật, giao diện web/app bằng mắt.

## Triển khai
- [x] (20/11/2026) Commit `91cfe2135` (chỉ 2 file) làm trên worktree tạm từ `origin/gop_db` (worktree gop_db-main có sửa dở của phiên khác, không đụng), push `gop_db` (fast-forward `729a7ced6..91cfe2135`).
- [x] (20/11/2026) PROD (hrm.eteksofts.com): kiểm trước repo sạch, HEAD = origin/gop_db; chạy `~/build_tpe.sh` (log `~/build_tpe_2011_12120.log`): "Nothing to migrate", worker restart, frontend không đổi nên bỏ qua build. Kiểm sau: HEAD `91cfe2135`, code mới có mặt, API 401 (cần đăng nhập), log laravel không lỗi mới.
- Trạng thái: ĐÃ deploy PROD 20/11/2026. Chưa lên dev / develop; chờ user/QA test trên prod.
- [x] (20/11/2026) User: merge gop_db mới nhất vào develop + build dev. Merge `origin/gop_db` → `develop` bằng worktree tạm, 0 xung đột: hrm-api `a11693231`, hrm-client `e38a3da10` (đã push). Dev (`~/build_tpe.sh`, log `~/build_tpe_2011_dev.log`): migrate `2026_11_25_000001_add_source_message_id_to_issues_table`, build frontend xong; HEAD server dev khớp origin/develop. Trạng thái: ĐÃ deploy dev + prod 20/11/2026. Chưa xem UI dev bằng mắt.

## Vòng 2 — tester báo: PGV quá giờ kết thúc, chưa chấm công, chưa nhập KQ mà không vào Quá hạn (20/11/2026, @cuong61n)
- Nguyên nhân: tab "Công việc của tôi" (danh sách) tự phân nhóm Quá hạn ở FE chỉ so NGÀY hạn với hôm nay (`TodoMainList.vue` `due < today`, thẻ đếm `index.vue`). Vòng 1 chỉ sửa tab Lịch (`calendarItems`) nên phiếu quá giờ nhưng còn trong ngày vẫn ở "Hôm nay".
- [x] (20/11/2026) BE `TimesheetWorkItems::listItem`: trả `is_overdue` cho phiếu giao việc (nhóm todo/doing và giờ kết thúc < hiện tại).
- [x] (20/11/2026) FE `TodoMainList.vue` + `index.vue` (thẻ đếm): `item.is_overdue === true || due < today` → nhóm Quá hạn.
- Làm trên stack cổng 3002 (worktrees/gop_db-client, nhánh gop_db) + API 8003 (worktrees/gop_db-api) theo yêu cầu user; worktree có sửa dở của phiên khác (comment/mention) nên KHÔNG ff/stash — chỉ chép 2 file BE từ origin/gop_db rồi sửa tiếp. Đã hoàn lại sửa nhầm ở cây gop_db-main (cổng 3000).
- Kiểm: API 8003 phiếu A (quá giờ) `is_overdue=true`, B (chưa đến giờ) `false`, C (đã chấm công) không còn ở danh sách chưa xong. Playwright cổng 3002 (namdangit): A nằm nhóm QUÁ HẠN, B ở HÔM NAY + TUẦN NÀY, thẻ "Quá hạn" tính cả A. Dữ liệu thử `[TEST-12120]` (job_assignment_notes 30046–30048 + 1 dòng timesheets) để lại local.
- CHƯA commit/push/deploy. Chưa làm: phiếu công tác (PCT) quá giờ — task #12120 chỉ ghi Phiếu giao việc, chờ user chốt; app TPE_APP danh sách (`ui/my_todo/my_todo_list_view.dart:198` cũng so theo ngày) — chờ user chốt.
- [x] (20/11/2026) User chốt: phiếu công tác (PCT = `business_trip_assigns`, mã `PCT<id>`) làm tương tự PGV. `TimesheetWorkItems`: PCT có cờ `my_checkin` (timesheets `job_type='business_trip'`, `job_id` = id phiếu, `accept=1`, `employee_info_id`=ssn); lọc "xong/chưa xong" của PGV và PCT dùng chung closure `$applyDoneFilter`; quá hạn theo GIỜ cho cả 2 loại qua `isPastEnd()` (giờ kết thúc `00:00:00` coi là chỉ có ngày → hết hạn cuối ngày đó); `is_overdue` ở danh sách trả cho cả PCT. `WorkReminderService` nhánh `ts_business` bỏ người đã chấm công. KHÔNG làm "Phiếu giao công tác" bên Giao việc (`assign_requests`, job_type `new_business_trip`) — loại khác.
  - Kiểm (tinker, rollback): PCT quá giờ về chưa CC → doing/Quá hạn; chưa tới giờ → không; quá giờ + đã CC → Hoàn thành; quá giờ + có KQ → "Đã nhập kết quả"; CC `accept=0` / `job_type` khác không tính; `to_time` 00:00 hôm nay chưa quá hạn; nhắc `ts_business` chỉ còn phiếu chưa xong; chạy lại test PGV cũ vẫn đạt. Playwright cổng 3002: PCT-1 vào QUÁ HẠN, PCT-2 ở HÔM NAY, PCT-3 (đã CC) không ở danh sách chưa xong. Dữ liệu thử `[TEST-12120]` PCT 11408–11410 để lại local.
  - Trạng thái: sửa ở worktrees/gop_db-api + gop_db-client (cổng 8003/3002), CHƯA commit/push/deploy.
- [x] (20/11/2026) User: app cũng so sánh GIỜ giống web. TPE_APP: `ui/my_todo/my_todo_list_view.dart` (nhóm Quá hạn: `it.isOverdue || d.isBefore(today)`) + `ui/my_todo/widget/work_item_card.dart` (tô đỏ dòng hạn ở tab danh sách: thêm `it.isOverdue`). Chỉ phiếu giao việc / phiếu đi công tác có cờ `is_overdue` từ BE, loại khác vẫn theo NGÀY. `dart analyze lib/ui/my_todo` sạch.
  - Kiểm: iOS simulator iPhone 15 (riêng, không đụng iPhone 15 Pro đang có phiên khác dùng — sau đó user bảo tắt iPhone 15 Pro) + Android emulator Pixel_4_API_29, flavor tpeLocal trỏ API 8003 (`--dart-define=APP_API_BASE_URL`), TK namdangit: PGV-A (quá giờ, chưa CC) và PCT-1 (quá giờ về, chưa CC) vào QUÁ HẠN + dòng "Hạn … hôm nay" đỏ; PGV-B và PCT-2 (chưa tới giờ) ở HÔM NAY; phiếu đã chấm công không nằm trong danh sách chưa xong. Log Flutter iOS: 0 lỗi; log Android: app 0 lỗi (1 dòng FATAL EXCEPTION thuộc tiến trình khác — lệnh `uiautomator dump` tự chạy khi debug đụng UI automation của mobile-mcp, không phải app). `dart analyze lib/ui/my_todo`: 0 lỗi mới (1 info `prefer_const_constructors` ở contacts/new_contact_sheet.dart có từ trước). Lưu ý: lần mở đầu trên iOS báo "Mất kết nối mạng" do API 8003 (php -S 1 luồng) kẹt hàng đợi ~20s → connectTimeout; kéo tải lại là hết, không phải lỗi code.
  - Trạng thái: CHƯA commit/push; app cần build + phát hành bản mới thì máy khách mới có (nhánh app đang đứng: feature/app-phe-duyet, nhiều sửa dở của người khác — khi commit chỉ lấy 2 file này).

## Triển khai vòng 2 + PCT + app (20/11/2026)
- [x] App: commit `453c5bf` (2 file `ui/my_todo`) làm trên worktree tạm từ origin/develop, đã push `develop` (nhánh feature/app-phe-duyet đang có sửa dở của người khác nên không đụng). CHƯA đưa sang `tpe`, CHƯA build/phát hành app — user tự quyết lúc nào build.
- [x] Web: BE `e3b240dd9` (PCT hoàn thành/quá hạn theo chấm công, `is_overdue` ở danh sách, giờ 00:00 = chỉ có ngày) + FE `3c5ef850d` (nhóm Quá hạn + thẻ đếm theo `is_overdue`) đã push `gop_db`. Làm bằng worktree tạm từ origin/gop_db (2 worktree gop_db dùng chung có sửa dở của phiên khác, không ff/stash).
- [x] PROD TPE (hrm.eteksofts.com) theo yêu cầu user "build prod TPE là được": kiểm trước repo sạch (client chỉ có `yarn.lock` sửa sẵn từ lần build trước, không đụng), chạy `~/build_tpe.sh` (log `~/build_tpe_2011_12120_web.log`): "Nothing to migrate", build frontend xong. Kiểm sau: api `e3b240dd9`, client `3c5ef850d`, code mới có mặt, web 200, API 401 (cần đăng nhập). Build cũng kéo theo 1 commit của người khác đang chờ trên gop_db: `ad5dc5743` Tri Lee "lọc dữ liệu theo công ty ĐANG THAO TÁC" (api) và `b621e464f` "gợi ý @tag hiện tối đa 50 người" (client).
- Chưa làm: merge gop_db → develop + build dev (user chỉ bảo build prod); chưa kiểm bằng mắt trên prod.

## Vòng 3 — Issue ISS-202611-0015 (chị Huyền báo 20/11, xem 25/11/2026, @cuong61n)
- Nội dung: "lịch công việc của tôi, có PCT kỹ thuật, không có dữ liệu chấm công nhưng có phiếu nhập KQ → vẫn bị quá hạn". Ảnh đính kèm là biên bản review Mytodo: "Nếu phiếu công tác kỹ thuật / phiếu giao việc chấm công / phiếu công tác chấm công: không có dữ liệu chấm công nhưng có nhập KQ → trạng thái hoàn thành".
- [x] (25/11/2026) Điều tra (DB prod hrm_erp_gop + DB dev hrm_erp_test qua hrmdb, tinker read-only `WorkCalendarService::getAll` cho user 867 trên cả prod lẫn dev, không đăng nhập web):
  - Prod: lịch chị Huyền tháng 11 không có PCT nào; chị test trên DEV. Dev: `assign_business` PCT-14690 (Giao việc › Phiếu giao công tác, 12/11 10:00–17:00, status 3 Đã duyệt) hiện `doing` + Quá hạn, dù đã có 3 phiếu nhập KQ (`wr_assign_tasks` 11933/18656/18717, status 2 Đã nhập KQ, nối qua `assign_business_tasks.jobinvoiceable_id`), chị Huyền là executor/leader của 11933. Không có lượt chấm công.
  - Nguyên nhân: "PCT kỹ thuật" = `assign_requests` type 2 (loại `assign_business`), KHÔNG phải `business_trip_assigns` (ts_business). Vòng 2 đã chủ động bỏ loại này ("loại khác"). `WorkItemStatusGroup` xếp `assign_business` theo `assign_requests.status`: DA_DUYET(3)/DA_NHAP_KET_QUA(5) → DOING, chỉ DA_DUYET_KET_QUA(7) → DONE. Nhưng thực tế nhập KQ không đổi status PCT — prod: status 3 có 6.207 phiếu, status 5/7 = 0 phiếu; 1.027 PCT status 3 đã DUYỆT KQ (`wr_assign_tasks.status=3`) vẫn là "Đã duyệt"/doing → mọi PCT đã nhập/duyệt KQ qua ngày đều bị Quá hạn trên lịch + danh sách Việc của tôi. Quá hạn PCT này cũng còn so theo NGÀY (`end < today`), chưa theo giờ; chưa có logic chấm công (#12120).
  - PCT10823 (ts_business) + PGV 31839/31840 của chị trên dev hiện Quá hạn là ĐÚNG: `result` NULL, 0 lượt chấm công.
- [x] (25/11/2026) User chốt: (1) ai có tên trong phiếu nhập KQ thì người đó Hoàn thành — theo TỪNG NGƯỜI; (2) KHÔNG xét chấm công; (3) quá hạn theo GIỜ `to_time`.
- [x] (25/11/2026) BE (hrm-api, cây gop_db-main, sạch trước khi sửa) — 6 file trong `Modules/Assign/Services/MyTodo/`:
  - Mới `AssignBusinessResult.php`: SQL EXISTS "người xem có tên trong phiếu nhập KQ" = `assign_business_tasks` (jobinvoiceable_type = TpWrAssignTask) → `wr_assign_tasks.status ∈ {2,3,4,5,6,8}` (đã nhập KQ trở đi, trừ 0/1/7 chưa nhập và 9 Huỷ) và (`w.created_by` = người xem HOẶC là executor `wr_assign_task_executors.employee_id`) — prod chỉ 57/2.115 phiếu KQ có người lập nằm trong executor nên phải lấy cả 2. `withMyResult()` gắn cờ `my_result`; `myResultSqlForColumn()` cho query nhắc việc.
  - `WorkItemStatusGroup::of($type,$status,$entity=null)`: `assign_business` status 3 + `my_result` → done. Thêm status 8–11 (bước HSTT/ĐNTT sau duyệt KQ) vào DONE — trước đây không có trong bảng nên rơi về TODO (prod ~1.700 phiếu status 9/11).
  - `WorkCalendarService`: `fetchAssignBusinesses` dùng `withMyResult`; `build()` truyền entity; `is_overdue` của `assign_business` so theo giờ (`TimesheetWorkItems::isPastEnd`, đổi sang public).
  - `MyTodoService`: `getAssignBusinesses($userId,$excludeDone)` — "Chưa xong" bỏ phiếu đã có tên trong KQ, "Tất cả" giữ; `getClosedItems` nhóm done lấy thêm status 3 + my_result, mốc 30 ngày tính cả theo `wr_assign_tasks.updated_at` (nhập KQ không đụng `updated_at` PCT); `normalizeItem` truyền entity + trả `is_overdue` theo giờ; `getStatusText`: 3 + my_result → "Đã nhập KQ" (success), thêm chữ cho 8–11.
  - `WorkReminderService` nhánh `assign_business`: loại người đã có tên trong phiếu KQ khỏi nhắc hạn / quá hạn.
  - FE web + app KHÔNG sửa: đã xếp nhóm Quá hạn theo cờ `is_overdue` và nhóm trạng thái theo `status_group` từ vòng 2.
- [x] (25/11/2026) Kiểm: `php -l` 6 file sạch; phpunit `Modules/Assign/Tests/Feature/MyTodo` 9/9 pass; tinker DB local `local_hrm_erp` trong transaction rồi rollback — PCT 12690 (2 người, 1 người là executor phiếu KQ): người có KQ → lịch "Đã nhập KQ"/done/không quá hạn, danh sách chỉ ở "Đã xong"/"Tất cả"/nhóm done, KHÔNG còn trong nhắc việc; người chưa có KQ → "Đã duyệt"/doing/quá hạn, ở "Chưa xong"/nhóm doing, vẫn bị nhắc. PCT 13330: chưa tới giờ về → doing/không quá hạn; quá giờ về 10 phút cùng ngày → quá hạn; status 11 → "Đã lập ĐNTT"/done.
- [x] (25/11/2026) Test kỹ theo yêu cầu user (stack local API :8000 + client :3000, DB local_hrm_erp):
  - Dữ liệu thử `[TEST-ISS15]` 17 phiếu PCT-17854…17870 (để lại local), 3 TK: A namdangit (13), B cannt.kd1 (25), C manhnv.kd1 (30, chỉ là executor phiếu KQ, không trong PCT). Ca: KQ status 2 cho A; KQ status 1 (chưa nhập); KQ Huỷ (9); A chỉ là `created_by` phiếu KQ; KQ status 3 cho B; chỉ JobRequest; chưa tới giờ về + có KQ; chưa KQ quá giờ 10 phút cùng ngày; PCT chờ duyệt có KQ; status 11; C executor nhưng không trong PCT; KQ cho C; 2 phiếu KQ (Huỷ + status 2); không duyệt (6); status 8; KQ status 7 (đang nhập); PCT về 40 ngày trước nhưng KQ nhập hôm nay.
  - API thật bằng JWT (`scratchpad/api_test.py`): 3 TK × 17 ca × (lịch + danh sách pending/done/all + status_groups doing/done/todo/stopped) = 100% đúng kỳ vọng (2 "FAIL" đầu là kỳ vọng viết sai: PCT về 40 ngày trước nằm ngoài lookback 30 ngày của danh sách Chưa xong của B — hành vi cũ, đúng). C không thấy phiếu nào.
  - Nhắc việc `WorkReminderService::collect('assign_business')`: A bị loại khỏi P1/P4/P7/P13 (đã có tên KQ), B vẫn bị nhắc; P5 chỉ còn A; P9/P10/P14/P15 không ai bị nhắc.
  - Playwright web TK A: tab Công việc của tôi nhóm Quá hạn đúng 8 phiếu (P2,P3,P5,P6,P8,P11,P12,P16), lọc "Đã xong" đúng 7 phiếu (P1,P4,P7,P10,P13,P15,P17) chữ "Đã nhập KQ"/"Đã lập ĐNTT"/"Đang lập HSTT"; tab Lịch tuần hôm nay 16 thẻ đúng chữ + badge Quá hạn (P1/P7 không badge, P14 Không duyệt không badge, P9 Chờ duyệt có badge). TK B: Hôm nay P7 (chưa tới giờ về, không quá hạn), Quá hạn 9 phiếu (P1,P2,P3,P4,P6,P8,P12,P13,P16), P5 không còn ở Chưa xong, P11 không thấy. Console 0 lỗi.
  - Hồi quy: phpunit `Modules/Assign/Tests/Feature/Workspace` 379 test: 65 fail — giống hệt trước khi sửa (so bằng git stash), không liên quan; `MyTodo` 9/9 pass. API `my-todo` pending/all/calendar ~0,3s. Index đã có: `assign_business_tasks(assign_request_id)`, `wr_assign_task_executors(wr_assign_task_id, employee_id)`.
- Chưa làm: commit/push/deploy (chờ user); JobRequest (464 dòng `assign_business_tasks` loại khác) KHÔNG tính là phiếu nhập KQ — nếu nghiệp vụ coi là có thì bổ sung.

#### Deploy vòng 3 — 25/11/2026
- [x] 25/11/2026 Commit hrm-api `445e2e9d3` `fix(my-todo): PCT kỹ thuật xong theo từng người đã nhập KQ (ISS-202611-0015)` → push `origin/gop_db` (6 file `Modules/Assign/Services/MyTodo/`, không migration, không FE).
- [x] 25/11/2026 Deploy PROD `~/build_tpe.sh` trên hrm-prod: pull gop_db → migrate (không có gì) → route:cache → restart supervisor/socket OK; FE không đổi nên bỏ qua build. Prod đang ở `445e2e9d3`.
- [x] Smoke test prod (tinker chỉ đọc): user cuong61n my-todo pending 3 / done 3 / lịch tuần 5, 0.16s; NV id 240 (có 26 PCT đã nhập KQ) → 26 phiếu ở Đã xong chữ "Đã nhập KQ" nhóm done, 3 phiếu chưa KQ ở Chưa xong nhóm doing (1 quá hạn theo giờ to_time). Không lỗi SQL, laravel.log sạch.
- [ ] Chờ chị Huyền test lại trên prod theo issue ISS-202611-0015 (đóng issue nếu OK).

## Testcase (02/12/2026, @khoipv)
- [x] (02/12/2026) Sinh `testcase.xlsx` (36 TC, P0 50%, check_tc 0 lỗi) bằng `gen_testcase.py` — CHỈ logic #12120 cho Phiếu giao việc trong ngày: quá hạn theo giờ "Đến ngày" muộn nhất (mốc 00:00 = cuối ngày), Hoàn thành khi có chấm công hợp lệ / nhập KQ, tính theo từng người, bộ lọc Chưa xong/Đã xong/Tất cả, thẻ đếm, nhắc việc. KHÔNG gồm phần mở rộng phiếu đi công tác (e3b240dd9) và PCT kỹ thuật (vòng 3, ISS-202611-0015).
