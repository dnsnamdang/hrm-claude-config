# Plan — Di trú dữ liệu 1 công ty (Hướng B, ánh xạ ID liền mạch)

> Spec: `docs/superpowers/specs/2026-06-17-di-tru-du-lieu-cong-ty-design.md`
> Tóm tắt: `.plans/di-tru-du-lieu-cong-ty/design.md`
> Feature CHỈ Backend (artisan command + config). Nguồn: `local_hrm_green` (cty id=1). Đích: `hrm_prod_local` (tạo cty mới).
> NGUYÊN TẮC: mọi thao tác chạy `--dry-run` trước; chạy thật chỉ trên bản copy DB rồi mới tới cửa sổ bảo trì; backup trước mỗi lần chạy thật.

---

## Phase 0 — Catalog & classification (sinh tự động + duyệt) ✅ DONE 2026-06-18

- [x] Quét `information_schema` bảng có `company_id` + COUNT(*) (259 bảng)
- [x] Quét bảng OWNED qua khóa cha (pass 2): pivot/con không có company_id (department_missions, *_manpower_missions, *_position_titles/missions, employee_salary_history_missions...)
- [x] Phân loại SHARED(9) / OWNED-MIGRATE(86) / SKIP(193)
- [x] Bản đồ FK "cột → OWNED:x / SHARED:x(key) / GIỮ NGUYÊN" + verify bằng JOIN; special: json_fk, poly_fk, set_null, rename_suffix
- [x] Xác nhận files rỗng, ảnh là cột path; bank_branches NULL→giữ NULL
- [x] Xuất `config/company_migration.php` (php -l PASS) + báo cáo `phase0-catalog.md`
- [x] Người dùng DUYỆT: CRM bỏ, Training đưa, danh mục nhỏ đưa, devices OR NULL; Nhóm 1 áp dụng mặc định; pending_review=0
- [x] Verify employee_id columns (sửa late_early_outs + timekeeping_exemptions → employee_infos)

## Phase 1 — Hạ tầng (connection + seeder + helper + backup) ✅ DONE 2026-06-18
> Service `app/Services/CompanyMigration/CompanyMigrationService.php` + `database/seeders/CompanyMigrationSeeder.php` + connection `mysql_source` + .env. 11 unit test xanh, kết nối thật 2 DB OK, `migration_id_map` tạo runtime. Helpers: allocateIds/translateFk(run_id-scoped)/computeNewIds/ensureMapTable/bumpAutoIncrement/loadCatalog/applyModuleFlags.

- [ ] Thêm connection `mysql_source` vào `config/database.php` (đọc biến `DB_*_SOURCE`)
- [ ] Thêm biến `.env`: `DB_CONNECTION_SOURCE=mysql`, `DB_HOST_SOURCE`, `DB_PORT_SOURCE`, `DB_DATABASE_SOURCE`, `DB_USERNAME_SOURCE`, `DB_PASSWORD_SOURCE` + tham số seeder: `MIGRATION_DRY_RUN`, `MIGRATION_SOURCE_COMPANY_ID`, `MIGRATION_RUN_ID`, cờ module `MIGRATE_CRM/MIGRATE_TRAINING/MIGRATE_SMALL_CATALOGS`
- [ ] Test kết nối cả 2 DB (in version + tên DB) — helper trong Service
- [ ] Tạo bảng `migration_id_map(table_name, old_id, new_id, run_id)` + index `(run_id, table_name, old_id)` (migration). LƯU Ý scope theo `run_id` (mọi DB nguồn đều có id trùng)
- [ ] Helper `allocateIds(table, oldIds[], runId) → map` (id mới = max(id) đích + rank, ghi map theo run_id) + unit test
- [ ] Helper `translateFk(table, oldId, runId) → newId` (tra map WHERE run_id) + unit test (self-ref + null + json_fk + poly_fk)
- [ ] Orchestrator 2 bước trong Service: **Bước A** cấp id mọi bảng OWNED của run → **Bước B** chèn + dịch FK. Xử lý vòng (departments↔groups↔employee_infos), special-handling (json_fk/poly_fk/set_null/rename_suffix)
- [ ] Tạo **`CompanyMigrationSeeder`** (gọi `CompanyMigrationService`) chạy `php artisan db:seed --class=CompanyMigrationSeeder`; đọc tham số .env; tôn trọng `MIGRATION_DRY_RUN` + cờ module
- [ ] Viết script/lệnh backup DB đích (`mysqldump hrm_prod_local` ra file timestamp) + hướng dẫn quy trình chạy nhiều công ty (sửa .env → seed → verify → lặp)

## Phase 2 — Shared mapping (natural-key) + đối soát ✅ DONE 2026-06-18
> buildSharedMap theo strategy: địa lý=id_identity (3 tầng: id+name→id≠name→fallback name+cha), banks=name(NFC normalize), permissions=tuple(100% khớp), majors/areas=name(rỗng), system_salary_compositions=unused. 29 test xanh. Đối soát thật: wards 13463/13463, provinces 44/44, districts 712/712 (692 id+name, 20 id≠name HCM), permissions 580/580, banks 5/12 (bank 7 MB của 1 NV miss→NULL).

- [ ] Helper `buildSharedMap(table, key)` so natural-key nguồn↔đích, trả map + danh sách KHÔNG khớp + unit test
- [ ] Dựng map cho: nations/provinces/districts/wards/banks/system_salary_compositions (theo `code`), majors/areas (theo `name` normalize)
- [ ] Dựng map `permissions` theo `(name, guard_name)` (kỳ vọng identity — cảnh báo nếu lệch)
- [ ] `--dry-run` xuất báo cáo đối soát shared: bao nhiêu khớp, liệt kê giá trị không khớp (đặc biệt majors/areas) để xử lý thủ công trước khi chạy thật

## Phase 3 — Core migration (companies → tổ chức → hồ sơ + số dư → config) ✅ DONE 2026-06-18
> Engine `runMigration(sourceCompanyId, runId, dryRun)` trong Service: 2 bước (A cấp id mọi bảng OWNED → B chèn+dịch FK). dry-run validate-only, dọn migration_id_map. DRY-RUN thật 86 bảng OWNED: 3501 dòng, companies=1/departments=14/employee_infos=123/employees=122 (đúng kỳ vọng sau loại 1 email). 710 FK OWNED không dịch được = 504 trỏ người email-đụng + 197 audit=0 + 9 dangling nguồn (0 bất ngờ). 32 SHARED miss = 29 province dangling nguồn + 3 bank. 41 unit test xanh.

- [x] Tiền-kiểm ĐỘNG: email đụng (`employees.email`+`employee_infos.email`, chuẩn hóa lower) → tập exclude (info_ids+employee_ids, đồng bộ chéo); tên cty đụng → hậu tố `(code)`/`(2)`
- [x] Chèn `companies` (id mới = target-company-id; tên đụng → hậu tố vào tên MỚI), lưu map
- [x] Chèn nhóm tổ chức (departments/parts/teams/groups/working_*/titles/ranks/rank_*/competencies/department_manpowers+con/missions/department_missions) — dịch FK đầy đủ, xử lý vòng (Bước A cấp id trước), json_fk assistants
- [x] Chèn `employee_infos` (bỏ người email đụng), FK org + shared (province/district/ward/bank), giữ cột path ảnh, bank_branch_id NULL
- [x] Chèn con hồ sơ NV (educations/relationships/bank_accounts/working_histories/concurrently/employee_manage_departments/info_conn_infos)
- [x] Chèn số dư: employee_salary_histories(+missions), employee_attendances
- [x] Chèn config có data (salary_*/insurance_configs/holidays/leave_types/working_shifts+details/late_early_outs/truncated_leaves+excepts/timekeeping_exemptions/overtime_*/regulations/labor_contracts/locations+conn_infos/devices OR-NULL/danh mục nhỏ)
- [x] Chèn Training (MIGRATE_TRAINING on): training_types/subjects/teachers/examiners/questions+answers+classifies(poly_fk)/exam_kits+questions+type_objects(poly_fk)/capability_*
- [x] CRM theo cờ (off → bỏ)
- [x] poly_fk (question_classifies/exam_type_objects), set_null (employees.rice_setting_location_id), json_fk (departments/groups assistants)
- [x] Bump `AUTO_INCREMENT` sau khi chèn mỗi bảng (chỉ chế độ thật)

## Phase 4 — Phân quyền (employees + roles + pivots) ✅ DONE 2026-06-18
> Tích hợp trong cùng engine runMigration (Bước B). Pivot composite-key KHÔNG có cột `id` (role_has_permissions/employee_has_roles/employee_has_permissions) xử lý riêng: Bước A bỏ cấp id, Bước B đọc theo filter + chèn không cột id + bỏ dòng dangling FK (permission_id NOT NULL trong PK). DRY-RUN: roles=4 (hậu tố ` (tên cty)`), role_has_permissions=906 (loại 167 trỏ permission đã xóa ở nguồn), employee_has_roles=22 (loại 3 của người email-đụng).

- [x] Chèn `employees` (bỏ dòng email đụng), dịch `employee_info_id`, lưu map employees
- [x] Chèn `roles` (tạo mới + hậu tố tên cty, idempotent appendSuffixIfNeeded), lưu map roles
- [x] Chèn `company_roles` (company_id=đích, role_id tra map)
- [x] Chèn `company_employees` (company_id=đích, employee_id tra map; loại người email-đụng)
- [x] Chèn `role_has_permissions` (id-less; company_id=đích, role_id tra map, permission_id map tuple; loại dòng permission dangling)
- [x] Chèn `employee_has_roles` (id-less; employee_id+role_id tra map; loại người email-đụng); `employee_has_permissions` (rỗng nguồn)
- [x] `employee_infos.company_role` dịch qua map roles (OWNED:roles trong fk-map; dangling id=1 nguồn → NULL)

## Phase 5 — Verify & cutover

- [x] Tạo bản copy DB đích → chạy thật trên copy (DRY_RUN=false) — ✅ ĐÃ CHẠY TRỌN VẸN (companies 8→9, employee_infos=123, ~3510 dòng, integrity sạch, id liền mạch, công ty cũ md5 khớp). Qua đó fix 4 lỗi insert dry-run không bắt: unique guard (titles/competencies...), check `<>''` (image→'-'), NOT NULL nhận NULL (created_by→0...), bump bỏ qua bảng id-less. 76 unit test xanh.
- [x] Chạy THẬT trên LOCAL `hrm_prod_local` (run_id=etekgreen) — ✅ companies 8→9, đếm DB khớp 100% kỳ vọng (NV 123, employees 122, dept 14, parts 45, groups 6, titles 67, lương 77, phép 283, quyền 906, ehr 22, company_employees 122)
- [x] Đối soát integrity trực tiếp trên DB: NV trỏ sai phòng ban=0, sai chức danh=0, lương trỏ sai NV=0, parent sai=0; id liền mạch (max employee_infos.id=1717, không nhảy 100M); công ty cũ (cty1=780 NV) nguyên vẹn; migration_id_map run etekgreen=2582 dòng
- [x] Verify nghiệp vụ qua Playwright: login API (current_company=9, hồ sơ EG-001 Ngô Cao Vinh, ảnh S3 load) + login trình duyệt (dashboard "Xin chào Ngô Cao Vinh"); admin di trú uyendtt.hr (role "Super Admin (ETEK GREEN)") xem màn Khối = đúng 6 khối ETEK GREEN (lọc theo cty9); NV thường bị chặn /human/employee (404) → phân quyền đúng
- [ ] **Test TÁI SỬ DỤNG** (chưa làm): sửa .env trỏ DB công ty thứ 2 + run_id mới → seed lại → xác nhận 2 công ty cùng tồn tại, map tách theo run_id
- [ ] Chạy thật PRODUCTION cho TỪNG công ty: backup → bảo trì → sửa .env (DB nguồn + run_id + cờ module) → seed → verify nhanh → mở lại → lặp công ty kế
- [ ] (Tùy chọn, NGOÀI scope di trú) super-admin công ty mới chỉ thấy data công ty mình ở màn "Danh sách tài khoản" — hiện app cho super-admin thấy toàn bộ (1198 tk) — cần sửa logic phân quyền app nếu muốn

## Phase 6 — Fix "Số NP còn lại" sai sau di trú (phép đã dùng trước cutover)

> Bug: màn timesheet/attendance/add (và dashboard/báo cáo phép/cắt phép) tính "đã dùng" tươi từ `timesheet_summaries.work_day_phep` — bảng này nằm SKIP (không di trú) → target=0 → NP còn lại bị thổi phồng đúng số ngày phép đã nghỉ năm nay trước cutover. Đo nguồn cty1: 2026 = **402.5 ngày / 63 NV** (TB ~6.4). Tất cả 63 NV map đủ + có dòng employee_attendances 2026 target (0 skip).
> Hướng (user chốt): bổ sung phép đã dùng năm cutover vào `employee_attendances.number_day_leave_outside` (nhãn FE "Số phép nghỉ ngoài PM" — đúng nghĩa "nghỉ ngoài phần mềm mới"). Công thức "đã dùng" = ts_target(0) + number_day_leave_outside → đúng cho TẤT CẢ màn cộng field này. KHÔNG đụng timesheet_summaries.

### BE
- [x] `CompanyMigrationService::foldPreCutoverUsedLeave(sourceCompanyId, runId, year, dryRun)` — đọc nguồn SUM(work_day_phep) năm cutover theo NV + number_day_leave_outside gốc → SET target `number_day_leave_outside = base_nguồn + used` (idempotent, recompute từ nguồn), match theo new_id+current_year+company_id. Trả báo cáo applied/skipped.
- [x] Gọi trong `runMigration` post-commit (chỉ chế độ thật) + preview số liệu nguồn cho dry-run → công ty sau tự đúng.
- [x] Command `company:fold-used-leave {--source=} {--run=} {--year=} {--dry-run}` — fix công ty đã di trú (cty9 run etekgreen year 2026).
- [x] php -l PASS + 75 unit test xanh (không regression).

### Verify
- [x] Dry-run command cty9 → đúng 63 NV / 402.5 ngày / target cty9 / 0 skip.
- [x] Chạy thật → DB: SUM(number_day_leave_outside) cty9 2026 = 402.5 (63 NV); **0 NV lệch** khi so NP còn lại TARGET vs NGUỒN trên toàn cty9 (đối chiếu cùng công thức app, clamp ≥0).
- [x] Verify API: get-total-leave-day EG-012→3.5, EG-043→9, EG-047→0, EG-007→5 (used=outside fold). KHỚP.
- [x] Verify BROWSER (Playwright, login uyendtt.hr EG-007): attendance/add "Số NP còn lại=5" (được sử dụng 9 / đã nghỉ 4); dashboard widget phép "4/9 Ngày" → fold đúng cả 2 màn.

### Checkpoint — 2026-06-20 (Phase 6 — Fix NP còn lại — DONE)
Vừa hoàn thành: Fix "Số NP còn lại" thổi phồng sau di trú. Root-cause: "đã dùng" tính tươi từ `timesheet_summaries` (SKIP, không di trú) → target=0. Giải: cộng phép đã dùng năm cutover vào `employee_attendances.number_day_leave_outside` (nhãn "Số phép nghỉ ngoài PM"). Method `foldPreCutoverUsedLeave` (idempotent, SET=base_nguồn+used) + tích hợp post-commit trong `runMigration` (công ty sau tự đúng) + command `company:fold-used-leave` (đã chạy thật cho cty9: 63 NV / 402.5 ngày). Verify: 0 NV lệch toàn cty9 (TARGET==NGUỒN), 75 test xanh. Fix đúng đồng loạt cho mọi màn cộng field này (attendance/add, dashboard, báo cáo phép, cắt phép).
Đang làm dở: (không).
Bước tiếp theo: User verify browser màn attendance/add. Khi di trú công ty mới: fold tự chạy trong runMigration; nếu đã di trú trước Phase 6 thì chạy `php artisan company:fold-used-leave --source=<id> --run=<runId> --year=<năm>`.
Blocked: (không).

## Phase 6b — Audit màn tương tự + an toàn cron recompute (2026-06-20)

> User hỏi: còn màn nào tương tự "NP còn lại" (số dư/lũy kế tính tươi từ bảng giao dịch SKIP) → audit toàn bộ Timesheet/Payroll/Dashboard.

### Kết quả audit (Explore agent rà toàn FE+BE)
- **A1 (NP còn lại — hiển thị + chặn vượt phép `NumberDayLeaveRule`)** + **C1-phép (dashboard widget phép)**: ✅ ĐÃ tự fix bởi fold Phase 6 — cả 3 đều cộng `number_day_leave_outside`.
- **B1 (overtime "Số giờ đã làm thêm trong tháng", `OvertimeAssignmentController::getInfoOverTimeEmployee`)**: nguồn `overtime_assignments` (SKIP), cửa sổ THÁNG → tự lành tháng sau cutover. Nguồn có 100 OT/25 NV tháng 6/2026. **Quyết (user): KHÔNG sửa code, cutover production đầu tháng** → tháng đó nguồn chưa có OT → target=0 đúng.
- **A2 (cron `update:attendance` → `EmployeeAttendanceService::updateData/updateDataAll`)**: recompute `employee_attendances` tươi từ `timesheet_summaries` rỗng → đạp `usable_leave_days`/`remaining_last_year` (cty9 bật `additional_for_unpaid_leave`+`has_time_to_use` → usable về ~0). Fold (`number_day_leave_outside`) thì AN TOÀN (chỉ đọc, không gán).
- C1-khác (dashboard công/giờ OT), B2 (cap tỉ lệ payment): hiển thị/rủi ro thấp, cha cũng SKIP → bỏ qua.

### BE — Guard cron recompute (A2)
- [x] Config `company_migration.leave_recompute_skip` = `[company_id_đích => năm_cutover]` (cty9=>2026). Mỗi lần di trú công ty mới THÊM 1 dòng.
- [x] Helper `EmployeeAttendanceService::shouldSkipMigratedRecompute(companyId, year)` + guard ở `updateDataAll` (continue) và `handleUpdateData` (return) → bỏ qua NV công ty di trú năm <= cutover, giữ snapshot. Năm sau cutover target đủ ts → chạy lại bình thường.
- [x] php -l PASS + 75 unit test xanh.

### Verify
- [x] Chạy thật `php artisan update:attendance` (1215 NV) — KHÔNG lỗi (7.5s). Cty9/2026 md5 BEFORE==AFTER (snapshot giữ nguyên, fold 402.5 còn nguyên); cty1 (không di trú) updated_at mới → recompute vẫn chạy cho công ty thường. Guard chọn lọc đúng.
- [x] Verify BROWSER overtime/add (EG-007): max=100 / đã làm thêm=0 / còn lại=100. EG-007 thực có 8 OT tháng 6 ở nguồn → minh chứng hạn chế đã thống nhất (overtime không di trú, mitigate cutover đầu tháng). Dashboard "số công đi làm=0" = hiển thị thuần (cosmetic, tự lành).
- Lưu ý hạn chế (chấp nhận): năm cutover, usable_leave_days không tự accrue thêm Jul–Dec (đóng băng snapshot June). Đây là đúng tinh thần "di trú snapshot số dư"; hết năm cutover sẽ tự chạy lại đúng.

### Checkpoint — 2026-06-20 (Phase 6b — Audit + guard cron — DONE)
Vừa hoàn thành: Audit toàn bộ màn cùng kiểu "NP còn lại". A1+C1-phép đã tự fix bởi fold. B1 overtime: chấp nhận (cutover đầu tháng, không sửa code). A2 cron: thêm guard config-driven (`leave_recompute_skip`) cho `updateData/updateDataAll/handleUpdateData` → `update:attendance` chạy được an toàn (verify thật: cty9 không đổi, cty thường vẫn recompute, không lỗi). 75 test xanh.
Bước tiếp theo: User verify browser. Mỗi lần di trú công ty mới → thêm `[company_id => năm_cutover]` vào config `leave_recompute_skip`.
Blocked: (không).

## Phase 6c — Audit TOÀN PROJECT (Payroll + Human + Decision + Training) — 2026-06-20

> User yêu cầu: kiểm toàn project, tự đánh giá, tự sửa màn cần thiết. Dùng 2 Explore agent (Opus) rà Payroll/tiền + Human/Decision/Training, đối chiếu DB nguồn.

### Kết luận: KHÔNG cần sửa thêm code (ngoài Phase 6/6b đã làm)
- **Payroll/lương/thuế/BHXH/tạm ứng**: AN TOÀN. Mọi số tiền/số dư tính từ bảng ĐÃ di trú (`employee_salary_histories`, `insurance_configs`) hoặc scope theo `salary_id` kỳ mới (tự chứa, không carry-forward, không opening-balance đọc bảng skip). KHÔNG có mẫu "số dư owned − giao dịch skip" nào ngoài ca phép. Báo cáo income/insurance year đọc owned → đúng. payroll_info/dashboard calcMonth/insurance-register report: chỉ thiếu lịch sử trước cutover (cosmetic, tự lành 2027).
- **Thâm niên (A1 `Helper::getCurrentSeniorityMonths` trừ suspend_labor_contracts+employee_disciplines; A2 màn tăng thâm niên mất mốc increase_seniority_employees)**: 3 bảng này **RỖNG ở nguồn** (đo thực: suspend=0/discipline=0/increase_seniority=0) → thâm niên ETEK GREEN tính từ `enter_date` (di trú) là ĐÚNG. MOOT. KHÔNG sửa.
- **Mã HĐ/phụ lục tuần tự, số khóa học, điểm thi, số lần thi, dashboard đào tạo/quyết định, prefill mã HĐ cũ, badge "sắp hết hạn HĐ"**: transient/by-design (reset theo công ty mới hoặc tự lành khi phát sinh dữ liệu đích). KHÔNG sửa.

### ⚠️ CHECKLIST TIỀN-DI-TRÚ cho công ty TƯƠNG LAI (rủi ro thâm niên — moot với ETEK vì nguồn rỗng)
Trước khi di trú công ty mới, đối soát 3 bảng ở DB nguồn:
- `suspend_labor_contracts`, `employee_disciplines` → nếu CÓ: `Helper::getCurrentSeniorityMonths` sẽ tính DƯ thâm niên (không trừ được tháng tạm hoãn/kỷ luật cũ vì bảng skip). Xử lý: nhập tay điều chỉnh hoặc seed bản ghi còn hiệu lực.
- `increase_seniority_employees` → nếu CÓ: màn Quyết định "Tăng thâm niên" mất mốc xét gần nhất → đề-xuất tăng lại toàn bộ thâm niên (cấp dư nếu duyệt nhầm). Xử lý: nhập tay "ngày xét TN gần nhất" / seed 1 mốc cutover.
- Đây là màn ĐỀ-XUẤT có người duyệt (không tự đạp `employee_salary_histories`) → rủi ro là "cấp dư khi duyệt", không hỏng số dư đã lưu. KHÔNG sửa code shared (theo CLAUDE.md).

### Verify browser (Phase 6) — DONE
- attendance/add (EG-007): NP được sử dụng 9 / đã nghỉ 4 / **còn lại 5** ✅ (khớp API+DB; "đã nghỉ" = fold).
- dashboard widget phép: 4/9 Ngày ✅. overtime/add: max 100 / đã làm 0 / còn lại 100 (EG-007 thực có 8 OT tháng 6 nguồn → minh chứng hạn chế đã thống nhất).

## Phase 6i — Fix màn /rice/personal-registration crash (non-rice user) — 2026-06-20

> User test bằng uyendtt.hr → màn /rice/personal-registration lỗi `Cannot read properties of undefined (reading 'status_regular')` + API 400 `Trying to get property 'id' of non-object`.

### Phân tích
- Root-cause: uyendtt.hr (admin HR) KHÔNG đăng ký ăn cơm → KHÔNG có rice_employee_info → `auth()->riceUser()` NULL. BE `PersonalRegistrationService::index:38` + `checkUserInvitation:103/110` truy cập `riceUser()->id` → 400 → FE registrationData rỗng → crash. **KHÔNG phải lỗi re-link** — bug có sẵn (rice = chỉ NV đăng ký; TPE cty1=338 rice/nhiều NV, cty7=3 → coverage 1 phần là bình thường).
- Re-link Phase 6h ĐÚNG: EG-001 (NV cơm thật) BE trả 200 đủ 7 ngày.

### Fix
- [x] `PersonalRegistrationService::index` guard riceUser null → `$registrations = collect()` (NV không đăng ký vẫn xem menu, không crash). `checkUserInvitation` guard null → return false. php -l PASS.
- [x] Verify API: uyendtt.hr giờ 200 (35 ngày). Browser: uyendtt.hr (non-rice) + EG-001 (rice) đều KHÔNG còn lỗi status_regular.
- [x] Browser EG-001: màn "Quản lý đăng ký cơm" render đúng (lưới 06/2026, nút + đăng ký từ 20/06) → re-link sống.

### Lưu ý
- Đặt mật khẩu tạm `Test@12345` cho EG-001 (vinhnc.cob@etekgreen.com, employee 1889) để test — CHƯA khôi phục.
- 72/122 NV cty9 KHÔNG có rice record (không đăng ký cơm — như TPE). Giờ họ xem menu OK nhưng MUỐN đăng ký thật thì cần tạo rice_employee_info (app tạo khi save NV; di trú insert thẳng nên bỏ qua). Nếu cần enroll toàn bộ → quyết định riêng.

### Bổ sung: ENROLL rice record còn thiếu + guard endpoint
- [x] Chẩn đoán: 72 NV cty9 chưa có rice → **45 thuộc phòng ĐÃ bật cơm (THIẾU THẬT** — app tạo khi save, di trú insert thẳng nên bỏ qua), 28 phòng không-cơm (đúng là không có). uyendtt.hr (phòng HCNS có rice_department) nằm trong 45 thiếu.
- [x] Command `company:enroll-rice --company= --rice-parent= [--dry-run]`: tạo rice_employee_info theo đúng logic app (EmployeeInfo.php:199-235 — chỉ phòng có rice_department + cooperation_type≠Nghiệp vụ(2)), set employee_id + rice_ssn. Chạy thật cty9: **tạo 45** (bỏ 50 đã có + 28 phòng không-cơm). Cty9 giờ 95 rice records.
- [x] Verify uyendtt.hr: rice-user-profile **200** (id=830, rice_ssn=30007), personal-registration **200**, browser hết lỗi.
- [x] Guard thêm `MasterDataService::getRiceUserProfile:86` (rice-user-profile) riceUser null → return null (28 NV phòng không-cơm không 500).

### Checkpoint — 2026-06-20 (Phase 6i — Fix rice + enroll NV thiếu — DONE)
Vừa hoàn thành: (1) Re-link 50 NV đã có rice = ĐÚNG (EG-001 render + đăng ký được). (2) Phát hiện migration THIẾU: 45 NV phòng có cơm chưa được tạo rice record (app tạo qua hook khi save, di trú bỏ qua) → command `company:enroll-rice` bù 45. (3) Guard 3 chỗ BE crash khi riceUser null (PersonalRegistrationService index + checkUserInvitation, MasterDataService getRiceUserProfile). uyendtt.hr + EG-001 + 95 rice records OK.
Bước tiếp theo: restore mật khẩu tạm uyendtt.hr + EG-001. (Quy trình cty sau: relink-rice → enroll-rice).
Blocked: (không).

## Phase 6h — Phân hệ Cơm (Rice): re-link sang tenant TPE — 2026-06-20

> User: phân hệ cơm /rice — gộp các cổng thành viên vào cổng TPE thì xử lý sao.

### Phát hiện kiến trúc (agent rà Modules/Rice)
- Cơm ĐÃ tập trung ở DB TPE: mọi entity rice_* dùng connection `mysql_tpe`. Cổng thành viên có DB HR riêng (`mysql`) nhưng ghi cơm thẳng vào DB TPE. Phân vùng theo `rice_companies.parent_id` (TPE=1, ETEK GREEN=2, POWER=3, ETEK=4 — config common.parent_company_id từ env PARENT_COMPANY_ID).
- → Cơm KHÔNG ở DB nguồn HR → di trú HR không đụng (rice_* ở skip là ĐÚNG).
- GAP: rice data ETEK GREEN (parent=2) trỏ id HR CŨ (company_id=1, employee theo local_hrm_green). Sau gộp HR→company_id=9 (parent=1): findRiceCompany(9) + riceUser() không khớp → NV gộp không truy cập được cơm.

### Xử lý (user chốt: RE-TAG sang tenant TPE)
- [x] Command `company:relink-rice --rice-parent= --new-parent= --run= --new-company= [--dry-run]`: dịch FK HR (company_id/employee_info_id/employee_id/department_id/part_id) CŨ→MỚI qua migration_id_map (DB HR) cho bảng anchored theo rice_company_id; re-tag rice_companies parent 2→1 + company_id→9 IN-PLACE (giữ id rice → lịch sử đăng ký tự link). KHÔNG đụng config chỉ-company_id (settings/menus — trùng TPE).
- [x] Chạy thật ETEK GREEN: rice_company id=2→(parent=1,company_id=9); rice_employee_infos 50 (1 DNS Admin orphan đã xóa + registrations); rice_departments 5; rice_menu_day_companies 4; rice_notifications 907. Dọn orphan.
- [x] php -l PASS.

### Verify
- [x] TPE parent=1 md5 BEFORE==AFTER (data TPE nguyên vẹn) — scope chặt chỉ parent=2/rice_company_id=2.
- [x] 50/50 NV cơm: employee_info_id + employee_id hợp lệ cty9 (findRiceCompany + riceUser resolve). 350 đăng ký giữ link. Mẫu resolve đúng tên (EG-001 Ngô Cao Vinh...).
- [x] **Config tables (user chốt: DÙNG CONFIG TPE) — TỰ ĐỘNG, KHÔNG cần thay đổi data**: phát hiện rice_settings là GLOBAL (26 key, SettingService:33 query theo `column_name` KHÔNG có company_id) + rice_menus/menu_days đều company_id=1 (CENTRAL). Menu thường = global theo ngày (PersonalRegistrationService:98-104: regular + party is_all_company → mọi NV; chỉ party theo-cty-cụ-thể cần rice_menu_day_companies). → ETEK GREEN khi còn cổng riêng VỐN đã dùng chung config trung tâm này (cùng connect mysql_tpe). Company 9 (rice_company tenant TPE) tự thừa hưởng settings + menu như 715 NV TPE. "Flagged config tables" thực chất là config TRUNG TÂM của TPE, KHÔNG phải riêng ETEK GREEN → không có gì để migrate/clean. (3 dòng rice_menu_day_companies = party quá khứ 2025, vô hại, giữ; rice_working_positions 10 được tham chiếu rice_employee_infos.rice_working_position_id → giữ.)
- [ ] Vận hành khi gộp production: gỡ domain cổng thành viên khỏi RICE_REGISTER_DOMAINS; rà USE_COMMON_CATALOG (working position mapping).

### Checkpoint — 2026-06-20 (Phase 6h — Re-link cơm — DONE core)
Vừa hoàn thành: Hiểu kiến trúc cơm (đã tập trung DB TPE, phân vùng parent_id). Command company:relink-rice re-tag ETEK GREEN (parent 2→1, company 1→9) + dịch FK HR qua map. Verify: TPE nguyên vẹn, 50 NV + 350 đăng ký link sống về cty9. Config tables (settings/menus) flag xử lý tay.
Bước tiếp theo: quyết định config tables (dùng TPE hay re-tag tay) + vận hành (RICE_REGISTER_DOMAINS, ssn dải). Tài liệu: audit-phan-he.md mục Cơm.
Blocked: (không).

## Phase 6g — Fix miễn chấm công crash + cascade loại child + AUDIT phân hệ — 2026-06-20

> User: audit toàn bộ thiết lập các phân hệ (cái nào chuyển/per-company, cái nào dùng chung đích). + API /timekeeping-exemptions lỗi "Trying to get property 'department' of non-object".

### Bug miễn chấm công (2 lỗi)
- [x] **Resource bug**: `TimekeepingExemptionResourceListResource.php:30,32,34,36` không guard null employee (dòng 24-29 có guard) → crash khi employeeInfo null. Fix: thêm `($employee && ...)`.
- [x] **Migration data bug**: dòng miễn chấm công của DNS Admin (employee_info 6 = namdangit, bị loại email-đụng) được di trú với employee_id=NULL → orphan. Root-cause: `filterExcludedRows` chỉ loại ở bảng employee_infos/employees, KHÔNG cascade sang con. Xóa orphan cty9 (id=68) + map.
- [x] **Engine fix (general)**: `selectOldIdsNonParent` + helper `personOwnerFkColumns` → loại dòng có cột CHỦ SỞ HỮU (`employee_id`/`employee_info_id` trần, KHÔNG tính lead/deputy/owner/audit) trỏ người bị loại. (Đã thu hẹp: ban đầu quá rộng làm rớt parts vì part_lead_id — sửa chỉ nhận 2 cột owner.) Verify: parts.part_lead_id của DNS Admin chỉ NULL (7 parts vẫn còn), employee_attendances/devices/company_employees 0 orphan.
- [x] php -l + 75 unit test xanh.

### AUDIT toàn phân hệ
- [x] Phân loại: 94 OWNED (per-company, đối chiếu nguồn↔đích KHỚP 100% trừ DNS Admin) / 9 SHARED (địa lý/bank/quyền/majors/areas — dùng của đích) / 185 SKIP (giao dịch + config global không company_id).
- [x] Quy tắc vàng: CÓ company_id = riêng→chuyển; KHÔNG = chung→dùng đích. Verify config-skip (master_settings/print_templates/meeting_types/bom_price_approval_configs) đều không company_id → global → skip đúng.
- [x] Tài liệu: `.plans/di-tru-du-lieu-cong-ty/audit-phan-he.md` (bảng theo 7 phân hệ + 6 gap đã xử lý).

### Checkpoint — 2026-06-20 (Phase 6g — Audit + fix miễn chấm công — DONE)
Vừa hoàn thành: Fix crash màn miễn chấm công (resource null-guard + xóa orphan DNS Admin) + engine cascade loại child theo người bị loại (personOwnerFkColumns, chỉ cột owner). Audit toàn diện: 94 owned khớp 100%, 9 shared dùng đích, 185 skip đúng (giao dịch/global). Tài liệu audit-phan-he.md. 75 test xanh.
Bước tiếp theo: (đề xuất) endpoint /timekeeping-exemptions không scope theo công ty (trả mọi cty) — nếu muốn lọc cty thì sửa controller; không phải lỗi di trú.
Blocked: (không).

## Phase 6f — Chi tiết phân ca (membership + roster tương lai) — 2026-06-20

> User: màn timesheet/timeworking/shift-detail/general phân ca chưa đưa. shift_details (mẫu, 8) đã OWNED nhưng con bị skip → phân ca rỗng + chấm công thiếu roster (TimesheetService đọc shift_detail_employee_dates). User chốt: đưa membership + roster TƯƠNG LAI (bỏ kỳ cũ).

### BE
- [x] Khai owned: `shift_detail_employees` (filter=parent) + `shift_detail_employee_dates` (filter=parent + `date_from_today=date` → chỉ roster ≥ hôm nay). Bỏ khỏi skip. (shift_detail_employee_date_employees không tồn tại nguồn; shift_detail_dates rỗng → giữ skip.)
- [x] Engine: `stepAllocateIds` thêm `$seedChosen` (nạp old_id cha đã di trú từ map run cũ — vì runMigrationForTables không có cha trong tập con) + helper `loadParentOldIdsFromMap`. `selectOldIdsParent` thêm filter `date_from_today` (chỉ ≥ hôm nay). 
- [x] **FIX BUG idempotent guard**: dry-run cũng allocate + cleanupMapForTables → XÓA NHẦM map thật của lần chạy trước. Đổi guard chặn CẢ dry-run khi đã có map (trước chỉ chặn real). (Đã phát sinh + tự repair: xóa 101 dòng shift_detail_employees mồ côi.)
- [x] php -l + 75 unit test xanh.

### Verify
- [x] Chạy thật cty9: shift_detail_employees=101, shift_detail_employee_dates=**25025** (chỉ tương lai, từ 54690 nguồn bỏ ~29k kỳ cũ). fk_null=0.
- [x] DB: roster ngày 2026-06-20→2027-06-16 (≥ hôm nay), 0 FK dangling (employee/working_shift đều thuộc cty9). 89 NV có ca mỗi ngày làm việc (21/06 CN không ca — đúng).
- [x] Guard fix: dry-run trên bảng đã migrate (shift_detail_employees + customers) đều bị CHẶN đúng.
- [x] Browser /shift-detail/general: hiện 72 NV ETEK GREEN + lưới phân ca (ô 01-17/06 trống vì roster chỉ từ 20/06 — đúng thiết kế future-only).

### Checkpoint — 2026-06-20 (Phase 6f — Phân ca — DONE)
Vừa hoàn thành: Đưa membership + roster tương lai phân ca cho cty9 (25126 dòng). Engine extend: seedChosen (cha từ map run cũ) + filter date_from_today. FIX bug guard (dry-run xóa nhầm map thật) + tự repair. Verify DB + browser OK. 75 test xanh.
Bước tiếp theo: Công ty sau tự đưa khi runMigration (2 bảng đã owned). Nếu cần cả lịch sử → bỏ directive date_from_today.
Blocked: (không).

## Phase 6e — Hạ quyền "tổng công ty" → "theo công ty" (chống xem chéo công ty) — 2026-06-20

> User: nguồn 1 công ty nên quyền "tổng công ty" = chính nó; sang đích nhiều công ty thì "tổng công ty" cho NV di trú XEM ĐƯỢC công ty khác đã tồn tại → hạ xuống "theo công ty".

### Phân tích
- Enforcement: `checkPermissionList` (app/Helper/PermissionHelper.php:133-145): `permissions[0]`="tổng công ty" → query KHÔNG lọc (xem mọi cty); `permissions[1]`="theo công ty" → lọc `company_id=current_company_role` (=9). Mỗi feature 4 cấp: tổng cty/công ty/phòng ban/bộ phận.
- Naming KHÔNG đồng nhất: "theo tổng công ty", "- tổng công ty" (gạch nối), vài quyền cũ name "Xem tất cả ..." (display "theo tổng công ty"). → dò twin bằng CHUỖI pattern, ưu tiên display_name. Đo cty9: 94 quyền top-scope distinct, 94/94 có twin "theo công ty".
- Chỉ `role_has_permissions` (employee_has_permissions không có company_id + rỗng cty9). Roles cty9: Super Admin (ETEK GREEN), Admin, Quản lý.

### BE
- [x] `CompanyMigrationService::downgradeGroupScopePermissions(companyId, dryRun)` — dựng twinMap (chuỗi pattern), với mỗi dòng role_has_permissions top-scope của cty: nếu role đã có twin → DELETE dòng top-scope; chưa có → UPDATE permission_id=twin. Idempotent. Báo cáo converted/deleted_dup/granted_unmapped.
- [x] Command `company:downgrade-permissions --company= [--dry-run]`. Tích hợp post-commit trong runMigration (config `downgrade_group_scope_on_migrate=true` mặc định BẬT). php -l + 75 test xanh.

### Verify
- [x] Chạy thật cty9: 108 dòng top-scope → 14 UPDATE + 94 xóa-trùng (role đã có twin). 0 unmapped.
- [x] DB: cty9 còn **0 quyền top-scope** (đạt). Idempotent: chạy lại = 0.
- [x] **End-to-end API**: `/human/customers` cho uyendtt.hr (Super Admin ETEK GREEN) TRƯỚC = 41643 KH (mọi cty) → SAU = **1 KH** (chỉ BVTL cty9). Xác nhận không còn xem chéo công ty.
- [x] **Verify mở rộng nhiều màn scoped** (uyendtt.hr): `/human/employee` (tài khoản) = **122** (TRƯỚC 1198 toàn hệ thống), `/human/employee-infos` (hồ sơ NS) = **123**, đều = đúng cty9. Browser /human/employee: "Tổng số 122", danh sách toàn NV EG-/etekgreen.com (không cty Tân Phát khác). → Giải quyết luôn ghi chú cũ "super-admin thấy 1198 tài khoản" (hóa ra là quyền tổng-công-ty di trú, KHÔNG phải app behavior).

### Checkpoint — 2026-06-20 (Phase 6e — Hạ quyền tổng-công-ty — DONE)
Vừa hoàn thành: Hạ mọi quyền "tổng công ты" của cty9 xuống "theo công ты" (chống NV di trú xem dữ liệu công ty khác ở đích). Method downgradeGroupScopePermissions (dò twin chuỗi pattern, idempotent) + command + tích hợp runMigration post-commit (config bật mặc định). Verify: cty9 0 top-scope còn lại; /human/customers 41643→1. 75 test xanh.
Bước tiếp theo: Công ty sau tự hạ quyền khi runMigration. Nếu công ty cần quyền toàn hệ thống → set config downgrade_group_scope_on_migrate=false.
Blocked: (không).

## Phase 6d — Đưa cụm danh mục Khách hàng / Ngành (sửa bỏ-nhầm "CRM") — 2026-06-20

> User hỏi /human/customers đã đưa qua chưa → CHƯA (bảng customers bị bỏ chung cụm "CRM"). Nhưng customers (màn Human) + customer_scopes/scopes/industries (module Giao việc/Danh mục) còn dùng → bỏ nhầm. User chốt: ĐƯA cả cụm danh mục, giữ skip workflow giao dịch.

### BE
- [x] Khai 6 bảng vào catalog `owned` (config/company_migration.php) với FK directive đầy đủ: customer_scope_groups, customer_scopes, scopes, industries, industry_scopes (pivot, filter=parent), customers (self-ref parent_id + scope FK + geo SHARED + hamlet SET_NULL + SoftDeletes). Bỏ 6 bảng khỏi `skip`.
- [x] `.env` MIGRATE_CRM=true (cờ optionalModuleTables['crm'] đã liệt kê đúng 6 bảng → bật/tắt qua cờ). Công ty sau tự đưa khi runMigration nếu cờ bật.
- [x] `CompanyMigrationService::runMigrationForTables(source, run, onlyTables[], dryRun)` — di trú BỔ SUNG tập con cho công ty ĐÃ di trú, tái dùng migration_id_map run cũ (dịch FK departments/employees/...), idempotent guard (đã có map → chặn), cleanup CHỈ scoped theo tập con (không phá map gốc) + `cleanupMapForTables`. Command `company:migrate-tables`.
- [x] php -l PASS + 75 unit test xanh.

### Verify
- [x] Dry-run + chạy thật cty9 (run etekgreen): 314 dòng (customer_scopes 59 / scopes 19 / industries 117 / industry_scopes 118 / customers 1 / groups 0). fk_null=392 = created_by/updated_by=13 (user hệ thống không di trú — hợp lệ, y main migration). department_id map đúng (4→126, 1→123).
- [x] DB integrity: counts khớp source 100%; customer.department_id thuộc cty9; industry_scopes scope_id dangling=0; id liền mạch.
- [x] Idempotent: chạy lại bị chặn đúng.
- [x] API + Browser /human/customers: "CÔNG TY BẢO VIỆT THĂNG LONG" (BVTL_ETEKGREEN) hiện đúng, geo Hà Nội/Láng Thượng (SHARED map đúng). (Mã suffix _ETEKGREEN do unique-guard tránh đụng code.)
- Lưu ý: màn hiện 41643 KH (super-admin thấy mọi cty — phân quyền sẵn có app, KHÔNG phải lỗi di trú); cty9 thực có đúng 1 KH.

### Checkpoint — 2026-06-20 (Phase 6d — Cụm danh mục KH/Ngành — DONE)
Vừa hoàn thành: Đưa lại cụm customers/customer_scopes/customer_scope_groups/scopes/industries/industry_scopes (bỏ nhầm theo "CRM"). Thêm vào catalog owned + bật MIGRATE_CRM + method runMigrationForTables + command company:migrate-tables (di trú bổ sung cho cty đã di trú, idempotent, cleanup scoped). Chạy thật cty9: 314 dòng, integrity sạch, verify API+browser /human/customers OK. 75 test xanh.
Bước tiếp theo: Công ty sau tự đưa cụm này khi runMigration (MIGRATE_CRM=true). Nếu công ty nào KHÔNG dùng → set MIGRATE_CRM=false trước khi seed.
Blocked: (không).

### Checkpoint — 2026-06-20 (Phase 6c — Audit toàn project — DONE)
Vừa hoàn thành: Audit toàn bộ project (2 agent Opus). Kết luận KHÔNG có lỗi data-correctness dai dẳng nào ngoài phép (đã fix) + cron (đã guard) + overtime (chấp nhận). Payroll an toàn 100%. Thâm niên moot (nguồn rỗng). Ghi checklist tiền-di-trú cho công ty sau. Verify browser PASS.
Bước tiếp theo: (khi sẵn sàng) chạy PRODUCTION. Mỗi công ty mới: thêm config leave_recompute_skip + chạy checklist thâm niên + fold tự chạy trong runMigration.
Blocked: (không).

---

## Checkpoint — 2026-06-18 (engine + fix review)
Vừa hoàn thành: Phase 0-4 code DONE + review đối kháng + FIX. Review tìm 4 Critical → ĐÃ FIX: C4 (bump AUTO_INCREMENT sau commit, không DDL trong transaction), C1 (cột *_id/_by chưa khai → NULL + báo cáo uncovered_fk; đổi KEEP→SET_NULL các FK dangling), C3 (bảng id-less filter=parent lọc theo cha trong query), I4 (JSON id fail→NULL, không giữ id nguồn), I2 (roles CÓ company_id→giữ TARGET). Sửa thêm directive working_position_order→OWNED:working_positions (verify id khớp working_positions). 46 unit test xanh; DRY-RUN lại: uncovered_fk RỖNG, số dòng vẫn đúng (companies=1/employee_infos=123/employees=122), migration_id_map dọn sạch, companies đích=8 (không ghi).

## Checkpoint — 2026-06-20 (CHẠY THẬT LOCAL + VERIFY UI — DONE)
Vừa hoàn thành: User chạy thật trên LOCAL thành công sau khi vòng test-trên-copy fix hết các lỗi INSERT mà dry-run không bắt được (unique guard suffix khi đụng: titles.name 6/competencies 34/priority_levels 4/attachment_types 8/ranks 2/wpg 4/roles tuple 1; check `<>''` image→'-'; NOT NULL nhận NULL: 547 giá trị ép 0/omit; bump bỏ qua bảng id-less). 76 unit test xanh. Verify trực tiếp DB hrm_prod_local: company 9 đếm khớp 100%, integrity 0 lỗi, id liền mạch (max 1717), công ty cũ nguyên vẹn. Verify UI bằng Playwright (Python, FE :3000): login OK (dashboard "Xin chào Ngô Cao Vinh"), JWT current_company=9, ảnh S3 load; admin di trú uyendtt.hr (Super Admin (ETEK GREEN)) thấy đúng 6 Khối ETEK GREEN; NV thường bị chặn màn quản trị (phân quyền đúng). Đã đặt mật khẩu tạm `Test@12345` cho uyendtt.hr@etekgreen.com (theo yêu cầu user — CHƯA khôi phục, để user login).
Đang làm dở: (không) — di trú LOCAL hoàn tất + verify toàn diện.
Bước tiếp theo: (khi user sẵn sàng) chạy PRODUCTION: backup + bật bảo trì + MIGRATION_RUN_ID mới mỗi công ty. Tái dùng cho công ty kế: sửa .env (DB_DATABASE_SOURCE + MIGRATION_RUN_ID + cờ MIGRATE_*).
Lưu ý: super-admin thấy toàn bộ tài khoản mọi công ty ở màn "Danh sách tài khoản" là phân quyền sẵn có của app (KHÔNG phải lỗi di trú); muốn lọc theo công ty thì sửa logic app riêng.
Blocked: (không).

---

## Phase 7 — Chạy lại & đánh giá theo bảng feedback TPE (2026-09-04)

- [x] Đọc bảng feedback TPE (Google Sheet "Bảng xử lý và test dữ liệu gộp cổng", sheet `HRM_Test gộp cổng ETEK, EP, EG`)
- [x] Backup `hrm_prod_6_6` trước khi chạy (1.1G)
- [x] Chạy `company:migrate-full` dry-run + ghi thật cho ETEK GREEN (`local_hrm_green` → company_id mới = 9)
- [x] Verify bằng SQL toàn bộ mục "Chờ sửa" trong bảng feedback
- [x] Viết báo cáo `danh-gia-lai-2026-09-04.md` + bảng nhận xét cột L để dán lên Sheet

### Checkpoint — 2026-09-04 (Phase 7 — test UI thật)
Vừa hoàn thành: Test bằng Playwright với 2 tài khoản (admin EG uyendtt.hr@etekgreen.com — cty 9, admin tổng namdangit — cty 1). Phát hiện 14 mục CÒN LỖI, trong đó nặng nhất: (1) config map sai bảng `working_position_group_id` → OWNED:working_position_groups (phải là rank_groups) làm màn Định biên hiện nhầm nhóm "LÃNH ĐẠO." của TPE; (2) manpower_report lỗi 500 tại DepartmentManpowerService.php:228 do global scope; (3) AttendanceService::approve() không lọc company → admin EG duyệt được 14 đơn của TPE. Xác nhận ĐÃ HẾT LỖI có bằng chứng UI: dòng 58 (quy định làm thêm), 99 (báo cáo phép), 122/123/125 (cơm). Dòng 45 tìm ra nguyên nhân: NV kiêm nhiệm đếm 2 lần, không phải lỗi di trú.
Bước tiếp theo: Sửa 7 việc engine + 4 việc app theo mục 5 của danh-gia-lai-2026-09-04.md; chờ TPE chốt việc gộp đơn/phiếu chờ duyệt (dòng 74-93).
Blocked: (không).

### Checkpoint — 2026-09-04 (Phase 7b — SỬA XONG các lỗi phát hiện)
Vừa hoàn thành: Sửa 15 mục lỗi (7 engine + 8 app), chạy lại di trú 3 lần để kiểm chứng, 75 unit test xanh.
- Engine (config/company_migration.php + CompanyMigrationService): (1) working_position_group_id -> OWNED:rank_groups + sắp lại thứ tự bảng (competency_groups > rank_groups > ranks trước working_positions/department_manpowers) → định biên 29/29 đúng nhóm; (2) normalizeBankName cho danh mục ngân hàng → bank_id NV 2/4 → 3/4; (3) absolutizeAssetPath + config source_asset_base_url → ảnh 124/125 URL đầy đủ; (4) stepFreeCompanyName (đổi tên bản ghi đích trùng, chỉ khi status=0) đặt TRƯỚC resolveCompanyName/detectUniqueGuards → công ty mới lấy tên gốc, bản cũ thành "(cũ)"; (5) labor_contracts filter thêm "OR company_id IS NULL" → 5 loại HĐ; (6) audit_fallback_employee_id → titles 67/67, industries 117/117 có Người tạo; (7) migrationConfig() an toàn ngoài container (fix 3 unit test).
- App (lỗ hổng chỉ lộ sau gộp cổng): AttendanceService::approve lọc company (EG 14 đơn TPE → 0); LocationConnInfo + ConnInfo thêm FilterByCompanyManagerScope (9→5 địa điểm, máy CC chỉ còn 3); CompanyService::getCompanies + helper listManageCompanyIdsForCurrentEmployee (EG 9→1 công ty); SelfNotificationService::index (EG 10→0 thông báo TPE); SalaryTemplateService index+getAllList; DepartmentManpowerService guard quan hệ NULL (500 → 200); CompetencyService::isUsed + RankService::isRankGroupUsed (chặn xoá danh mục đang dùng, message rõ).
- Excel bàn giao: thêm cột M "Hướng sửa & kiểm chứng", cột L cập nhật trạng thái.
Bước tiếp theo: chờ TPE chốt 3 việc — gộp đơn/phiếu chờ duyệt (dòng 74-93), thực đơn cơm cho công ty gộp (dòng 121), có bỏ ràng buộc trùng tên danh mục toàn hệ thống không (31 danh mục còn hậu tố). TPE cần gán quyền công ty mới cho quản trị TPE + cấp quyền cơm cho công ty gộp.
Blocked: (không).

### Checkpoint — 2026-09-05 (bổ sung danh mục dùng chung còn thiếu ở đích)
Vừa hoàn thành: Thêm cơ chế `insert_missing` cho danh mục SHARED (CompanyMigrationService::insertMissingSharedRows + config banks). Trước đây SHARED chỉ map theo khoá tự nhiên, ngân hàng nào chỉ cổng thành viên có (OCB, VIB) thì map ra NULL → NV mất tài khoản ngân hàng. Nay tự chèn vào danh mục đích (bỏ qua dòng đụng unique code) rồi map tiếp; buildSharedMap nhận thêm $dryRun để dry-run không ghi. Kiểm chứng: banks đích 19→21, UI hiện đủ 21 gồm OCB + VIB; tài khoản NV EG 3/4 có ngân hàng (dòng thứ 4 ở nguồn vốn bank_id=0).
Đồng thời TRẢ LẠI filter labor_contracts về 'company_id=1' — chốt dùng chung, chèn thêm chỉ gây 4 cặp trùng tên và 0 bản ghi tham chiếu.
Bước tiếp theo: cân nhắc bật insert_missing cho danh mục dùng chung khác (majors, areas) nếu công ty sau có tình huống tương tự.
Blocked: (không).

### Checkpoint — 2026-09-05 (dòng 21: lọc công ty ở NGUỒN CHUNG của mọi ô lọc)
Vừa hoàn thành: TPE phát hiện màn /timesheet/timesheet_details vẫn xổ đủ công ty dù đã sửa dòng 21. Truy ra: mọi ô lọc trên FE lấy dữ liệu từ store.companies/departments/parts/groups, nạp 1 lần từ API `users/auth/user-profile` (app/Http/Controllers/Api/AuthNewController.php) — trước đây trả TOÀN BỘ không lọc. Đã lọc cả 4 danh sách theo listManageCompanyIdsForCurrentEmployee() + luôn kèm current_company_role. Kiểm chứng UI màn Bảng công chi tiết (EG): công ty 9→1, phòng ban 75→12, bộ phận 57→42, khối 3. TPE không đổi: 5 công ty / 55 phòng ban. 75 test xanh.
Bài học: sửa gate công ty phải truy tới NGUỒN DỮ LIỆU CHUNG (user-profile), không chỉ sửa service của từng màn.
Blocked: (không).

### Checkpoint — 2026-09-05 (CHỐT với TPE: ô lọc giữ nguyên, chặn bằng phân quyền)
Vừa hoàn thành: TPE chốt KHÔNG lọc danh sách đổ vào ô lọc (công ty/phòng ban/bộ phận/khối) — ai có quyền cấp tổng công ty phải chọn được mọi công ty. Đã REVERT phần lọc ở AuthNewController::userProfile (giữ lại chú thích giải thích để sau không sửa nhầm lần nữa). GIỮ fix ở màn Danh mục công ty (CompanyService::getCompanies) vì J21 chốt Dùng riêng.
Cơ chế chặn xem chéo = hạ quyền "theo tổng công ty" -> "theo công ty" khi di trú (EG: 4 quyền). Kiểm chứng: ô lọc EG hiện đủ 6 công ty / 75 phòng ban NHƯNG Bảng công chi tiết chỉ trả 71 nhân sự, 100% company_id=9.
Bước tiếp theo: quét 211 endpoint các phân hệ Assign/Training/Decision/Rice/Payroll tìm chỗ còn trả dữ liệu công ty khác (script đã viết: scratchpad/scan.py + paths.txt).
Blocked: (không).

### Checkpoint — 2026-09-05 (ảnh: đẩy lên S3 thay vì trỏ cổng cũ)
Vừa hoàn thành: TPE yêu cầu không phụ thuộc cổng cũ (sẽ tắt). Thêm bước kéo ảnh lên S3 chung:
- CmcS3Helper::putContents() — đẩy nội dung file (không cần UploadedFile)
- CompanyMigrationService::uploadMigratedAssetsToS3() + rehostAssetValue/rehostOneAsset — duyệt image_columns_keep theo migration_id_map, bỏ qua ảnh đã ở kho chung, hỗ trợ cột JSON mảng ảnh; lấy file ưu tiên MIGRATION_SOURCE_ASSET_DIR rồi tới MIGRATION_SOURCE_ASSET_URL; lỗi thì giữ nguyên + liệt kê
- Gọi post-commit trong runMigration khi MIGRATION_UPLOAD_ASSETS_TO_S3=true + lệnh riêng company:upload-assets --run=<id> [--dir=] [--base-url=] [--dry-run]
Kiểm chứng: 162 ô ảnh EG → 147 đã ở kho chung, 5 có file nguồn đẩy lên S3 OK (tải lại HTTP 200), chạy lần 2 đẩy 0 (idempotent). Đã XOÁ toàn bộ file test khỏi bucket khách (xác nhận HTTP 403). 75 test xanh.
Bước tiếp theo: khi chạy thật, TPE cấp thư mục sao lưu uploads của cổng cũ HOẶC chạy khi cổng cũ còn sống.
Blocked: (không).

### Checkpoint — 2026-09-05 (đưa ĐƠN XIN NGHỈ còn giá trị sang cổng mới)
Vừa hoàn thành: TPE chốt đưa sang đơn đã duyệt có ngày nghỉ tương lai + đơn chờ duyệt.
- Bỏ 'attendances' khỏi skip; thêm vào owned SAU 'employees' (để map created_by), filter mới `pending_or_future:<cột trạng thái>:<cột ngày>:<chờ>:<đã duyệt>`
- FK: employee_id & substituter_id -> OWNED:employee_infos (KHÔNG phải employees — đối chiếu 962/962, 948/948), leave_type_id -> leave_types
- Thêm config cutover_date + option --cutover-date (mặc định ngày chạy lệnh)
Kiểm chứng: dựng 12 đơn giả phủ các nhánh -> ĐÚNG 12/12 (gồm 2 case biên: kết thúc đúng ngày cutover / trước 1 ngày; đơn của người bị loại; người thay thế bị loại). FK sạch 0 lệch công ty. UI: admin EG thấy 15 đơn toàn phòng ban EG. Đã xoá đơn giả khỏi DB nguồn, chạy lại sạch, xoá file ảnh test khỏi S3. 75 test xanh.
Bước tiếp theo: các loại phiếu khác (làm thêm, công tác, tra soát công) dùng cùng cơ chế filter — làm khi TPE xác nhận cần.
Blocked: (không).

### Checkpoint — 2026-09-05 (hướng B: đưa dữ liệu chấm công 2026 sang)
Vừa hoàn thành: TPE chốt hướng B. Đưa 4 bảng chấm công vào owned với mốc từ config timesheet_from_date:
- timesheet_summaries (filter 'parent' + directive mới 'date_from'), timesheets (filter 'company_id=N AND from_date:verify_date', poly_fk job_id cho workshift), timesheet_month_summaries, timesheet_month_summary_detail
- Thêm filter 'from_date:<col>' + directive 'date_from' + config timesheet_from_date + option --timesheet-from
- foldPreCutoverUsedLeave TỰ THU HẸP khoảng bù khi đã gộp chấm công (gộp trọn năm -> bù 0), tránh trừ phép 2 lần
Kiểm chứng đối chiếu nguồn: báo cáo phép khớp TỪNG THÁNG; chấm công chi tiết T3 (phép 72,5 / công 1.357,5) khớp; báo cáo tổng hợp chấm công T3 (2.130 phút, 129 lần muộn, 50,5 ngày nghỉ không lý do) khớp; 4 kỳ công khớp. Chênh lệch duy nhất = dữ liệu của DNS Admin bị loại có chủ đích (410 lần quẹt thẻ + 3 dòng kỳ công). 75 test xanh.
Lưu ý: khối lượng 25.294 -> 60.596 dòng, lệnh chạy lâu hơn.
Blocked: (không).

### Checkpoint — 2026-09-05 (phân hệ cơm: 2 lỗi nghiêm trọng)
Vừa hoàn thành: TPE báo /rice/personal-registration lỗi. Rà lại toàn bộ phân hệ cơm:
1. Entity Rice dùng connection RIÊNG 'mysql_tpe'. Sau gộp, DB cơm PHẢI = DB nhân sự; local user để lệch (hrm_prod_local vs hrm_prod_6_6) -> relink ghi 1 nơi, app đọc nơi khác -> findRiceCompany() trả null -> "Trying to get property 'id' of non-object". Đã thêm GUARD chặn ở CompanyMigrateFull + CompanyRelinkRice (in rõ 2 DB + cách sửa) và sửa .env local (đã backup .env).
2. NGHIÊM TRỌNG: translateCol trong relink giữ NGUYÊN id cũ khi không map được -> 19 hồ sơ cơm EG trỏ nhầm sang nhân sự TPE (id trùng nhau giữa 2 DB). Nay NGẮT LIÊN KẾT (cột nullable -> null, NOT NULL -> 0) + in danh sách để rà. TPE chốt "ngắt liên kết, giữ dòng".
Kiểm chứng: 125 hồ sơ nối đúng, 19 đã ngắt, 0 trỏ nhầm công ty khác, 0 bản ghi công ty khác bị đụng, 7.551 đăng ký giữ nguyên; màn cơm mở OK cả 2 tài khoản. 75 test xanh.
Còn chờ TPE: thực đơn/máy check-in cho công ty thành viên; xử lý 19 hồ sơ cơm mồ côi.
Blocked: (không).

### Checkpoint — 2026-09-07 (UAT chạy thật xong + bổ sung bảng lương/chi trả)
Vừa hoàn thành:
- Merge dong_bo_du_lieu -> tpe, push origin/tpe (4 lần: merge, fix preview bù phép, fix trùng mã ngân hàng, thêm bảng lương/chi trả)
- Fix phát sinh trên UAT: (1) preview dry-run tính bù phép không xét timesheet_from_date -> báo 528 ngày trong khi chạy thật bù 0; (2) insertMissingSharedRows đọc SAI cấu trúc detectUniqueGuards (thiếu khoá 'single') -> không kiểm unique -> lỗi Duplicate entry 'SHB'; kèm chuẩn hoá dấu gạch (– vs -) trong tên ngân hàng
- UAT chạy thật THÀNH CÔNG: 78.061 dòng, bù phép 0, company_id mới = 9, cơm 128 nối/16 ngắt, recode 128 NV, ERP đẩy đủ (16 phòng ban, 66 bộ phận, 128 hồ sơ, 127 tài khoản)
- Thêm chuỗi 5 bảng lương/chi trả (salary, salary_employees, salary_employee_data, payments, payment_employees). salary_employees.employee_id trỏ employee_infos — bẫy thứ 3 cùng kiểu. Chạy bổ sung bằng company:migrate-tables (KHÔNG cần nạp lại DB). UAT: 21 dòng, fk_null=0.
Bước tiếp theo: TPE kiểm trên giao diện UAT; xử lý ảnh bằng company:upload-assets khi có nguồn ảnh.
Blocked: (không).

### Checkpoint — 2026-09-10 (lỗi đăng nhập ERP sau gộp cổng)
Vừa hoàn thành: TPE báo tài khoản ETEK GREEN vào ERP UAT bị "lỗi đỏ, load lại là out". Chẩn đoán qua SSH (hrm.eteksofts.com:2230, erp.eteksofts.com:2231 — user erp_tpe, có sẵn SSH key):
- Loại trừ: tài khoản CÓ bên uat_erp (id 1121), JWT_SECRET 2 bên KHỚP, SSO redirect đúng, đăng nhập HRM OK
- Tái hiện bằng Playwright: vào được lần đầu, navigate lại → bị đá về HRM login
- Nguyên nhân: UserLogIn::checkTokenVersion so token_version trong JWT (HRM cấp) với employees.token_version bên ERP. HRM uyendtt=2 / namdangit=10, ERP đều =1 → lệch → logout
- Gốc: SyncEmployeeToErpJob chỉ chép email/status/password, BỎ SÓT token_version (2 luồng đổi mật khẩu EmployeeService:257 + AuthNewController:103 thì đã có sync). Lỗi có sẵn, không do gộp cổng — TPE cũng dính
- Xử lý: (A) đồng bộ tay 127 tài khoản trên UAT (backup /tmp/tv_erp_backup.csv trên server HRM) → hết văng; (B) sửa gốc: thêm token_version vào SyncEmployeeToErpJob (guard Schema::hasColumn)
- Kiểm chứng local: làm lệch 124 tài khoản → chạy company:sync-erp → 0 lệch. 75 test xanh
Bước tiếp theo: CHƯA COMMIT/PUSH — chờ user duyệt.
Blocked: (không).

### Checkpoint — 2026-09-10 (đồng bộ token_version TOÀN BỘ UAT)
Vừa hoàn thành: rà token_version trên UAT theo email cho TẤT CẢ nhân sự (không chỉ công ty 9).
- Đo trước: HRM 1.220 tài khoản / ERP 1.157, trùng email 1.147 → LỆCH 45 (toàn bộ là @tanphat.com, dạng HRM=2/3 vs ERP=1). Đây là tồn đọng cũ của lỗi SyncEmployeeToErpJob thiếu token_version, không do gộp cổng.
- Backup ERP trước khi sửa: /tmp/tv_erp_backup_all_20260910.csv (1.157 dòng) trên server hrm.eteksofts.com:2230; câu lệnh đã dùng: /tmp/fix_tv.sql (45 UPDATE, chỉ ghi đúng tài khoản lệch).
- Sau khi chạy: CÒN LỆCH = 0. Kiểm mẫu: namdangit=10, chinhnv.ptgd=3, uyendtt.hr=2 (khớp HRM).
- Chênh danh sách còn lại (KHÔNG phải lỗi): 73 tài khoản chỉ có ở HRM (cty 1:48, 4:14, 8:5, 3:4, 2:2 — KHÔNG có công ty 9, tức 124 tài khoản ETEK GREEN đã sang ERP đủ) và 10 tài khoản chỉ có ở ERP. Đều là dữ liệu cũ của Tân Phát, ngoài phạm vi gộp cổng.
- Lưu ý dữ liệu bẩn phát hiện được: HRM có 1 email bắt đầu bằng dấu nháy đơn: 'huongttt.kddau@tanphat.com — nên rà lại.
Bước tiếp theo: bản sửa gốc SyncEmployeeToErpJob.php VẪN CHƯA COMMIT/PUSH — chờ user duyệt.
Blocked: (không).

### Checkpoint — 2026-09-10 (bù dữ liệu công ty + cơ cấu tổ chức sang ERP)
Vừa hoàn thành: TPE phát hiện màn ERP /admin/companies/9/edit trống dữ liệu so với cổng nguồn erp.etekgreen.com.
Rà bằng script so từng cột chung hrm_uat <-> uat_erp cho công ty 9 (/tmp/gap.py trên server HRM UAT).
- companies: company:sync-erp chỉ mirror 12 cột, sót 9 (tax_code, website, fax, logo, header, district_id, apartment_number, deputy_name, deputy_role). Nguy hiểm nhất là logo/header -> bản in ERP mất letterhead.
- module_mappings bên ERP trống hoàn toàn cho công ty 9 (hook created() ghi bảng này nhưng engine di trú INSERT thẳng). Thêm helper mapErp() cho 5 loại, dùng updateOrInsert.
- Cơ cấu tổ chức còn 6 cột HRM CÓ mà ERP trống: departments.position, parts.part_lead_id, employee_infos.academic_level / vacation_start_date_type / created_by / bank_branch.
- deputy_name: HRM lưu bằng deputy_id (FK employee_infos), ERP lưu bằng TÊN -> tra tên. Ra "Ngô Cao Vinh", khớp cổng nguồn.
- KHÔNG chép deputy_role: id ERP trỏ danh mục khác working_positions của HRM (ERP cty 1 = 43 = "Chuyên viên Kinh doanh", sai nghĩa).
- Sửa nhánh ngân hàng của SyncEmployeeInfoToErpJob: có dòng employee_bank_accounts nhưng bank_branch_id NULL thì đừng ghi null đè cột cũ (gặp thật: hồ sơ 1737 Phạm Vũ Bích Liên).
3 commit đã đẩy origin/tpe: 224f46c48, fc58fbc33, bacfe4fbd. Đã pull + chạy company:sync-erp --company=9 trên /var/www/uat/hrm-api.
Kiểm chứng UAT: 20/20 cột companies khớp; mapping 1/16/66/128/127; so từng dòng phòng ban / bộ phận / nhân viên = KHỚP; tài khoản khớp email+status+employee_info_id (chỉ khác employees.id vì ERP tự sinh, khớp qua employee_info_id — đúng thiết kế sẵn có).
NGOÀI PHẠM VI, chờ TPE chốt: (1) điện thoại/email/địa chỉ HRM và ERP nguồn lệch nhau từ trước; (2) ~18 trường cấu hình nghiệp vụ ERP (đơn giá công, hệ số giá, hạn mức công nợ, % hoa hồng/đặt cọc, số ngày quá hạn...) chỉ có ở ERP nguồn; (3) kho hàng ETEK GREEN chưa di trú nên "Kho hàng khuyến mại" để trống.
Bước tiếp theo: TPE kiểm giao diện ERP UAT.
Blocked: (không).

### Checkpoint — 2026-09-10 (rà toàn bộ cột id khi đẩy sang ERP)
Vừa hoàn thành: TPE báo màn ERP /admin/departments trống cột Trưởng phòng. Rà bằng script so tỷ lệ "tra ra được" của công ty 1 (chuẩn) với công ty 9 cho MỌI cột *_id được đẩy sang ERP (/tmp/idaudit.py trên server HRM UAT). Tìm 3 cột hỏng + 1 do chính mình gây ra:
1. departments.department_lead_id & parts.part_lead_id — HRM lưu theo employee_infos.id, ERP hiểu là employees.id (Department::departmentLead(), Part::part_lead() đều belongsTo Employee). Cty1 31/31 và 9/9 tra được, cty9 0/15 và 0/61. Nguy hiểm: dải id chồng nhau là TRỎ NHẦM NGƯỜI im lặng. Đã dịch employee_infos.id -> employees.id của ERP, chạy SAU bước đẩy tài khoản, không tra được thì ghi 0 (không giữ id cũ).
2. departments.group_id trỏ bảng `groups` (Khối) — lệnh chưa từng đẩy sang ERP.department_groups. Thêm bước 2a. Lưu ý `groups` là từ khoá MySQL, phải bọc backtick.
3. employee_infos.created_by — mình từng ghi $model->created_by của HRM sang (cột này bên ERP là id người BÊN ERP) -> 125/128 hồ sơ trỏ id 1913 của HRM. Trả về $by + thêm bước vá dữ liệu đã ghi sai.
4. employees.created_by/updated_by bên ERP để trống -> bù $by.
5 commit đã đẩy origin/tpe (đến 5df93f070), đã pull + chạy lại trên /var/www/uat/hrm-api sau mỗi commit.
Kiểm chứng UAT (so THEO TÊN, không chỉ theo id): công ty 1/1, khối 6/6, phòng ban 16/16 (kèm thứ tự + khối + trưởng phòng), bộ phận 66/66 (kèm trưởng bộ phận), hồ sơ 128/128 (kèm ảnh, học vấn, ngày vào, CCCD), tài khoản 127/127 (kèm token_version) — TẤT CẢ KHỚP. Rà lại cột id: không còn cột nào lệch.
Lỗi có sẵn KHÔNG sửa: ERP có bảng working_positions cục bộ RỖNG (0 dòng) — công ty 1 cũng 0/579; ERP lấy chức danh qua connection 'hrm'.
CÒN TỒN: (1) hrm-client trên UAT chưa pull, thiếu 17 commit gồm e554e0e2f (ẩn nút Sửa dự án TKT) -> UAT đang lệch FE/BE; (2) chưa xem được màn /admin/departments bằng mắt vì tài khoản ETEK GREEN chưa có quyền admin bên ERP UAT.
Bước tiếp theo: TPE tải lại màn ERP kiểm tra.
Blocked: (không).

### Checkpoint — 2026-09-14 (màn Phân quyền chỉ hiện vai trò của công ty đang ở)
Yêu cầu: /timesheet/setting/roles đang liệt kê vai trò của MỌI công ty; chỉ được thấy vai trò của công ty đang ở.
- RoleService::index() — bỏ comment bộ lọc `company_roles.company_id = current_company_role` (code cũ đã comment sẵn 2 chỗ). groupBy('roles.id') lo việc vai trò gán nhiều công ty không bị nhân đôi dòng.
- RoleService::show() — thêm whereExists theo company_roles: chặn xem/sửa vai trò công ty khác bằng URL trực tiếp. delete() và save() đều đi qua show() nên được chặn theo.
- RoleController::delete() — trả 404 khi show() trả null (trước gọi canDelete() trên null -> fatal 500).
- RoleController::store() — save() trả null thì rollback + 404, trước vẫn trả 'sucesss'.
- FE add/_id.vue — bắt lỗi 404 thì toast + chuyển về danh sách, đừng để form trắng.
Test (8005/3005, 4 công ty): cty1 23, cty4 19, cty8 3, cty9 4 vai trò — khớp DB. Nghịch: xem/sửa/xoá vai trò công ty khác đều 404, tên vai trò không bị đổi. Vai trò dùng chung (10/18/19) vẫn hiện ở cả 2 công ty, không trùng dòng. Export theo đúng bộ lọc. Màn 3005 của uyendtt.hr hiện đúng 4 dòng; vào thẳng /roles/add/3 bị đá về danh sách, /roles/add/54 mở bình thường. 84 test xanh.
LƯU Ý: tài khoản có quyền "Quản lý phân quyền" cấp ở CÔNG TY KHÁC với công ty đang ở thì vẫn thấy danh sách rỗng — hành vi CÓ SẴN từ trước (nhánh whereNull), không do thay đổi này. VD huongtt.ksnb: đang ở cty 4, quyền cấp ở cty 8.
Bước tiếp theo: chờ duyệt commit/push.
Blocked: (không).

### Checkpoint — 2026-09-14 (mã năng lực: màn chi tiết hiện sai + không lưu được)
TPE hỏi: /human/competencies/68 hiện "NLQL 1" còn /human/ranks/56 hiện "NLQL 1_ETEKGREEN".
Nguyên nhân 1 — HIỂN THỊ: CompetencyDetail.vue / CompetencyForm.vue hàm listCompetencies() KHÔNG đọc mã đã lưu mà tự sinh `NL${form.code} ${i+1}` từ mã nhóm. Nhóm 68 code=QL -> ra "NLQL 1". Màn ranks đọc DB thật nên ra đúng "NLQL 1_ETEKGREEN" (hậu tố do di trú, vì competencies.code UNIQUE toàn hệ thống).
  -> Sửa (hướng A user chọn): giữ nguyên mã/tên đã lưu khi user KHÔNG đổi mã/tên nhóm (so với originalGroupCode/Name lưu lúc mở màn); đổi mã nhóm thì vẫn sinh lại như cũ. Thêm helper savedCompetency(orderNumber) đọc form.competencies (API đã trả sẵn).
Nguyên nhân 2 — KHÔNG LƯU ĐƯỢC (phát hiện khi test, KHÁC với chẩn đoán ban đầu): 422 "Đã tồn tại trên hệ thống" là do luật validate MÃ NHÓM, không phải mã năng lực. SaveCompetencyRequest dùng `unique:competency_groups,code,{id}` — duy nhất TOÀN HỆ THỐNG, chặt hơn cả DB (competency_groups chỉ UNIQUE trên name, KHÔNG có trên code). Nhóm 68 (cty 9) code QL đụng nhóm 3 (cty 1) code QL -> mở màn bấm Lưu là 422 dù chỉ sửa tỷ lệ tăng lương.
  -> Sửa: khi USE_COMMON_CATALOG=false (đang là false) thì scope unique theo company_id.
Kiểm chứng: màn 68 hiện đúng NLQL 1_ETEKGREEN; gọi đúng payload component sinh ra -> HTTP 200, mã năng lực giữ nguyên hậu tố, danh mục công ty 1 không bị đụng. Luật validate: cty1 đổi nhóm 55 sang mã QL -> CHẶN; cty9 giữ nhóm 68 mã QL -> CHO; cty9 tạo mới mã NV1 (trùng nhóm 63 cùng cty) -> CHẶN; mã mới -> CHO. 100 test xanh. Đã backup + khôi phục nguyên trạng 2 bảng (/tmp/bk_competency.sql), diff = rỗng.
PHÁT HIỆN THÊM, CHƯA SỬA: CompetencyController::store() gán company_id = current_company_role của NGƯỜI LƯU. Người công ty 4 mở nhóm của công ty 1 rồi bấm Lưu là nhóm đó BỊ CHUYỂN sang công ty 4 (gặp thật khi test, đã khôi phục). Cần TPE chốt hướng.
LƯU Ý: namdangit@gmail.com có employee_infos.company_role = 4 -> "công ty đang ở" là 4 chứ không phải 1.
Bước tiếp theo: chờ duyệt commit/push (gồm cả phần màn Phân quyền theo công ty).
Blocked: (không).

### Phase — Mở rộng phạm vi 10 nhóm phiếu từ 01/01/2026 (TPE chốt 2026-09-15)
- [ ] Engine: thêm filter `from_date_or_pending:` (đơn nghỉ — giữ cả đơn chờ duyệt cũ)
- [ ] Engine: thêm filter `from_date_child:` (phiếu giao việc — ngày nằm ở bảng con)
- [ ] Config: đổi `attendances` sang mốc 01/01/2026, bỏ ghi chú "trừ phép 2 lần" đã lỗi thời
- [ ] Config: đưa 12 bảng ra khỏi `skip`, thêm vào OWNED trước `timesheets`
- [ ] Config: mở rộng `timesheets.poly_fk.job_id` cho overtime / jobassignment / business_trip
- [ ] Dry-run + đối chiếu số lượng


---

## Phase — Xử lý sau gộp ETEK GREEN + đúc bài học cho cổng kế tiếp (25/09/2026)

### BE / vận hành
- [x] Vá 50 khoá ngoại liên-database trên 19 bảng (migration `2026_09_25_000001_fix_cross_database_foreign_keys`); dựng lại tay 13 khoá nhóm Lương bị drop-mà-không-add-được
- [x] Sửa engine xử lý khoá ngoại **theo từng bảng** (ADD CONSTRAINT kiểm lại mọi khoá của bảng)
- [x] Đổi mã chấm công trên 2 máy Hikvision của ETEK GREEN: 91 mã mới / 0 mã cũ trên cả 2 máy
- [x] Vá `hikvision:recode` nhận mã có số 0 ở đầu (092 vs 92) + dọn mã cũ còn sót
- [x] Vá `attendance:fetch` tra `employee_code_mappings` khi mã cũ không ra người (lọc theo công ty của máy); lấy bù lượt quẹt 24-25/09
- [x] `DeviceService::store()` tự duyệt mọi thiết bị mới, không chỉ thiết bị đầu tiên
- [x] Bỏ domain cổng đã hạ khỏi `RICE_REGISTER_DOMAINS` ở 3 cổng (tpe/etek/etekpower)
- [x] Hạ cổng etekgreen: 11 dòng cron + 3 supervisor worker (autostart=false)
- [x] Lệnh mới `company:backfill-shift-roster`; bù 17.669 dòng roster phân ca ETEK GREEN từ 01/01/2026
- [x] Cứu + đẩy 2 file của việc department/part lead_id (Cast + migration), CHƯA chạy migration vì thiếu $casts ở 6 model

### Tài liệu
- [x] `prod-runbook.md`: thêm **PHẦN F - Bài học từ ETEK GREEN** (F.0 checklist, F.1-F.13 lỗi đã trả giá, F.14 verify sau cùng) + **F.15 khảo sát riêng etekpower**
- [x] Sửa dòng đầu runbook: DB đích nay là `hrm_erp_gop`, không còn `hrm_production`

### Checkpoint - 25/09/2026
Vừa hoàn thành: đúc toàn bộ lỗi của lần gộp ETEK GREEN vào `prod-runbook.md` PHẦN F, kèm khảo sát etekpower (F.15).
Đang làm dở: không.
Bước tiếp theo: **CHƯA chạy gì cho etekpower** - khi chạy thì theo checklist F.0; trước đó cần chốt (a) có bù roster phân ca kỳ cũ hay không, (b) guard cho migration `convert_lead_ids_to_employee_id` (đã nằm trên `gop_db`, sẽ tự chạy ở lần migrate tới trong khi 6 model chưa khai $casts).
Blocked: 9 file của việc department/part lead_id cần session phụ trách áp lại (tôi đã làm mất khi `reset --hard`).

### Bổ sung 28/09/2026 — mã phòng ban ETEK GREEN
- [x] Lệnh mới `company:prefix-department-code`; gắn tiền tố `EG_` cho 16 mã phòng ban công ty 9 + đồng bộ 16 dòng `rice_departments`
- [x] Ghi **F.16** vào `prod-runbook.md` (đo trùng theo tên/mã, quy ước tiền tố, bẫy DepartmentImport khớp theo mã không lọc công ty)
- Quyết định đã chốt: chỉ đổi MÃ, giữ nguyên TÊN phòng; tiền tố ngắn `EG_` cho khớp `HN_`/`HP_`/`SG_`

### Bổ sung 29/09/2026 — mã quét cơm trên máy check-in cơm
- [x] Phát hiện: `hikvision:recode` chỉ chạy `conn_infos`, máy cơm ở bảng riêng `rice_conn_infos` nên bị bỏ sót (93/112 người GREEN còn mã cũ trên máy)
- [x] `app/Support/RiceCodeMapping` — dịch `old_rice_ssn` → `new_rice_ssn`, yêu cầu khớp duy nhất, KHÔNG lọc theo công ty của máy
- [x] Vá `checkInMachine()` (cơm) + `rice:fetch-checkin`: tra thêm bảng ánh xạ, ghi log thay vì im lặng, thêm guard null (trước đây fatal)
- [x] Lệnh mới `rice:recode`; chạy 2 lượt trên máy cơm: 99/133 mang mã mới, **0 mã cũ** (kể cả dạng có 0 ở đầu)
- [x] Lấy bù `rice:fetch-checkin` 25/09 → 29/09: 25/09 đã ăn 8→11, 29/09 đã ăn 4→10 và "không ăn" 6→0; TPE không bị đụng
- [x] Ghi **F.17** vào `prod-runbook.md` + 1 dòng checklist F.0
- Còn treo: `rice:fetch-checkin` KHÔNG có trong cron (chỉ chạy tay) — cân nhắc thêm vào crontab làm lưới an toàn
- Còn treo: 13 người GREEN không có mặt trên máy cơm (chưa đăng ký khuôn mặt ở máy cơm) — nghiệp vụ tự quyết
- Còn treo: Nguyễn Thành Long (`employees.id` 1315, `ssn` = `rice_ssn` = 103) chưa được đánh lại mã — chờ user xác nhận là nhân sự mới hay bị sót

### Bổ sung 30/09/2026 — mở lại cổng etekgreen để đối chiếu dữ liệu
- [x] Bật `hrm-client-green` (pm2) + `chmod 757` socket (pm2 tạo lại quyền `755` → nginx 502 dù pm2 báo online)
- [x] `php artisan up` cho `/var/www/etekgreen/hrm-api` (đang ở maintenance từ 25/09, secret `chuyen-sang-tpe`)
- [x] Bật lại 11 dòng cron + 3 supervisor worker (`autostart=true`), 3 worker ổn định không còn crash-loop
- [x] Kiểm an toàn trước khi bật: mọi cron của cổng nguồn chỉ ghi `hrm_green`; rice dùng `DB_DATABASE_TPE=hrm_production` (DB cũ); 2 lệnh rice không có HTTP client nên không bắn sang cổng thật
- [x] Ghi phần "MỞ LẠI cổng nguồn" + bẫy quyền socket vào `prod-runbook.md` (F.11)
- Lưu ý: dữ liệu nhập mới trên cổng green KHÔNG chảy sang TPE — chỉ dùng để đọc/đối chiếu, xong nên đóng lại
- [x] 30/09/2026 15:05 — đã KHOÁ LẠI cổng etekgreen sau khi user đối chiếu xong: `artisan down` (giữ nguyên secret `chuyen-sang-tpe`), `pm2 stop hrm-client-green`, ghi chú lại 11 dòng cron, stop 3 worker + `autostart=false`. Diff crontab đúng 22 dòng, 0 dòng của cổng khác bị đụng; 4 cổng còn lại vẫn HTTP 200.

### Bổ sung 03/10/2026 — báo cáo làm thêm giờ chi tiết không hiện khung giờ
- [x] Truy nguyên: `overtime_hours` (khung giờ + hệ số) nằm trong `skip` → công ty 9 có 0 khung giờ → `TimesheetSummaryService` không sinh được `overtime_details`, và cột giờ quy đổi ra 0
- [x] Phân biệt với lần sửa 16/09 (bảng con `overtime_details` bị skip): lần này sai cả những ngày SAU cutover vì `calc:timesheet` chạy mỗi giờ ghi đè quy đổi thành 0
- [x] Catalog: chuyển `overtime_hours` từ `skip` sang `owned` (commit `27f222a83`), di trú 3 khung giờ cho công ty 9
- [x] `calc:company_timesheet 9 2026-09-01 2026-09-30` (7 phút, chỉ công ty 9): quy đổi 0,0 → 1.719,3 h, thiếu chi tiết 155 → 9, giờ làm thêm 958,6 h giữ nguyên; công ty 1 và 4 không đổi
- [x] 9 dòng còn thiếu khớp đúng 12 dòng quy đổi = 0 ở nguồn → đúng nghiệp vụ
- [x] Ghi **F.18** vào `prod-runbook.md` + bổ sung dòng checklist F.0 (tách cấu hình vs giao dịch khi rà `skip`)

---

## Phase — Gộp ETEK POWER vào TPE trên LOCAL (diễn tập) — 11/11/2026 — @cuong61n
> Nguồn: `hrm_power` prod (hrm-db) → local `local_hrm_power`. Đích: `local_hrm_erp` (bản chụp 27/07, đã có ETEK GREEN = cty 9). User chốt dùng DB đích hiện có, không kéo lại hrm_erp_gop 13GB. Toàn bộ file dump/log ở `~/Desktop/dns/backup_db/`.
- [x] 11/11 Clone `hrm_power` (mysqldump qua tunnel, 138MB, ~17 phút) → nạp `local_hrm_power` (88 NV / 88 TK)
- [x] 11/11 Clone DB ERP `etekpower` (ERP prod 192.168.122.101, dump trên server + scp, 3,6MB gz) → nạp `local_erp_power` (1.205 bảng, 167 bảng có dữ liệu)
- [x] 11/11 Backup `local_hrm_erp` trước khi chạy → `local_hrm_erp_truoc_power_20261111.sql.gz` (1,1GB)
- [x] 11/11 Làm mới cơm tenant parent_id=3 theo prod: kéo riêng rice_* của rice_company 3,8 từ `hrm_erp_gop` (cơm của cổng etekpower ghi thẳng vào DB TPE) → stage → thay dòng cũ; 0 đụng id; local 76 → 88 NV, 8.181 lượt đăng ký, +87 ngày thực đơn còn thiếu
- [x] 11/11 `company:migrate-check-schema`: 132 bảng, 0 thiếu bảng, 1 lỗi `nations.country_code` (như green), 4 bảng nguồn có cột thừa
- [x] 11/11 Config: `rice_relink_map` thêm `etekpower => 3`; `leave_recompute_skip` thêm `10 => 2026` (id LOCAL — prod cấp id khác thì sửa)
- [x] 11/11 FIX engine #1 — nguồn có cột đích không có (`companies.company_id/department_id/part_id/hamlet`, `roles.department_id/part_id`, `role_has_permissions.company_id`) → lần chạy thật đầu lỗi 1054 + rollback sạch. `stepInsertTable` chỉ giữ cột có ở bảng đích
- [x] 11/11 Chạy thật `company:migrate-full --source-db=local_hrm_power --source-company=1 --run=etekpower --rice-parent=3 --timesheet-from=2026-01-01 --no-assets` (+ MIGRATION_AUDIT_FALLBACK_EMPLOYEE_ID=13, MIGRATION_SOURCE_ASSET_URL=https://hrm.etekpower.com.vn) → **ETEK POWER = company_id 10**, 45.739 dòng, cơm nối 84/88 (4 = TK TPE trùng email bị loại: namdangit, ptgd, loanbt.ksnb, thaodp.ksnb), recode 84 NV, timesheets 14.499 dòng đổi mã
- [x] 11/11 FIX engine #2 (NẶNG, im lặng) — nguồn còn mô hình quyền CŨ (chưa rbac:convert), đích đã mô hình mã quyền (local + PROD từ 06/11) → 1.395 lượt gán quyền của 17 vai trò RƠI HẾT (vai trò 0 quyền). Thêm `convertLegacyRolePermissions()` (luật PermissionMerger: tên cũ → mã qua permission_aliases, phạm vi lớn nhất, hạ Tổng công ty → Công ty như green, đặt base_name + tên "ETEK POWER_<tên>"), gọi post-commit trong runMigration + in báo cáo ở migrate-full; `downgradeGroupScopePermissions` bỏ qua khi đích mô hình mới. Kết quả: 1.246 lượt tên cũ → 850 lượt mã, 129 lượt hạ về Công ty, chạy lại lần 2 = 0. 7 tên riêng POWER không có trong Catalog và code TPE không kiểm (lương P3 ×4, Quản lý khách hàng, Xem tất cả khách hàng theo công ty/phòng ban) → bỏ, liệt kê báo cáo
- [x] 11/11 Trưởng phòng/bộ phận: catalog vẫn dịch theo employee_infos.id → đổi 15 phòng + 2 bộ phận sang employees.id (luật migration `convert_lead_ids_to_employee_id`, chỉ công ty 10) — kiểm theo tên: đúng người
- [x] 11/11 `company:prefix-department-code --company=10 --prefix=EP_`: 16 mã đổi + 16 rice_departments; còn 2 phòng KD2 (id 151), KD3 (id 152) chưa gắn vì nguồn có sẵn phòng CÙNG mã chiếm EP_KD2/EP_KD3 trước. Cả 4 phòng đều đã ngừng hoạt động, 0 NV đang làm → **user chốt 11/11: để nguyên**
- [x] 11/11 `company:backfill-shift-roster --run=etekpower --from=2026-01-01`: +12.174 dòng → phân ca 01/01–31/12 (14.630/14.918 nguồn, phần chênh của 4 TK bị loại)
- [x] 11/11 Verify SQL (F.14/F.18): 0 khoá ngoại ra ngoài DB; ghi thử devices + salary_employees OK (rollback); mã NV = mã CC = mã cơm 84/84; timesheets 14.499 dòng 0 mã lạc; khung giờ OT 4, thiếu chi tiết 0; timesheet_summaries 9.959/10.208
- [x] 11/11 Verify API bằng TK thật (đặt tạm Test@123 cho longtv@ + hienlt@etekpower.vn trên LOCAL, mật khẩu gốc lưu `pw_goc_power.tsv`): login 200 đúng cty 10, 128/283 mã quyền, phạm vi chặn ở Công ty; employee-infos total 84, departments 18 (không xem chéo), rice-user-profile mã mới, timesheet_month_summaries / personal-registration 200
- Lưu ý dữ liệu nguồn: Trần Xuân Hiển enter_date 1970-01-01 → mã mới 107011165 (YY=70)
- [x] 11/11 Phần ERP etekpower: **user chốt (a)** — chỉ giữ bản clone `local_erp_power` để đối chiếu, KHÔNG chuyển dữ liệu ERP (giống lần green)
- [x] 11/11 Unit test `CompanyMigrationServiceTest`: 75 test xanh sau 2 fix engine. Ghi F.19 vào `prod-runbook.md`. CHƯA commit (chờ user)
- [x] 11/11 Test kỹ lượt 1 (đối chiếu nguồn ↔ đích): bảng công 01–11/2026 của 84 NV khớp tuyệt đối (công, phép, OT, quy đổi, phút muộn); phép 2026 khớp 62/62; không bảng nào mất dòng khi chèn. Phát hiện các gap dưới → phải chạy lại cả lượt
- [x] 11/11 FIX engine #3 (lỗi có từ trước, lần green cũng dính mà không lộ) — lọc "theo bảng cha" coi cả `created_by/updated_by` là khoá cha + bỏ cả dòng khi tham chiếu treo → mất **bảng lương 11/2024 (28 dòng, do TK namdangit bị loại tạo)** và **25/43 dòng lịch sử công tác** (trỏ vị trí đã xoá ở nguồn). Sửa `selectOldIdsParent`: bỏ cột audit khỏi xét cha; tham chiếu treo chỉ bỏ qua (để NULL ô đó) khi dòng đã khớp cột định danh người, bảng cấu hình vẫn lọc chặt (lần sửa đầu nới hết thì kéo rác định biên/ca máy chấm công → tinh lại)
- [x] 11/11 Gap catalog, **user chốt 11/11 đưa sang**: `bank_branches` (18/18 TK lương mất chi nhánh — thêm strategy SHARED `name_parent` khớp theo ngân hàng đã map + tên, chi nhánh thiếu thì chèn bổ sung, dịch bank_id/province_id), `customer_contacts` + `customer_deputies` (20 + 20 dòng của 23 KH đã sang), `customer_scope_group_members` (179, pivot 2 bảng owned) — lọc theo cha, thêm vào cờ CRM
- [x] 11/11 6 quyết định Quy chế chung 2026 (001–006/2026/QĐQCC) + quy định bảo hiểm theo vị trí: **user chốt 11/11 KHÔNG chuyển** (giữ như green — phân hệ Quyết định skip)
- [x] 11/11 FIX engine #4 — công ty mới không có dòng `configs` (migration 2026_09_24 chỉ nhân bản cho cty có sẵn) → màn Quy chế abort 500 "configs công ty 10 không tồn tại". Lộ ra nhờ test `ConfigPerCompanyMigrationTest`. Thêm `ensureCompanyConfigRow()` post-commit: nhân bản dòng cty 1 + contract_rows, idempotent; in báo cáo ở migrate-full
- Ghi nhận, không xử lý: 294 KH company_id NULL (bản sao ERP) không sang theo lựa chọn (a) → 18 phiếu giao việc 2026 trống ô KH; 111 bảng có dữ liệu chưa khai — đã phân loại, phần lớn là con của phân hệ green đã skip (họp, dự án/BOM/báo giá, đào tạo, nhiệm vụ, biểu mẫu) + log/thông báo
- [x] 11/11 Khôi phục `local_hrm_erp` từ backup (7 phút) → gộp lại cơm (88 NV, 8.181 lượt) → chạy lại `company:migrate-full` → cty 10, **46.550 dòng** (+811: lương +27 dòng / +540 dữ liệu lương, lịch sử công tác 18→43, liên hệ KH 20, đại diện 20, nhóm lĩnh vực 179); quyền 850 lượt mã; configs dòng 10 + 1 contract_row. Hậu kỳ: lead 15 phòng + 2 bộ phận, EP_ 16 mã (KD2/KD3 để nguyên), backfill phân ca +12.174, mật khẩu test longtv@/hienlt@
- [x] 11/11 Đối chiếu sau chạy lại: chi nhánh NH 18/18 đúng ngân hàng (khớp 3, chèn 12 chi nhánh); liên hệ/đại diện 20/20 trỏ đúng KH cty 10; nhóm lĩnh vực 179/179; lịch sử công tác 43/43; lương 146/149 — 3 dòng còn lại thuộc NV id 6 đã bị xoá hẳn ở nguồn (bỏ đúng). Test `CompanyMigration|ConfigPerCompany` 78 xanh
- [x] 11/11 Test API/UI bằng TK POWER (longtv@ không Admin, hienlt@ Admin): danh sách công ty chỉ cty 10; máy chấm công chỉ 2 máy POWER; vai trò 17 (đều `ETEK POWER_`), gán vai trò 84 NV, không lộ cty khác; màn Hồ sơ nhân viên (Playwright) hiện đúng NV POWER, mã CC mới, ảnh đại diện. Mã `admin.phan_quyen.view` chỉ Super Admin có — giống mọi cty khác. Danh mục KH hiện 43.498 KH bản ERP chung là thiết kế gop_db, không phải lỗi di trú

- [x] 11/11 Đặt mật khẩu test `Test@123` (LOCAL) cho thêm dinhbt@ (Trưởng phòng), hiepnh@ (NV kinh doanh), habao@ (NV không vai trò) — hash gốc lưu `pw_goc_power.tsv`; uyendtt.hr@etekgreen.com cũng đặt Test@123 để so (hash gốc trong backup local_hrm_erp)
- [x] 11/11 Duyệt đơn chéo công ty: 8 danh sách chờ duyệt (đơn nghỉ, tra soát, muộn/sớm, giao việc, làm thêm ×2, YC làm thêm, công tác) của Admin/BGĐ/TP POWER — 0 đơn công ty khác. Gửi duyệt thẳng đơn TPE id 12997 (duyệt cấp 1 + NSHC) bằng 3 TK POWER → 403/400, đơn không đổi. Chiều thuận: Admin NSHC POWER duyệt đơn 13547 (NV POWER) → thành công, thông báo đến đúng NV POWER
- [x] 11/11 Lỗi 500 Báo cáo thu nhập tháng (cty 10): 5 dòng lịch sử lương nguồn POWER nhập `other_allowances` dạng `10.000.000` (cột varchar) → PHP cộng chuỗi lỗi. Dữ liệu sẵn ở nguồn, không do gộp. Đã chuẩn hoá 5 dòng trên LOCAL (bỏ dấu chấm) → báo cáo chạy. Prod: thêm vào runbook F.19 bước chuẩn hoá sau gộp
- [x] 11/11 Quét Playwright (headless, scratchpad/crawl.py) 118/120 màn menu Nhân sự/Chấm công/Lương/Cơm/Quản trị bằng Admin POWER hienlt@: 0 màn trả dữ liệu công ty khác (trừ nguồn đổ ô lọc user-profile/getEmployeesForFilter — đúng chốt TPE 05/09; danh sách công ty cơm dùng chung giống green; cấu hình "công ty áp hạn chế làm thêm" dùng chung, lưu đã khoá phạm vi, route DELETE vốn hỏng 500 — lỗi có sẵn). 2 lỗi 500: Báo cáo thu nhập tháng (đã xử lý dữ liệu ở trên) + **Phiếu giao việc (timesheet/job-assignment) "Undefined array key 0"**
- [x] 11/11 FIX engine #5 — Phiếu giao việc 500: 18 phiếu POWER mất HẾT dòng chi tiết vì chi tiết trỏ KH bản sao ERP (không chuyển theo lựa chọn a) và lọc "theo bảng cha" coi KH là cha → bỏ cả dòng (trước đó báo nhầm là "chỉ trống ô KH"). Thêm khai báo catalog `nullable_refs` (cột tham chiếu phụ: không chuyển thì để trống, giữ dòng), áp `job_assignment_note_details.customer_id`
- [x] 11/11 Dò toàn bộ 53 bảng lọc theo cha tìm dòng "khớp cha chính nhưng bị chặn bởi khoá phụ" (scratchpad/partial.php): chỉ còn job_assignment_note_details (18, đã sửa) + industry_scopes 62. Các chênh khác do cha bị lọc theo ngày / 4 TK trùng email bị loại / khoá cha treo (rác) — đúng chủ ý
- [x] 11/11 FIX engine #6 — 13 lĩnh vực đang dùng của POWER ghi `scopes.company_id=0` → lọc `company_id=1` bỏ sót, mất 62 liên kết nhóm ngành↔lĩnh vực. Thêm kiểu lọc `company_id=1 OR company_id=0`, áp cho `scopes`. Quét các bảng lọc theo công ty khác: reward_conditions/reward_modes cty 0/NULL là danh mục hệ thống đích đã có sẵn → bỏ qua đúng. 78 test xanh
- [x] 11/11 Đặt mật khẩu Test@123 cho dungpt@etekpower.vn (Admin, 289 mã) để user test cùng
- [x] 11/11 Commit + push `develop` hrm-api (88200a93d — 6 fix engine/catalog di trú)
- [x] 11/11 Merge `develop` vào nhánh cổng hrm-crm `gop_db-xuat-hang-cha-con` (API eccc57de3 — +99 commit, không xung đột; client f5c1cc4e6 — +8 commit), push
- [x] 11/11 Backup `hrm_crm` trước khi làm: `hrm-db:~/backup/hrm_crm_truoc_power_20261111.sql.gz` (1,4GB, dump trọn); `.env.bak_truoc_power_20261111`
- [x] 11/11 Build cổng hrm-crm (server hrm-dev, /var/www/hrm_crm): script `~/build_hrm_crm.sh` kéo `rbac` bằng pull.rebase=true → rebase 445 commit, vướng conflict → đã `rebase --abort` (repo về đúng eccc57de3); build bằng bản sao tạm `/tmp/build_hrm_crm_power.sh` (kéo đúng nhánh cổng, `--no-rebase`), KHÔNG sửa script gốc. 6 migration OK, catalog-sync OK, FE build + restart OK. `config:cache` lỗi do closure trong `config/ckfinder.php` (có từ trước, site chạy không cache config)
- [x] 11/11 Cơm POWER trên hrm_crm cũ (96 NV/7.956 lượt) → thay bằng bản prod hrm_erp_gop (bảng tạm trong phiên, không tạo DB phụ): 88 NV / 8.182 lượt. Lần 1 lỗi trùng khoá ở 42 lịch sử mồ côi (rollback sạch) → kiểm 19 bảng: mọi id trùng đều là dòng POWER cũ/mồ côi, 0 dòng công ty khác → xoá theo id trước khi chèn
- [x] 11/11 `.env` hrm_crm: DB_DATABASE_SOURCE hrm_green → hrm_power (tài khoản hrm_external_remote, giống green). Dry-run 46.645 dòng → chạy thật: **ETEK POWER = company_id 10 trên hrm_crm**, quyền 850 lượt mã, configs dòng 10, cơm nối 84, recode 84 NV (seq từ 11193), timesheets 14.500. Hậu kỳ: lead 15 phòng + 2 bộ phận, phụ cấp 5 dòng, EP_ 16 mã, phân ca +12.174
- [x] 11/11 Verify hrm_crm: mã thống nhất 84/84, chi nhánh NH 18/18, liên hệ/đại diện KH 20/20, lĩnh vực 35, nhóm ngành↔lĩnh vực 423/423, phiếu giao việc mất chi tiết 0, lương 146, lịch sử công tác 43. API bằng dungpt@ (Admin): công ty 1, NV 84, máy CC 2, vai trò 17, Phiếu giao việc 200, Báo cáo thu nhập tháng 200, duyệt đơn TPE 14410 → 403. Playwright 6 màn chính trên cổng: 0 lỗi
- [x] 11/11 Mật khẩu test `Test@123` trên hrm_crm cho dungpt@, hienlt@, longtv@, dinhbt@, hiepnh@, habao@etekpower.vn
- [x] 16/11 Giải thích 42 vs 38 NV đang làm: 4 hồ sơ POWER trùng email TK TPE (namdangit, ptgd@, loanbt.ksnb@, thaodp.ksnb@tanphat.com) bị engine loại — đúng luật như green
- [x] 16/11 Rà phạm vi quyền POWER trên hrm_crm: 17 vai trò cty 10 có 0 dòng phạm vi Tổng công ty (đã hạ về Công ty lúc chuyển: 188 dòng Công ty, 83 Phòng ban, 580 không phạm vi); 36 NV POWER chỉ gắn vai trò cty 10. Nhưng `companies.allow_group_scope` cty 10 vẫn = 1 → admin vẫn cấp lại được Tổng công ty. Đã tắt (=0) qua `GroupScopeCompanyService::update` (có ghi lịch sử catalog_histories). Kiểm: thử nâng 1 quyền của "ETEK POWER_Admin" lên Tổng công ty → bị chặn "Công ty chưa được cấp phạm vi Tổng công ty" (chạy trong transaction, rollback). Ghi chú: cty 9 GREEN vẫn còn 332 dòng phạm vi Tổng công ty + allow_group_scope=1 (chờ user quyết). Prod: thêm bước tắt allow_group_scope cho công ty mới vào runbook F.19
- [x] 16/11 Rà mã chấm công/cơm POWER sau đổi mã: mã thống nhất POWER 9 số (`10`+năm+STT, vd 1001/50001 → 102011194) vì thứ tự công ty = 10 (TPE/green 8 số). Cột DB (ssn varchar, rice_ssn int, timekeeping_code int) chứa đủ, code không giả định độ dài 8. Máy cơm (Hikvision 14.248.82.176:4382) + máy khuôn mặt TPE (Hikvision, employeeNo dạng chuỗi) nhận được 9 số — chưa có mã 9 số nào chạy trên máy thật nên phải thử 1 người (`--only-ssn`) trước. Prod etekpower: 2 máy ZKTeco của POWER "Lỗi kết nối", lượt máy cuối 30/11/2025; từ 10/2026 POWER chấm công qua app (2.158 lượt GPS / 42 NV) → không cần đổi mã máy chấm công POWER. Người POWER chưa có khuôn mặt trên máy chấm công TPE: muốn dùng thì phải chép khuôn mặt (vd từ máy cơm) — `hikvision:recode` chỉ đổi mã trên cùng máy
- [x] 16/11 (user đồng ý) Thử 1 người trên MÁY CƠM THẬT 14.248.82.176:4382 (chạy từ hrm-dev, cấu hình máy trùng prod): Trương Văn Long 50001 → 102011194 bằng đúng `HikvisionSyncService::recodeEmployee` (giữ mã cũ). Kết quả: máy nhận mã 9 số, tạo user + chép khuôn mặt OK (62.295B, đọc lại khớp). Đã XOÁ mã mới ngay sau đó để prod (còn dùng 50001) không mất suất; mã cũ + khuôn mặt còn nguyên. Chưa thử quẹt thật bằng mã 9 số
- [x] 16/11 (user đồng ý) Thử MÁY CHẤM CÔNG KHUÔN MẶT TPE #30 "MCC Tầng 2 - Thang máy" (14.248.82.176:4375, cấu hình trùng prod): máy chưa có Trương Văn Long (cả 50001 lẫn mã mới). Lấy khuôn mặt từ máy cơm (50001) → tạo user 102011194 trên máy #30 + đẩy ảnh → đọc lại khớp 62.295B ⇒ máy CC nhận mã 9 số + chép khuôn mặt từ máy cơm được, NV không phải đăng ký lại. Đã xoá user thử, máy về như cũ. Muốn POWER chấm máy TPE: cần lệnh chép hàng loạt (nguồn máy cơm → các máy CC TPE, theo mã mới) — chưa có, chờ user quyết
- [x] 16/11 Tester báo "Báo cáo tổng hợp đi giao việc/công tác chưa lấy đủ từ đầu năm" (hrm-crm vs hrm.etekpower.com.vn). Đối soát: năm 2026 nguồn = đích từng trạng thái (phiếu công tác 94, đã duyệt 84; phiếu giao việc 361, đã duyệt 350). API hrm-crm bằng dungpt@ lọc 01/01–31/12/2026 trả 434 = 84 + 350 (khớp); tháng 11 cả 2 bên 9. Code báo cáo 2 cổng giống nhau, mặc định chỉ lọc THÁNG HIỆN TẠI ⇒ không thiếu dữ liệu; nghi tester để mặc định tháng này hoặc dùng TK khác phạm vi — chờ tester gửi TK + khoảng ngày. Lưu ý: phiếu giao việc trước 2026 (883 phiếu) không chuyển theo chốt mốc 01/01/2026

## Phase — GỘP ETEK POWER LÊN PROD (16/11/2026 tối) — @cuong61n

- [x] 16/11 19:25 Đóng cổng hrm.etekpower.com.vn: `artisan down`, `pm2 stop hrm-client-power`, 10 dòng cron đánh dấu `#POWERDOWN#` (bản lưu `~/crontab.bak_power_20261116_1925`), 3 supervisor stop + `autostart=false` (bản lưu `*.conf.bak_20261116_1925`)
- [x] 16/11 Backup `hrm_erp_gop` → hrm-prod `~/backup/hrm_erp_gop_truoc_power_20261116.sql.gz` (1,59GB, "Dump completed 19:29")
- [x] 16/11 Kiểm trước: code prod gop_db đã có 88200a93d; `company:migrate-check-schema` (1 lỗi nations.country_code — danh mục dùng chung, khớp theo tên; như hrm-crm); dry-run 47.018 dòng
- [x] 16/11 Tạm dừng 15 cron TPE (`#TPEPAUSE#`) + 7 supervisor TPE trong lúc chạy
- [x] 16/11 19:38 Chạy thật `company:migrate-full --source-db=hrm_power --source-company=1 --run=etekpower --rice-parent=3 --timesheet-from=2026-01-01 --asset-dir=/var/www/etekpower/hrm-api/public --no-erp --confirm` (nguồn qua biến môi trường `DB_DATABASE_SOURCE=hrm_power`, không sửa .env) → **ETEK POWER = company_id 10 trên PROD**. 47.018 dòng; quyền 17 vai trò → 852 lượt mã (130 hạ về Công ty, 7 tên cũ không có mã: lương P3 + 3 quyền KH cũ); configs dòng 10; ảnh 88 ô (1 file nguồn mất: logo-686.jpg); cơm relink 89 NV / 18 phòng, 4 ngắt liên kết (4 TK trùng email), 7.422 thông báo cơm cũ ngắt liên kết người; recode 85 NV (seq 11212→), timesheets 14.726 dòng đổi mã; ERP tự bỏ qua (DB chung). Log `~/backup/power_run/run.log`
- [x] 16/11 Hậu kỳ: trưởng phòng 15 + bộ phận 2 (đổi employee_infos.id → employees.id, kiểm min info 1790 > max emp 1439); phụ cấp 0 dòng (nguồn đã sạch, 144/144 là số); `prefix-department-code EP_` 16 mã (KD2/KD3 để nguyên như chốt); backfill phân ca +12.368 (14.645 dòng 01/01–31/12); `allow_group_scope` cty 10 = 0 (qua service, có lịch sử), 0 quyền Tổng công ty; leave_recompute_skip 10 đã có sẵn trong config
- [x] 16/11 Máy cơm 14.248.82.176:4382: `rice:recode --company=10` thử 1 người → 76 người (75 OK) → lượt 2 `--delete-old` (75 xoá mã cũ, trong đó 28 mã cũ 8 số 125xxxxx/126xxxxx — đã kiểm 0 người khác dùng). Lỗi 1: **Nguyễn Ngọc Phong (50004) chưa đăng ký khuôn mặt trên máy** (có sẵn từ trước)
- [x] 16/11 Bật lại cron (15) + supervisor TPE; gỡ `http://hrm.etekpower.com.vn` khỏi `RICE_REGISTER_DOMAINS` của tpe + etek (.env bản lưu `.env.bak_power_20261116`), restart 2 worker rice_notifications
- [x] 16/11 Verify prod: khoá ngoại ra ngoài 0; ghi thử devices + salary_employees rồi rollback OK; mã thống nhất lệch 0; BT 94 / phiếu giao việc 359 / chấm công 14.726; vai trò 17; log 0 lỗi. API bằng token dungpt@ (admin POWER): danh sách NV 85 (39 đang làm, nguồn 89/43 − 4 TK trùng email; gồm 2 NV mới vào sau 11/11), chỉ phòng POWER, 0 NV công ty khác; báo cáo đi giao việc/công tác cả năm 434 (khớp cổng cũ)
- [x] 16/11 (user yêu cầu) Chép 39 NV POWER đang làm lên 6 máy chấm công khuôn mặt TPE (#24 Tầng 2 thoát hiểm, #30/#31/#32 MCC tầng 2–3, #33 Liên Ninh, #34 bảo vệ): ảnh lấy từ máy cơm theo mã mới (39/39 có ảnh), tạo user mang mã thống nhất + đẩy ảnh + đọc lại kiểm → 6 × 39 = 234 thêm, 0 lỗi (script tinker tạm, log `~/backup/power_run/cc_copy.log`). NV đã nghỉ không đưa lên. Đã kiểm code: `attendance:fetch` / `checkInMachine` tra người theo ssn toàn hệ thống, company_id lấy theo NV ⇒ lượt quẹt ghi đúng công ty 10
- [x] 16/11 20:21 (user yêu cầu) MỞ LẠI WEB etekpower cũ để xem, CHẶN APP: (1) `.env` cổng cũ `DB_DATABASE_TPE` hrm_erp_gop → **hrm_power** (trước đó phân hệ Cơm + EmployeeInfoService:942 của cổng cũ ghi THẲNG vào DB TPE thật; hrm_production của green đã bị xoá nên không dùng được; bảng cơm ở hrm_power rỗng ⇒ màn Cơm cổng cũ hiện trống, không lỗi), bản lưu `.env.bak_20261116_power_web`; (2) nginx `sites-enabled/hrm.etekpower.com.vn` khối `/api/`: User-Agent `^(ios|android) - ` ⇒ 403 JSON "ETEK POWER đã chuyển sang hệ thống TPE…" (bản lưu `.bak_20261116_power_web`), `nginx -t` + reload; (3) `artisan up`, `pm2 start hrm-client-power`, chmod 757 socket. Cron (10) + 3 supervisor VẪN TẮT. Kiểm: web /login 200, API từ trình duyệt chạy (422 validate), API với UA app → 403 cả http/https. Lưu ý: dữ liệu nhập mới trên web cũ KHÔNG sang TPE
- [x] 16/11 (user yêu cầu) TẠM BỎ DUYỆT THIẾT BỊ CHẤM CÔNG cho NV POWER đăng ký app TPE dùng ngay: 36/39 NV POWER đang làm đã có thiết bị được duyệt chuyển từ cổng cũ ⇒ đăng ký trên app TPE (mã thiết bị khác) là thiết bị thứ 2 ⇒ kẹt "Gửi duyệt". Thêm cờ `timesheet.device_auto_approve` (env `DEVICE_AUTO_APPROVE`, mặc định false) ở `Modules/Timesheet/Config/config.php`; `DeviceService::store()` tự duyệt khi `$count == 0 || cờ bật`. Commit **ef1b44f1c** push gop_db (làm trong worktree tạm, không đụng thay đổi dở của phiên khác), deploy `~/build_tpe.sh` (FE không đổi, không build). `.env` tpe thêm `DEVICE_AUTO_APPROVE=true` (bản lưu `.env.bak_device_20261116`) — áp cho MỌI NV TPE. Kiểm prod (transaction + rollback): NV POWER Trần Thị Thương Chọn có 1 thiết bị đã duyệt → đăng ký mới status 2, thiết bị cũ → 4 hết hạn
- [x] 17/11 (user hỏi kèm ảnh màn /admin/employee-roles của Lưu Thu Hiền) "POWER có phân quyền được cho NV TPE không?" → KHÔNG. Kiểm prod bằng chính TK hienlt@etekpower.vn (chỉ GET): Hiền có vai trò ETEK POWER_Admin (cty 10, quyền `admin.phan_quyen.manage`); danh sách Vai trò nhân viên trả 85 NV đều công ty chính ETEKPOWER; popup Phân quyền hàng loạt `bulk/options` chỉ trả cty 10 (9 phòng EP_*, 51 chức danh + 32 chức vụ của cty 10, 18 vai trò đều company_id=10); vai trò "Admin (TPE dùng)" là vai trò mang từ cổng POWER cũ sang (cty 10, 0 người giữ), không phải vai trò TPE. Ô "NV bổ sung" trong ảnh tìm "huyền" ra 2 NV POWER (EP_KTKT/EP_PKTTV, mã 9 số 10…) ⇒ đúng phạm vi
- [x] 17/11 (user hỏi) "Phải sửa gì để POWER phân quyền được cho người công ty khác?" → KHÔNG cần sửa code. Đọc `EmployeeRoleService` (index/save): danh sách Vai trò nhân viên của công ty C lấy NV có dòng `company_employees(E, C)`; ô "Công ty làm việc" chỉ sửa được khi C là công ty CHÍNH của E. Quy trình: Admin TPE (cty 1) vào Vai trò nhân viên → Sửa NV TPE → thêm ETEK POWER vào Công ty làm việc → NV đó hiện ở danh sách POWER dạng Kiêm nhiệm → Admin POWER cấp vai trò POWER; NV chuyển công ty sang ETEK POWER trên header để dùng. Prod hiện 0 NV TPE kiêm nhiệm POWER (85/85 là NV chính POWER)
- [x] 17/11 Tester (chị Huyền) hiểu "Admin POWER tự chọn NV TPE để cấp quyền" — trái thiết kế đã chốt 25/10 (`.plans/gop-db/quan-ly-vai-tro-quyen/design.md` mục 5.2: chỉ quản trị viên công ty CHÍNH thêm công ty làm việc, công ty kiêm nhiệm không tự kéo người). User chọn giữ code hiện tại, hỏi cách làm → hướng dẫn: Admin TPE: Quản trị › Vai trò nhân viên › Sửa NV → khối "Công ty làm việc" bấm Thêm → chọn ETEK POWER → Lưu (FE `EmployeeRoleCompanies.vue`, BE `EmployeeRoleSaveRequest` chặn 403 nếu không phải công ty chính); sau đó Admin POWER cấp vai trò (Sửa hoặc Phân quyền hàng loạt › NV bổ sung)
- [x] 17/11 (user hỏi) "Green có người phân quyền được cho NV TPE?" → kiểm prod (chỉ đọc): đúng là có, nhưng VẪN theo đúng cơ chế 2 bước. 15 NV công ty chính TPE đang có green trong Công ty làm việc (7 từ đợt gộp green, 8 thêm sau: Nguyễn Thị Lệ 06/11, Ngô Thị Lý 13/11, 6 CTV.01–06 16/11). `employee_permission_history` cho thấy dòng thêm công ty ghi ở cty 1 do người TPE làm (vd Lệ: Đào Thị Thúy thêm 06/11 22:37 → Đỗ Thị Tố Uyên (green) cấp EG_Super Admin 07/11; CTV.01–06: Lệ thêm 16/11 13:35). 6 người có Quản lý phân quyền ở green = 3 người green (Hương, Uyên, Linh) + 3 người TPE (Thúy, Huyền, Lệ) — 3 người TPE này đồng thời là Super Admin ở TPE (cty 1) nên tự làm được cả 2 bước. Không có lỗ hổng: green không tự kéo được NV TPE chưa được TPE thêm
- [ ] **TẮT LẠI** `DEVICE_AUTO_APPROVE` (đổi false trong `/var/www/tpe/hrm-api/.env`) khi NV POWER đăng ký xong — chờ user báo
- [ ] Còn lại: NV POWER chuyển sang app/web TPE (app ETEK POWER nay bị chặn 403; F.12); Phong đăng ký khuôn mặt máy cơm (đã nghỉ — bỏ qua nếu không quay lại); NV POWER vào làm sau này phải đăng ký khuôn mặt trên máy TPE như NV TPE; 7 quyền cũ không có mã (lương P3, KH) cấp lại ở /admin/roles nếu cần; rà 7.422 thông báo cơm mồ côi (vô hại)

## Phase — Danh mục Loại hình / Lĩnh vực KH bị nhân đôi trên cổng chính sau gộp POWER (26/11/2026) — @cuong61n

Chị Huyền báo (26/11): màn Tạo mới dự án TKT (cổng chính), ô "Loại hình hoạt động khách hàng" mỗi giá trị hiện 2 lần.

- [x] 26/11 Điều tra (chỉ đọc prod `hrm_erp_gop`): FE `CustomerBlock.vue` → `assign/customer-scope-groups/getAll` → `CustomerScopeGroupService::getAll` KHÔNG lọc công ty, trả toàn bảng. Bảng `customer_scope_groups` có 46 dòng = 23 (cty 1, id 1–23) + 23 bản sao y hệt tên + MÃ (cty 10 ETEK POWER, id 24–46, created_by 0); `customer_scopes` 147 (cty 1) + 146 (cty 10, id 148–293); pivot `customer_scope_group_members` +179 dòng. `migration_id_map run_id=etekpower` ghi đúng 23 + 146 + 179 dòng này ⇒ **do lần gộp POWER 16/11** chèn (Phase 6d `MIGRATE_CRM`, config `company_migration.php` coi 2 bảng là OWNED theo cty, nhưng code màn hình dùng chúng như danh mục CHUNG). Nguồn hrm_power có sẵn bản sao danh mục TPE (cùng mã, cùng created_at 29/06) nên chép sang thành trùng. Lần gộp green không bị (bảng chỉ có cty 1 và 10)
- [x] 26/11 Hậu quả đã phát sinh: từ 17/11 người TPE chọn nhầm bản POWER khi tạo/sửa KH — `customer_activity_types` 16 dòng, `customer_business_fields` 30 dòng (16 KH, nhóm 28/37/43/45, lĩnh vực 157/182/241…). `prospective_projects`, `solutions`, `customers.customer_scope_group_id/customer_scope_id`, `application_customer_scopes` = 0 tham chiếu bản POWER. 23 KH POWER (id 233324–233346) không gắn loại hình/lĩnh vực nào
- [x] 26/11 User báo không chỉ Loại hình — rà toàn bộ bảng run `etekpower` chèn (migration_id_map) đối chiếu danh mục phân hệ Dự án/Giao việc. Bị trùng do API getAll KHÔNG lọc công ty: **Loại hình hoạt động KH** `customer_scope_groups` 23/23 trùng cả tên lẫn mã · **Lĩnh vực kinh doanh KH** `customer_scopes` 146/146 trùng · **Nhóm giải pháp (nhóm ngành)** `industries` 401/401 trùng tên (id 530–930, 2 dòng khác mã) + pivot `industry_scopes` 423 · **Lĩnh vực** `hrm_scopes` 35 dòng cty 10, 25 trùng tên TPE (10 tên riêng của POWER). KHÔNG trùng vì service đã lọc theo công ty: `priority_levels` (Mức ưu tiên, 5 dòng cty 10), `attachment_types` (8 dòng cty 10, lọc status + FE truyền company). Tham chiếu từ dữ liệu TPE vào bản POWER: industries 0 (dự án/giải pháp/yêu cầu GP/ứng dụng/snapshot form), hrm_scopes 0, chỉ có 46 dòng pivot KH đã ghi ở trên
- [x] 26/11 User chốt: xoá bộ cty 10, dữ liệu chọn nhầm trỏ về bản TPE đang tồn tại. Kiểm trước: quét toàn DB 34 cột `customer_scope_group_id / customer_scope_id / industry_id / scope_id` → chỉ 2 bảng pivot KH + 2 pivot danh mục trỏ bản POWER; map theo `code` phủ 100% ở cả 4 bảng (hrm_scopes 35/35 — 10 dòng tưởng riêng POWER thực ra khớp dòng TPE có company_id=0); không FK ràng buộc; 4 dòng pivot KH va unique (KH đã có sẵn bản TPE) → xoá thay vì update
- [x] 26/11 Sao lưu hrm-prod `~/backup/power_catalog_dup_20261126/catalogs_before.sql.gz` (8 bảng). Chạy 1 transaction trên `hrm_erp_gop`: xoá 3 `customer_activity_types` + 1 `customer_business_fields` va unique; trỏ lại 13 dòng activity_types + 29 dòng business_fields (cả scope lẫn group) về id TPE; xoá 179 `customer_scope_group_members`, 423 `industry_scopes`, 23 `customer_scope_groups`, 146 `customer_scopes`, 401 `industries`, 35 `hrm_scopes` (company_id=10). Sau sửa: groups 23 / scopes 147 / industries 412 / hrm_scopes 47 (cty 1+0), members 181, industry_scopes 455 — đúng bằng số TPE trước gộp; 0 dòng mồ côi; soát KH 233369 + 39921 đã về đúng mã LHHDKH.0014/0022
- [x] 26/11 Chống tái diễn (code local, nhánh gop_db-main, CHƯA push): `config/company_migration.php` — 4 danh mục chuyển khối OWNED → SHARED strategy `tuple` theo `code` (scopes qua alias hrm_scopes), 2 pivot vào `skip`, FK `customers.customer_scope_id/_group_id` → `SHARED:…:tuple`; `CompanyMigrationService::optionalModuleTables()['crm']` chỉ còn customers + contacts/deputies. `php -l` OK, `phpunit tests/Unit/CompanyMigrationServiceTest.php` 75/75 xanh. `migration_id_map` run etekpower vẫn còn dòng của 6 bảng này (không xoá — chỉ là sổ ghi, id đích đã không còn)
- [x] 26/11 (user bảo đẩy) Commit `285da7c26` push `gop_db` (merge `04eccfcbe`), deploy prod `~/build_tpe.sh` trên hrm-prod: API lên `04eccfcbe`, FE không đổi nên bỏ qua build. Chờ chị Huyền kiểm lại màn Tạo dự án TKT

## Phase — Đưa mã ETEK POWER về 8 số trên PROD (20/11/2026) — @cuong61n

User báo mã 9 số (10YYsssss) nhiều máy chấm công không nhận, muốn về 8 số. Kiểm: độ dài mã chỉ do `companies.branch_order` (mã = branch_order + YY + seq 5 số), KHÔNG do id công ty. User chốt (20/11): giữ id 10, POWER lấy branch_order 7 (công ty 7 "ETEK GREEN (cũ)" đã ngừng, không ai dùng mã 8 số đầu 7); công ty 7 giữ nguyên, chỉ khoá 3 tài khoản; làm ngay trong giờ.

- [x] 20/11 Sao lưu các bảng bị đổi → `~/backup/power_8so/*.sql` trên hrm-prod (companies, employee_infos/employees cty 7+10, rice_employee_infos, timesheets cty 10, employee_code_mappings cty 10). Dry-run: 85 mã mới 72011213…77011212, 0 trùng mã/ssn/rice_ssn
- [x] 20/11 ~09:25 (chạy attendance:fetch trước để không sót lượt quẹt) DB (1 transaction): cty 7 branch_order → NULL, cty 10 → 7; 85 NV: employee_infos.code/ssn, employees.rice_ssn, rice_employee_infos.code/rice_ssn = '7' + bỏ '10' đầu (giữ năm + seq); timesheets.employee_info_id cty 10 (15.033 dòng); employee_code_mappings: new_* về 8 số + thêm 85 dòng 9 số → 8 số (để attendance:fetch / cơm dịch lượt quẹt còn mang mã 9 số)
- [x] 20/11 Máy: đổi mã 9 → 8 số (giữ khuôn mặt, xoá mã cũ) trên 6 máy khuôn mặt TPE (#24,30,31,32,33,34) + máy cơm; lấy bù lượt quẹt
- [x] 20/11 Khoá 3 tài khoản công ty 7 (NV.00451 Ngô Cao Vinh, NV.00464 Nguyễn Thị Thu Hương, NV.00498 Nguyễn Thị Hằng)
- [x] 20/11 Kiểm: mã 8 số khớp ở mọi bảng, NV mới POWER sinh mã 8 số, quẹt thử ra đúng người

  - Kết quả DB: employee_infos 85, employees.rice_ssn 85, rice_employee_infos 85, timesheets 15.033 (0 dòng mồ côi sau đổi), employee_code_mappings sửa 85 + thêm 85 (9 số → 8 số). Còn 0 mã 9 số. API đăng nhập hienlt trả mã 72611292
  - Kết quả máy: 6 máy khuôn mặt mỗi máy 39/39 NV đang làm, 0 lỗi (46 người còn lại không có trên máy). Máy cơm: lượt 1 (script m8.php) treo ~20 phút ở Phạm Mộng Long → dừng, chạy lại riêng máy cơm (rice8.php): 75 mã mới, 0 mã cũ, 10 người không có trên máy (đều đã nghỉ, status 0). `rice:fetch-checkin` bù 09:20→10:20
  - Khoá tài khoản cty 7 bằng `EmployeeService::changeStatus` (auth = DNS Admin id 13 nên lịch sử ghi người khoá DNS Admin)
  - Chưa làm / báo user: máy riêng POWER #38/#39 (ZK, không nối TPE) không đẩy được mã — phải khai tay trên máy; cty 8 DTTDETEK branch_order NULL nên NV mới vẫn sinh mã 9 số 10YY… (lỗi có sẵn, chờ user quyết)
  - Bài học: `pkill -f <mẫu>` trong `ssh '…'` giết luôn phiên ssh vì dòng lệnh bash -c chứa mẫu (dính 2 lần) — dùng `pgrep` lấy PID rồi `kill`

## Phase — Issue #49 (HRM /assign/issues?open_issue=49): NV POWER mới vẫn 0 phép sau khi sửa ngày tính phép — @cuong61n

> Báo từ Nguyễn Thị Thu Huyền 25/11: NV Phạm Huyền Trang (ETEK POWER, employee_info 1864, vào 16/09/2026); HCNS sửa `vacation_start_date` = 16/09 lúc 20/11 11:18 nhưng phép vẫn 0.

### Điều tra (26/11/2026) — kiểm trên DB prod `hrm_erp_gop` + code prod gop_db
- [x] 26/11 Nguyên nhân: guard `shouldSkipMigratedRecompute()` (config `company_migration.leave_recompute_skip` 9⇒2026, 10⇒2026, lên prod 17/11 09:35 commit 88200a93d) làm cron `update:attendance` 12:00 BỎ QUA toàn bộ NV cty 9 + 10 cho năm 2026 → `employee_attendances` cty 10 đứng ở 16/11 12:00 (cron cổng cũ chạy lần cuối), cty 1–8 vẫn cập nhật 25/11 12:00. Sửa ngày tính phép không có tác dụng vì không còn lần tính lại nào.
- [x] 26/11 Trước 20/11 `vacation_start_date` NULL → `getEnterDate()` trả null → `calcUsableLeaveDays` `break` ngay → 0 phép, 12 cột tháng NULL (khớp bản ghi 2907).
- [x] 26/11 Số đúng nếu được tính: cty 10 quy định ngưỡng `additional_for_unpaid_leave_greater = 10` công/tháng; công thực 09/2026 = 12, 10/2026 = 24, 11/2026 (tới 26/11) = 17 → **3 ngày phép**, còn 3 (chưa nghỉ).
- [x] 26/11 Phạm vi rộng hơn 1 người: cty 10 còn 1866, 1867, 1870, 1872, 1873, 1874 (vào 09–11/2026) đều 0; cty 9 (ETEK GREEN) NV vào từ 08/2026 (1744–1764) đều 0 hoặc CHƯA có bản ghi phép (guard `continue` trước cả `create`). Mọi NV mới của 2 công ty di trú không tích phép tới hết 2026.
- [x] 26/11 Vì sao không bỏ hẳn guard cho cty 10: `timesheet_summaries` 2026 của cty 10 ĐÃ di trú đủ (`--timesheet-from=2026-01-01`, 44 NV/tháng) nhưng 2025 = 0 dòng, trong khi `employee_attendances` 2025 có 55 bản ghi → `calcRemainingLastYear` sẽ tính "phép dùng năm trước = 0" và đạp sai `remaining_last_year` của NV cũ (vd Trương Văn Long đang 10.0).
- [ ] Đề xuất (chờ user chốt): guard chỉ bỏ qua NV có `vacation_start_date` (hoặc `enter_date`) TRƯỚC mốc dữ liệu công đã có ở DB đích (cty 10: 01/01/2026; cty 9: ngày cutover 06/2026) — NV vào sau mốc đó không có snapshot cần giữ, tính lại hoàn toàn chính xác. Cách khai: `leave_recompute_skip => [10 => ['year' => 2026, 'data_from' => '2026-01-01'], ...]`, giữ tương thích dạng cũ `10 => 2026`. Sau deploy chạy tay `php artisan update:attendance` trên prod để bù cho NV mới ngay (không chờ 12:00).
- [x] 26/11 Đối chiếu thêm trên prod (SQL, không ghi): cả cty 9 lẫn cty 10 đều ĐÃ có `timesheet_summaries` 2026 đủ 11 tháng trong DB gộp; chỉ 2025 = 0 dòng. Snapshot cty 9 đứng từ 24/09 (9 tháng cộng phép) trong khi công thực tới nay ra 11 tháng → 54/54 NV cũ GREEN đang THIẾU 2 tháng phép vì guard; cty 10: 24/27 khớp, 3 lệch do snapshot cổng cũ dừng 16/11. ⇒ Guard "bỏ qua cả NV" làm hại cả NV cũ, không chỉ NV mới.
- [x] 26/11 Hướng chốt (user 26/11: "vẫn nên để tính lại vì số liệu hay thay đổi"): bỏ cơ chế bỏ qua NV; `leave_recompute_skip` đổi nghĩa thành "năm mà công năm trước KHÔNG có ở DB đích" → chỉ GIỮ `remaining_last_year` của bản ghi hiện có thay cho `calcRemainingLastYear()`, mọi thứ khác (12 tháng, usable, remaining, thâm niên) tính lại bình thường; NV chưa có bản ghi thì tạo + tính như thường. Áp cho cả `updateDataAll` lẫn `handleUpdateData`. Config giữ nguyên, không cần `data_from`.
- [x] 26/11 CODE (hrm-api nhánh gop_db, worktree `gop_db-main`, CHƯA commit): `Modules/Timesheet/Services/EmployeeAttendanceService.php` — đổi `shouldSkipMigratedRecompute()` → `shouldKeepMigratedRemainingLastYear()`; `updateDataAll` bỏ `continue`, `handleUpdateData` bỏ `return`; chỗ tính `remaining_last_year` ở cả 2 hàm: công ty di trú + năm <= cutover + đã có bản ghi năm nay → lấy `remaining_last_year` đang có, ngược lại tính như cũ. `config/company_migration.php` chỉ đổi chú thích (giá trị 9⇒2026, 10⇒2026 giữ nguyên). php -l OK, `CompanyMigrationServiceTest` 75/75 xanh.
- [x] 26/11 TEST THẬT trên DB PROD `hrm_erp_gop` (script mô phỏng cron `updateDataAll` qua tunnel, trong 1 transaction rồi ROLLBACK, kiểm số dòng trước/sau = 2920 khớp, bản ghi 1864 sau rollback vẫn 0):
  - Cty 9 (74 NV + 25 NV cty 1 đối chứng, 462s): 65 NV đổi, **remaining_last_year đổi: 0**, cột tháng giảm: 0, usable giảm: 0 — toàn bộ chỉ `october/november NULL→1` (+2 phép, đúng 2 tháng bị đứng từ 24/09); `remaining_leave_days` giảm ở vài NV là do đã nghỉ phép T10 (soát 1622: 6 ngày T10, 1692: 7 ngày T10 trong `timesheet_summaries`). 5 bản ghi tạo mới cho NV chưa có (1750/1753/1762 phép từ 01/12 → 0 đúng; 1760/1764 chưa nhập ngày tính phép → 0).
  - Cty 1 đối chứng: 1/25 đổi (remaining 9.5→8.5 = nghỉ phép mới phát sinh sau cron 25/11) → công ty thường không bị ảnh hưởng.
  - Cty 10 (40 NV, 118s): 32/40 KHÔNG đổi (code mới tái tạo đúng số của cổng cũ), 8 đổi: **remaining_last_year đổi: 0**, tháng giảm 0; 1817 +1 thâm niên (đủ 5 năm 05/11), 1799/1841 november 0→1, 4 NV remaining ±1 do phép mới; **1864 Phạm Huyền Trang: usable 0→4, remaining 0→4, sep/oct/nov = 1/1/1** (3 tháng đủ ≥10 công + 1 ứng phép theo quy định cty 10 `allow_to_advance_leave_max=2`, tháng 11 còn 1 tháng ứng).
  - Phát hiện kèm (báo user, không phải lỗi code): 11 NV mới của cty 9/10 **chưa nhập `vacation_start_date`** (1745, 1747, 1749, 1760, 1764 · 1866, 1867, 1870, 1872, 1873, 1874, 1880) → code dừng ngay (`enter_date` null), phép = 0 cho tới khi HCNS nhập ngày — giống đúng trường hợp 1864 trước 20/11.
- [x] 26/11 (user duyệt "đẩy code lên prod TPE") Commit `c8b7c1867` push `origin/gop_db`; deploy prod `~/build_tpe.sh` 11:19 (BE fast-forward, Nothing to migrate, route:cache OK, catalog-sync 0 đổi, worker restart; FE không đổi → bỏ qua build). Chạy tay `php artisan update:attendance` 11:20 (62s, "Cập nhật thành công").
- [x] 26/11 Kiểm sau deploy trên DB prod: **1864 = usable 4 / còn 4, T9–T11 = 1/1/1, tồn năm trước 0** (khớp mô phỏng). Cty 9: 70/74 bản ghi cập nhật, 68 có T10+T11; cty 10: 9/40 cập nhật (8 đổi + 1 tạo mới), 32 có T10+T11 (phần còn lại là NV chưa nhập ngày tính phép). Đối chứng NV cũ: 1619 (16/16.0/15), 1622 (18.5/6.5/4.5), 1790 (16/10.0/12), 1817 (17, +1 thâm niên) — remaining_last_year giữ nguyên đúng như mô phỏng.
- [ ] Còn lại (user/HCNS): đóng issue #49; HCNS nhập `vacation_start_date` cho 12 NV mới cty 9/10 (1745, 1747, 1749, 1760, 1764, 1866, 1867, 1870, 1872, 1873, 1874, 1880) — cron 12:00 hôm sau tự cộng phép.

### Checkpoint — 26/11/2026 11:25 — Issue #49 đã sửa gốc + deploy prod
Vừa hoàn thành: đổi guard di trú từ "bỏ qua NV" → "giữ remaining_last_year", mô phỏng trên DB prod (rollback), deploy prod TPE, chạy bù `update:attendance`, kiểm DB khớp mô phỏng.
Đang làm dở: không.
Bước tiếp theo: user đóng issue #49 trên HRM; nhắc HCNS nhập ngày tính phép cho 12 NV mới.
Blocked: (không).

- [x] 26/11 Phương án tạm sửa tay bản ghi 2907: KHÔNG dùng (đã sửa gốc).

## Phase — Gộp ETEK (hrm.etek.com.vn) vào TPE — THỬ TRÊN hrm-crm trước (26/11/2026) — @cuong61n

User yêu cầu 26/11: đẩy dữ liệu cổng ETEK (`hrm_etek`, "Công ty CP Giải pháp Tự động hóa ETEK", 693 hồ sơ / 417 đang làm, 13 máy chấm công riêng) vào TPE, thử trên hrm-crm trước; mã NV/chấm công/cơm 8 số với **số chi nhánh 6** (công ty 6 UPSERVICE không dùng nữa). Cơm ETEK = rice tenant parent 4 (562 NV, ghi thẳng DB TPE).

- [x] 26/11 Code (worktree `worktrees/etek-branch-order`, nhánh `fix/recode-branch-order` từ origin/gop_db, CHƯA commit): `--branch-order=` cho `company:recode-unified` + `company:migrate-full` (chặn nếu số đã có công ty khác giữ, kiểm sớm trước khi ghi). Chạy trên hrm-crm từ bản code tạm `hrm-dev:/home/erp_tpe/etek_mig` (nhánh cổng ff lên origin/gop_db + patch, vendor copy), KHÔNG sửa `/var/www/hrm_crm`, không push
- [x] 26/11 Sao lưu hrm_crm → `hrm-db:~/backup/hrm_crm_truoc_etek_20261126.sql.gz` (1,05GB, Dump completed 14:20)
- [x] 26/11 Config: `rice_relink_map` etek => 4 (leave_recompute_skip thêm sau khi biết id — hrm_crm sẽ là 11)
- [x] 26/11 Cơm ETEK trên hrm_crm KHÔNG làm mới (cũ ~1 tháng: 557 NV/77.932 đăng ký vs prod 562/82.136) — đủ để thử bước relink; prod dùng dữ liệu thật
- [x] 26/11 hrm_crm: công ty 6 UPSERVICE branch_order 6 → NULL
- [x] 26/11 check-schema: 134 bảng, 0 thiếu, 1 lỗi nations.country_code (như POWER), 5 cảnh báo cột thừa
- [x] 26/11 FIX engine #7 — dry-run lần 1 chạy 45 phút chưa qua bước HR: `stepInsertTable` đọc bảng có id bằng `chunk(500)` trên `whereIntegerInRaw('id', <toàn bộ old_id>)` ⇒ mỗi lô gửi lại cả danh sách (ETEK timesheets 2026 = 614.337 dòng ≈ 6MB SQL/lô) + OFFSET ⇒ O(n²), đập vào MySQL prod. Đã dừng (kill PID), đổi sang đọc theo lô 500 id đã sắp. Dry-run lần 2: 866.913 dòng, ~10 phút
- [x] 26/11 Chạy thật lần 1 → LỖI 1136 ở `company_roles`, rollback sạch (companies vẫn 10, migration_id_map run etek 0). Gốc: 3 dòng company_roles trỏ vai trò 11/12/13 đã xoá ở nguồn → role_id dịch NULL → coerceNullToNotNull bỏ cột (DB default 1 = vai trò TPE!) → lô lệch cột
- [x] 26/11 FIX engine #8 — bảng có id: cột OWNED NOT NULL trỏ bản ghi đã xoá ở nguồn (nguồn ≠ 0) ⇒ bỏ dòng (`rowHasDanglingNotNullOwnedFk`); FIX #9 — chèn gom theo bộ cột (chống 1136)
- [x] 26/11 Dry-run lần 3: 866.944 dòng (+31 chấm công mới phát sinh so với lần 2) → chạy thật `--branch-order=6`: **ETEK = company_id 11 trên hrm_crm**, HR 866.967 dòng, quyền 7 vai trò / 634 → 377 lượt gán mã (7 tên quyền thiếu trong danh mục: lương P3 ×4, khách hàng ×3), configs dòng 11. Cơm: nối 557 NV + 23 phòng, rice_companies 4 → parent 1 / company 11. Recode 692 NV `6YYsssss` (seq từ 11277), timesheets đổi mã 614.374 dòng
- [x] 26/11 Bước enroll cơm LỖI 1062 trùng `rice_ssn 12508930` (các bước khác vẫn chạy xong). Gốc: 4 bản ghi cơm nguồn trỏ `employee_info_id` hồ sơ cũ đã xoá (6/536/571/630) ⇒ relink ngắt liên kết ⇒ recode không đổi mã cơm của họ, enroll lại tạo bản thứ 2 cho cùng người. Sửa tay: #1626 Nguyễn Đức Bình, #1739 Nguyễn Hữu Điệp gắn lại hồ sơ theo `employee_id` + mã mới; #1585 Vũ Ngọc Sơn là bản cũ trùng (người đã có #2021) và #637 Admin DNS01 để nguyên ngắt liên kết. Chạy lại `company:enroll-rice --company=11 --rice-parent=1`: +137 bản ghi; 12 NV chưa có tài khoản → điền `rice_ssn = ssn`. Prod: engine nên gắn lại theo `employee_id` khi `employee_info_id` không dịch được (chưa sửa code)
- [x] 26/11 Kiểm mã: 692/692 mã khớp `^6[0-9]{7}$`, code = ssn = rice_ssn (0 lệch), UPS (cty 6) branch_order NULL, ETEK branch_order 6. Chấm công: 614.386 dòng, chỉ 12 dòng mã 1325 không khớp người nào (nguồn cũng không có người mã đó — để nguyên)
- [x] 26/11 Hậu kỳ: trưởng phòng 21 + bộ phận 51 đổi employee_infos.id → employees.id (dải id chồng nhau 5109 < 5351 nên kiểm trước: 21/21, 51/51 trỏ đúng hồ sơ cty 11; sau đổi khớp tên 21/21, 51/51); tiền tố mã phòng KHÔNG cần (0/24 mã trùng công ty khác; nội bộ ETEK có sẵn 2 cặp trùng P00, P37 từ nguồn); phụ cấp 0 dòng sai (415/415 là số); backfill phân ca `--from=2026-01-01 --to=2026-12-31` +93.438 dòng (102.935 nguồn, 9.497 đã có); allow_group_scope cty 11 = 0 qua `GroupScopeCompanyService` (có lịch sử), vai trò cty 11 không có quyền phạm vi Tổng công ty
- [x] 26/11 Config `leave_recompute_skip` thêm `11 => 2026` (worktree, chưa commit)
- [x] 26/11 API bằng TK ETEK ha.lt@etek.com.vn (ETEK_Admin, mật khẩu test `Test@123` chỉ trên hrm_crm): login 200, current_company 11; hồ sơ cơm code = rice_ssn 61711321; danh sách nhân sự 692; chấm công tháng 10: 4.510 dòng; tổng hợp công tháng chưa có (0, nguồn chưa chốt)
- [ ] Chờ user: test trên hrm-crm; duyệt commit/push 3 file engine + config; chốt lịch chạy PROD (đóng cổng ETEK, 13 máy chấm công, máy cơm parent 4, UPS branch_order NULL trên prod)

## Phase — GỘP ETEK LÊN PROD (01/12/2026) — @cuong61n

User 01/12: "đẩy lên đi" + "giờ dừng cổng etek và bắt đầu chuyển data cổng etek qua tpe"; thêm: quyền Tổng công ty của ETEK đưa hết về Công ty; KHÔNG chép khuôn mặt máy ETEK sang máy TPE (máy ETEK vẫn là ETEK, chỉ đổi mã); màn danh sách khuôn mặt chỉ xem công ty đang ở.

- [x] 01/12 Commit `306365472` push gop_db (--branch-order + fix engine #7–#9 + config etek=>4, 11=>2026 — prod cấp id 11, khớp), deploy `~/build_tpe.sh` (FE không đổi)
- [x] 01/12 20:07 Đóng cổng ETEK: crontab bản lưu `~/crontab.bak_etek_20261130_2007`, 13 dòng `/etek/` gắn `#ETEKDOWN#`; 3 supervisor etek-* stop + autostart=false (bản lưu `*.conf.bak_20261130_2007`); `artisan down`; `pm2 stop hrm-client-etek`. Lấy bù lượt quẹt cuối vào hrm_etek (attendance:fetch, fetch-zkteco, python main.py) → tới 20:07
- [x] 01/12 Backup `~/backup/hrm_erp_gop_truoc_etek_20261130.sql.gz` (1,2GB, Dump completed 20:18)
- [x] 01/12 Tạm dừng 15 cron TPE (`#TPEPAUSE#`, bản lưu `~/crontab.bak_tpepause_20261130_2020`) + 8 supervisor TPE (danh sách `~/backup/sup_running_20261130_2020.txt`)
- [x] 01/12 Prod cty 6 UPSERVICE branch_order 6 → NULL; check-schema như hrm-crm (1 lỗi nations.country_code đã biết); dry-run 872.724 dòng (+5.780 so với hrm-crm 26/11)
- [x] 01/12 20:49→21:57 Chạy thật `company:migrate-full … --branch-order=6 --confirm` (log `~/backup/etek_run/run.log`): **ETEK = company_id 11 trên PROD**, 872.863 dòng; quyền 7 vai trò 632 → 375 lượt mã (99 hạ Tổng công ty → Công ty; 7 tên cũ không có mã: lương P3 ×4, KH ×3); configs dòng 11; ảnh 1.162 ô (851 có sẵn S3, 236 đưa lên, 106 file 2023 mất ở nguồn); cơm relink; recode 695 NV `6YYsssss` (seq từ 11301), timesheets 617.988 dòng đổi mã. Bước enroll cơm lỗi 1062 như hrm-crm
- [x] 01/12 Sửa cơm (script `~/backup/etek_run/fixrice.php`): #1626 Nguyễn Đức Bình, #1739 Nguyễn Hữu Điệp gắn lại hồ sơ theo employee_id + mã mới; #1585 (bản trùng Vũ Ngọc Sơn) + #637 Admin DNS01 để nguyên → enroll lại +132, 12 NV chưa TK điền rice_ssn = ssn
- [x] 01/12 Kiểm mã: 695/695 `^6[0-9]{7}$`, code = ssn = employees.rice_ssn = rice (0 lệch), 0 NV thiếu cơm, 0 trùng ssn công ty khác; cty 6 branch_order NULL, cty 11 = 6
- [x] 01/12 Hậu kỳ: trưởng phòng 21 + bộ phận 51 → employees.id (khớp tên 21/21, 51/51); quyền scope 4 = 0 + `allow_group_scope` cty 11 = 0 (service, có lịch sử) — đáp ứng yêu cầu "đưa hết về quyền theo công ty"; mã phòng 0 trùng → không tiền tố; phụ cấp 0 dòng sai; backfill phân ca +94.242 (run etek-backfill); `leave_recompute_skip` 11 đã có
- [x] 01/12 21:59 Bật lại 15 cron + 8 supervisor TPE; `.env` tpe `RICE_REGISTER_DOMAINS` bỏ `http://hrm.etek.com.vn` (bản lưu `.env.bak_etek_20261130`). Từ đây NV ETEK đăng nhập TPE + chấm công app (DEVICE_AUTO_APPROVE vẫn true)
- [x] 01/12 Máy ZK ETEK (#40 MCC1, #41 MCC2, #44 Máy HCM — #44 trước đây machine_type NULL, app python cổng cũ đọc → gán =1): lấy lượt quẹt từ 20:00 dịch mã cũ→mới TRƯỚC khi đổi mã (script `~/backup/etek_run/zk_recode.php --fetch-from`), rồi đổi userid giữ uid (vân tay/khuôn mặt giữ nguyên). Dry-run MCC1 426 người / MCC2 414, kiểm tên khớp; 241/225 user không có trong ánh xạ (mã cũ NV đã nghỉ/không gộp) để nguyên. #45 MCC6 + #46 MCC5 KHÔNG kết nối được (cổng cũ cũng không) → user: tạm bỏ qua. Cron TPE thêm `attendance:fetch-zkteco` */10 có flock (bản lưu `~/crontab.bak_zk_20261130`)
- [x] 01/12 Máy Hikvision ETEK `hikvision:recode --company=11 --confirm --delete-old` (KHÔNG chép khuôn mặt sang máy TPE — user chốt): #47 Thang máy 1 OK 412 · #48 Thang máy 2 OK 412 · #49 VP khu B OK 451 · #50 Hành lang thoát hiểm A OK 447 · #52 VP khu A OK 198 · #53 HCNS OK 451 · #54 HCM 2 OK 47 (phần còn lại = người không có trên máy / chưa đăng ký khuôn mặt). #51 KẾ TOÁN (status 3, lỗi kết nối) treo từng người → dừng, bỏ qua (user chốt). `attendance:fetch 20:00→00:05 --conn=47..50,52..54`. Đến 00:00: lượt máy cty 11 sau 20:00 = 66, app 23 (NV ETEK đã chấm trên app TPE)
- [x] 01/12 Đã báo user 7 việc: (1) đổi mã khi có mạng lại: ZK #45 MCC6, #46 MCC5, Hikvision #51 KẾ TOÁN; (2) máy HCM #44 cần cách lấy lượt quẹt lâu dài (PHP không đọc được); (3) push bản sửa màn khuôn mặt (API 5be35cfce, FE ef3e7c085); (4) mở lại web ETEK cũ chỉ để xem (như POWER) hay không; (5) tắt DEVICE_AUTO_APPROVE khi NV đăng ký xong; (6) 7 quyền cũ không có mã; (7) NV ETEK chuyển sang app TPE (F.12)
- Bài học: lại dính `pgrep -f "artisan hikvision:recode"` + kill trong `ssh '…'` → giết luôn phiên ssh (mẫu nằm trong dòng lệnh bash -c). Dùng `ps -eo pid,args | grep "[a]rtisan …"`
- [x] 01/12 Máy cơm #1 (chung TPE, 14.248.82.176:4382) `rice:recode --company=11 --confirm --delete-old` ×2: 358 người OK, ~195 không có trên máy, 7 có mã nhưng chưa đăng ký khuôn mặt; lượt 2 không còn mã cũ. `rice:fetch-checkin` 20:00→23:30
- [x] 01/12 KẾT QUẢ ZK: thư viện PHP `fsuuaas/zkteco` báo `setUser` thành công nhưng MCC2 chỉ vào 207/414, máy HCM (fw Ver 6.60 2016, ZMM210_TFT, gói user 72 byte) đọc user SAI (86 thay vì 122, tên lệch chữ) → chuyển sang `pyzk` (venv app python cổng ETEK). MCC1: 426/426 mã mới (PHP, đọc lại OK). MCC2: pyzk đổi nốt 208 → 415 mã mới, 0 mã cũ. HCM: firmware KHÔNG cho đổi user_id của user có sẵn ("Can't set user", ghi nguyên trạng thì OK) → xoá user + tạo lại cùng uid mã mới + nạp lại vân tay (`save_user_template`); thử 1 người (4 vân tay khớp mẫu) rồi 116 người: 117 mã mới, 0 mã cũ, vân tay 298 cặp (người, ngón) = đúng bản sao lưu `~/backup/etek_run/hcm_full_backup.pkl` (tổng bản ghi đọc dao động 359/324/298 do máy trả bản ghi trùng). Lượt quẹt tối nay: MCC1 2, MCC2 0, HCM 1 (pyzk đọc + ghi có dịch mã). MCC5/MCC6 không kết nối → bỏ qua (user chốt)
- [x] 01/12 (đã xử lý — xem dòng attendance:fetch-zkteco bên dưới) ⚠️ Máy HCM (#44) thư viện PHP không đọc được ⇒ cron TPE `attendance:fetch-zkteco` KHÔNG lấy được lượt quẹt máy này (cổng cũ dùng app python). Lượt quẹt vẫn nằm trên máy, không mất. Cần quyết cách lấy lâu dài (đề xuất: lệnh artisan gọi pyzk hoặc sửa đọc gói 72 byte) — báo user
- [x] 01/12 Verify: khoá ngoại ra ngoài 0; ghi thử devices NV ETEK rồi rollback OK; lượt quẹt máy cty 11 hôm nay 1.212 (tới 22:08); 21:58 đã có NV ETEK tạo đơn nghỉ trên TPE; API token ha.lt@ (không đổi mật khẩu): mã 61711345 cty 11, NV 695, chấm công tháng 11 4.556 dòng
- [x] 01/12 (user yêu cầu) Màn Dữ liệu máy chấm công/chấm cơm khuôn mặt chỉ công ty đang thao tác: BE `ConnInfoService::employeesFaces` + `RiceConnInfoService::riceEmployeesFaces` lọc `CurrentCompany::id()`, bỏ qua company_id FE gửi (chấm công: lọc cả máy của công ty; cơm: máy dùng chung nên chỉ lọc người) — commit local `5be35cfce` (nhánh fix/recode-branch-order); FE 2 trang `is_all_company` → `is_company` (ẩn ô công ty) — commit local `ef3e7c085` (worktree faces-company-client, nhánh fix/faces-current-company). CHƯA push

- [x] 01/12 User trả lời: (1) làm cách lấy lượt quẹt máy HCM, (2) đẩy bản sửa màn khuôn mặt, (3)(5)(7) ok, (4) web ETEK cũ chỉ mở khi user bảo, (6) user đã báo NV
- [x] 01/12 Màn khuôn mặt: API (rebase thành `2651d4f15`) + FE `5b12d09e6` push gop_db, deploy prod `~/build_tpe.sh` (FE build lại)
- [x] 01/12 `attendance:fetch-zkteco` (commit `51fc9d3e6` + `889d293f4` push gop_db, deploy prod): lượt quẹt mang mã cũ dịch qua `employee_code_mappings` của công ty sở hữu máy (tra TRƯỚC ssn), không ra người → log cảnh báo; thêm `--conn`; máy khai trong `ZKTECO_PYZK_CONN` đọc bằng `scripts/zkteco/read_attendance.py` (pyzk), PHP lỗi cũng chuyển sang pyzk. Đo thật: PHP TREO không timeout ở máy HCM (kẹt flock cron, chặn cả MCC1/2 → kill 5 PID); pyzk lỗi "day is out of range" ở MCC1/MCC2 ⇒ mỗi máy một thư viện. Prod python 3.10 không pip/venv ⇒ chép gói `zk` (thuần python) sang `/var/www/tpe/shared/pylib`; `.env` tpe thêm `ZKTECO_PYTHONPATH`, `ZKTECO_PYZK_CONN=44` (bản lưu `.env.bak_zk_20261201`). Kiểm sáng 01/12: HCM 18 lượt (mã mới), MCC1 25, MCC2 2, app 266, Hikvision ~390. Mã 5071–5076 ở MCC1 không có trong hrm_etek (user chỉ khai trên máy) → bỏ qua đúng
- [x] 01/12 Lỗi NV ETEK không chọn được thực đơn khi đăng ký suất ăn khách (01/12): thực đơn của bếp chung lưu `company_id = 1`, API `rice/category/menu` lọc theo công ty đang thao tác (ETEK = 11) ra rỗng — cổng cũ chạy chỉ vì ETEK trùng id 1. Sửa `MenuService::index/store` lấy công ty của bếp cha (`findRiceCompany` → `rice_companies.parent_id`). Thử logic trên prod (chỉ đọc): công ty 1/9/10/11 đều ra bếp 1, 5 thực đơn khách đang bật. Commit 6c2e62456, đã push gop_db + deploy prod 01/12; kiểm bằng tài khoản Lê Thị Hà (cty 11) ra 5 thực đơn khách
- [ ] Sự cố 02/12: NV ETEK báo máy chấm công VP Hà Nội "mất hết khuôn mặt". Kiểm bằng ISAPI từng máy Hikvision (đọc danh sách người theo mã): mọi NV đang làm còn khuôn mặt — không lỗi. Lỗi ở 2 máy ZK SpeedFace-V5L MCC 1 (#40) / MCC 2 (#41): log máy cho thấy lượt quét MẶT tụt từ 67–89/ngày (25–30/11) xuống 13 (01/12) và 6 (02/12), vân tay giữ ~30–40 ⇒ trên dòng máy này khuôn mặt gắn theo MÃ (PIN), vân tay gắn theo uid; đổi mã đêm 30/11 (setUser giữ uid) làm khuôn mặt treo ở mã cũ. Thư viện PHP/pyzk không đọc/ghi được mẫu mặt ⇒ không xoá-tạo lại được. Sửa: trả mã CŨ cho 426 (MCC 1) + 414 (MCC 2) người bằng pyzk set_user giữ uid (scripts ~/backup/etek_run/zk_revert.py, sao lưu user trước khi ghi `zk_<port>_users_before_revert_*.pkl`); lượt quẹt vẫn vào mã mới nhờ attendance:fetch-zkteco tra employee_code_mappings. Thử 1 người (uid 661 Nguyễn Hải Tùng) OK rồi chạy cả 2 máy
- [ ] Theo dõi: đổi mã MCC5/MCC6/KẾ TOÁN khi có mạng; tắt `DEVICE_AUTO_APPROVE` khi user báo; mở web ETEK cũ khi user bảo

### Checkpoint — 01/12/2026 09:30 — đã gộp ETEK lên PROD
Vừa hoàn thành: gộp ETEK (cty 11, mã 8 số đầu 6), đổi mã máy, màn khuôn mặt theo công ty, lấy lượt quẹt máy ZK HCM bằng pyzk.
Đang làm dở: không.
Bước tiếp theo: các mục "Theo dõi" ở trên.
Blocked: (không). Rollback: restore `~/backup/hrm_erp_gop_truoc_etek_20261130.sql.gz` + mở lại cổng ETEK theo F.11 (cron `#ETEKDOWN#`, supervisor `.bak_20261130_2007`).

### Checkpoint — 26/11/2026 (tối) — đã đẩy ETEK vào hrm-crm
Vừa hoàn thành: gộp ETEK vào hrm_crm (cty 11, mã 8 số số 6) + sửa enroll cơm + hậu kỳ + kiểm API.
Đang làm dở: không.
Bước tiếp theo: user/tester test trên hrm-crm; duyệt commit 3 fix engine (#7–#9) + `--branch-order`; lên lịch PROD.
Blocked: (không). Rollback hrm-crm: restore `hrm-db:~/backup/hrm_crm_truoc_etek_20261126.sql.gz`.

### Checkpoint — 16/11/2026 (tối) — đã gộp ETEK POWER lên PROD
Vừa hoàn thành: đóng cổng etekpower, gộp vào hrm_erp_gop (cty 10), hậu kỳ, đổi mã máy cơm, bật lại TPE, verify.
Đang làm dở: không.
Bước tiếp theo: thông báo NV POWER dùng hrm.eteksofts.com / app TPE; theo dõi sáng 17/11 lượt quét cơm + chấm công app của NV POWER (mã mới).
Blocked: (không). Rollback: restore `~/backup/hrm_erp_gop_truoc_power_20261116.sql.gz` + mở lại cổng etekpower theo F.11.

### Checkpoint — 11/11/2026 (tối) — đã đẩy ETEK POWER lên cổng hrm-crm
Vừa hoàn thành: push develop + merge vào gop_db-xuat-hang-cha-con, build hrm-crm, đẩy dữ liệu POWER vào hrm_crm (cty 10) + hậu kỳ + verify.
Đang làm dở: không.
Bước tiếp theo: tester/user test trên hrm-crm; khi chạy PROD theo F.0 + F.19 (nhớ đổi mã máy CC + máy cơm, đưa ảnh lên S3).
Blocked: (không).

### Checkpoint — 11/11/2026 (chiều)
Vừa hoàn thành: test kỹ → 4 fix engine/catalog (lọc theo cha, bank_branches name_parent, 3 bảng con KH, configs cty mới) → khôi phục + chạy lại cả lượt + hậu kỳ + đối chiếu + test API/UI.
Đang làm dở: không.
Bước tiếp theo: user duyệt commit thay đổi ở hrm-api (CompanyMigrationService, CompanyMigrateFull, config/company_migration.php — CHƯA commit, nhánh develop; prod chạy gop_db nên phải đưa sang gop_db); khi chạy prod theo F.0 + F.19.
Blocked: (không).
