# Tạo mới công ty thành công nhưng không hiện ở danh mục Công ty — @cuong61n

Nhánh: `gop_db-main` (hrm-api + hrm-client)

## Phase 1 — Điều tra

- [x] 11/12 Tìm nguyên nhân — đã kiểm bằng đọc code tới gốc + đối chiếu DB local
  - Nghiệp vụ: danh mục Công ty chỉ hiện công ty mà người đang đăng nhập "được gán làm việc" (bảng `company_employees`). Tạo công ty mới không gán người tạo vào công ty đó ⇒ người tạo không thấy công ty vừa tạo.
  - Kỹ thuật: `CompanyService::getCompanies()` lọc `companies.id IN listManageCompanyIdsForCurrentEmployee()` (fix 04/09/2026 gộp cổng, commit `8a151b6c1`) → `Employee::manageCompanyIds()` đọc `company_employees` theo `employee_id`. `CompanyService::createCompany()` chỉ `create()` vào `companies`, không ghi `company_employees`.
  - DB local: 3 công ty mới nhất đều `creator_has=0` (người tạo không có dòng `company_employees`).
- [x] 11/12 Tra chỗ gán nhân viên vào công ty (trả lời user) — đã kiểm bằng đọc code
  - Nghiệp vụ: Quản trị → Người dùng & phân quyền → Vai trò nhân viên → mở NV → khối "Công ty làm việc" → Thêm công ty. Chỉ sửa được khi đang thao tác ở công ty CHÍNH của NV; ô chọn lấy mọi công ty đang hoạt động, nạp lúc tải trang (tạo công ty xong phải F5).
  - Kỹ thuật: FE `pages/admin/employee-roles/components/EmployeeRoleCompanies.vue` (options `$store.state.companies` = `Company::where('status',1)` ở AuthNewController); BE `PUT admin/employee-roles/{id}` → `EmployeeRoleService::save()` insert `company_employees`; quyền `admin.phan_quyen.manage`.
- [x] 11/12 User chốt hướng: ai tạo công ty thì tự gán người đó vào công ty (Toyota PROD báo người tạo không thấy công ty)

## Phase 2 — Sửa

- [x] 11/12 BE: tạo công ty xong tự gán người tạo làm "công ty làm việc" — chưa commit
  - Nghiệp vụ: người tạo thấy ngay công ty vừa tạo ở danh mục Công ty; chỉ gán công ty làm việc, không gán vai trò (giống nút "Thêm công ty" ở màn Vai trò nhân viên).
  - Kỹ thuật: `CompanyService::createCompany()` bọc `create` + `attachCreatorToCompany()` trong `DB::transaction` (insert `company_employees(Auth::id(), company_id)` nếu chưa có); `seedDefaultConfig` giữ ngoài transaction như cũ.
  - Worktree `HRM/worktrees/gopdb-tao-cong-ty-api`, nhánh `fix/gop_db-tao-cong-ty-gan-nguoi-tao` tách từ `origin/gop_db` (9b11f3c98).
  - Kiểm: tinker DB local, user id 13, trong transaction rollback — danh sách 2 → 3 công ty, có công ty mới, `company_employees` có dòng NV 13, `configs` sinh 1 dòng. Bảng cơm `rice_companies` (kết nối `mysql_tpe`) không rollback ⇒ đã xoá tay dòng test id 14.
- [x] 11/12 Kiểm Toyota PROD (chỉ đọc): công ty id 2 "CÔNG TY CỔ PHẦN TOYOTA SÔNG HIẾU" tạo 11/12 09:58 bởi employee id 1, chưa có dòng `company_employees` nào ⇒ đúng ca lỗi.
- [x] 11/12 User thấy hướng "tự gán người tạo" chưa hợp lý ⇒ HUỶ: đã trả lại `CompanyService.php`, xoá worktree `gopdb-tao-cong-ty-api` + nhánh `fix/gop_db-tao-cong-ty-gan-nguoi-tao` (chưa commit/push gì). Dữ liệu local đã sạch (dòng `rice_companies` test đã xoá). PROD Toyota không đụng.
- [x] 11/12 User đề xuất hướng mới: thêm quyền "Xem danh mục công ty" có phạm vi, set được Tổng công ty. Đã kiểm (đọc code + PROD chỉ đọc):
  - Cơ chế sẵn có: `companies.allow_group_scope` (GroupScopeConfig, màn `/admin/group-scope-companies`, mã `admin.pham_vi_tong_cong_ty.configure`); công ty tắt cờ ⇒ phạm vi Tổng công ty tính như Công ty. `DataScope`: 4 Tổng công ty ⇒ không lọc.
  - PROD TPE: chỉ công ty 1 TPE `allow_group_scope=1`, còn lại 0; người bật/tắt `RBAC_GROUP_SCOPE_ADMINS="13"`.
  - PROD Toyota: cả 2 công ty (1 TSLC, 2 TSH) đều `allow_group_scope=1`; `RBAC_GROUP_SCOPE_ADMINS` rỗng (không ai bật/tắt được trên màn).
  - Hiện tại danh mục công ty chỉ có mã `human.danh_muc_cong_ty.manage` (không phạm vi).
- [x] 11/12 User chốt: Công ty = các cty mình làm việc; chỉ cấp Công ty + Tổng cty; có mã manage ⇒ tự xem cấp Công ty, không mã nào ⇒ ẩn; Toyota thêm người bật/tắt = namdangit, chỉ TSLC được Tổng công ty.

## Phase 3 — Quyền Xem danh mục công ty có phạm vi

- [x] 11/12 PROD Toyota (user yêu cầu): sao lưu `.env` → `.env.bak_20261211_groupscope`, thêm `RBAC_GROUP_SCOPE_ADMINS=1` (namdangit@gmail.com = employees.id 1, không có config cache); tắt Tổng công ty của TSH (id 2) qua `GroupScopeCompanyService::update(2,false)` dưới tên user 1 (có ghi `catalog_histories`). Kết quả: TSLC group=1, TSH group=0, admins=[1].
- [x] 11/12 BE: mã mới `human.danh_muc_cong_ty.view` "Xem danh mục công ty" (kind view, scopes [3,4]) ở Catalog human.
  - `CompanyService::getCompanies()`: khi request có `catalog=1` (chỉ màn Danh mục công ty gửi) ⇒ phạm vi 4 không lọc (công ty tắt allow_group_scope tự hạ về 3); phạm vi 3 hoặc chỉ có manage ⇒ các cty mình làm việc như cũ; không mã nào ⇒ rỗng. Không có `catalog` (15+ ô chọn công ty màn khác dùng chung API) ⇒ giữ nguyên hành vi cũ.
  - Gắn `checkPermission:human.danh_muc_cong_ty.manage` cho POST/POST{id}/DELETE `human/companies` (trước đây không chặn gì).
- [x] 11/12 FE: menu "Danh mục công ty" `codes: [view, manage]` (bỏ `isShow` tên cũ); màn danh sách gửi `catalog=1`, ẩn Tạo mới + nút Sửa khi không có manage; `CompanyForm` ẩn nút Lưu khi không có manage.
- [x] 11/12 Test local (worktree riêng, API :8011 + FE :3011, DB local đã `permission:catalog-sync`):
  - Tinker có rollback, 7 ca: không mã ⇒ []; chỉ manage ⇒ [1]; Xem cấp Cty ⇒ [1]; Xem Tổng cty ⇒ 10 cty; Xem Tổng cty mà cty 1 tắt cờ ⇒ [1]; không gửi catalog (ô chọn) ⇒ [1] dù có/không mã.
  - HTTP thật với cannt.kd1 (4 ca): danh mục đúng như trên; ô chọn luôn [1]; tạo/sửa/xoá 403 với mọi ca trừ manage (400 validate / 500 xoá id không tồn tại — lỗi có sẵn của deleteCompany).
  - Playwright 4 ca: không mã ⇒ trang 404 không được cấp quyền; manage ⇒ 1 cty, có Tạo mới/Sửa/Lưu; Xem Cty ⇒ 1 cty, không nút; Xem Tổng cty ⇒ 7 cty đang hoạt động, không nút.
  - Đã dọn: role test ZZTEST xoá, cannt.kd1 về 0 vai trò; tắt 2 server test.
- [x] 11/12 Commit + push thẳng `gop_db`: hrm-api `6d9dd0a7b`, hrm-client `a0e0b3b1b`.
- [x] 11/12 Deploy Toyota bằng `~/build_toyota.sh` (log `~/build_toyota_20261211_quyenxemcty.log`), EXIT 0: catalog-sync "Thêm: human.danh_muc_cong_ty.view", FE build + restart, deployed commit api `6d9dd0a7b` / client `a0e0b3b1b`; cảnh báo favicon.ico có sẵn từ build trước. Kiểm PROD (chỉ đọc): mã view có scopes [3,4]; DELETE có checkPermission manage; user 1 (có manage, chưa có view) danh mục = [1], ô chọn = [1]; web 200. Đã xoá 2 worktree + nhánh local.
- [x] 11/12 PROD Toyota (user yêu cầu, chốt cấp vào vai trò TSLC_Admin — 6 người: Dns Admin, Nguyễn Công Lam, Nguyễn Thị Thanh Hóa, Nguyễn Thị Kiều, Nguyễn Thị Thùy Dương, Nguyễn Trung Phong): cấp `human.danh_muc_cong_ty.view` phạm vi Tổng công ty qua `RoleManagementService::savePermissions` dưới tên user 1 (giữ 244 quyền cũ + thêm 1, có ghi lịch sử vai trò). Kiểm: added 1 / removed 0 / changed 0; Dns Admin xem danh mục = TSH, TSLC. với user (tự gán người tạo vào công ty mới / gán ở màn phân quyền / nới điều kiện lọc)

- [x] 11/12 User hỏi "tạo công ty mới có tự tạo vai trò Super Admin cho công ty đó không?" ⇒ KHÔNG. Kiểm code origin/gop_db: `CompanyService::createCompany()` chỉ tạo dòng `companies` + `seedDefaultConfig()` (clone `configs`/`contract_rows` của cty 1); hook `Company::boot()` chỉ đồng bộ `rice_companies` (saved) và module mapping CRM (updating) — không có chỗ nào tạo role. Đối chiếu PROD Toyota (chỉ đọc): 10 vai trò đều `company_id=1` (TSLC_*), TSH (id 2) không có vai trò nào.
- [x] 11/12 User hỏi "làm sao tạo vai trò cho công ty mới / ai có quyền tạo" ⇒ kiểm code: `/admin/roles` gắn `checkPermission:admin.phan_quyen.manage`, `RoleManagementService::store()` tạo vai trò vào công ty ĐANG LÀM VIỆC (`current_company_role`), không nhận company_id từ request; quyền được kiểm theo vai trò của chính công ty đó. Kiểm PROD Toyota (chỉ đọc): cty 1 có 6 người có `admin.phan_quyen.manage` (TSLC_Admin); cty 2 TSH: 0 người, Dns Admin có 245 quyền ở cty 1 nhưng 0 quyền ở cty 2, company_employees chỉ có cty 1. Không có lệnh artisan nào khởi tạo vai trò cho công ty mới ⇒ hiện KHÔNG ai tạo được vai trò đầu tiên cho TSH qua giao diện (vòng lặp: cần quyền ở TSH để tạo vai trò ở TSH). Chờ user chọn hướng.

## Phase 4 — Tạo công ty mới ⇒ tự tạo vai trò Admin + gán người tạo (user chốt 11/12)

- [x] 11/12 User chốt hướng "sửa code cho mọi công ty về sau": tạo công ty ⇒ tự tạo vai trò Admin cho công ty đó + gán người tạo (khác Phase 2 đã bỏ: lần này có quyền đi kèm).
- [x] 11/12 BE (worktree riêng `worktrees/gopdb-cty-moi-admin-api`, nhánh `fix/gop_db-cty-moi-vai-tro-admin` từ origin/gop_db): `RoleManagementService::bootstrapCompanyAdmin($newCompanyId, $employeeId, $sourceCompanyId)` — quyền = hợp quyền các vai trò đang hoạt động người tạo giữ ở công ty đang thao tác (cùng mã ⇒ phạm vi rộng nhất; cty mới không được Tổng công ty ⇒ hạ về Công ty), tên `<MÃ CTY>_Admin`, mô tả "Tự tạo khi tạo công ty mới", ghi `role_permission_history` (create + copy_from); thêm `company_employees(người tạo, cty mới)` rồi `Employee::grantRoles`. Người tạo không giữ vai trò nào ⇒ bỏ qua. `CompanyService::createCompany` bọc tạo công ty + seed config + dựng vai trò trong 1 transaction. Không sửa `store()` dùng chung.
- [x] 11/12 Test local:
  - phpunit `CompanyCreateFromHrmTest` 5/5 đạt (2 cũ + 3 mới): tạo cty ⇒ 1 vai trò `<mã>_Admin`, quyền = hợp quyền vai trò người tạo (so cả `PermissionChecker` 2 công ty khớp nhau), có `company_employees` + gán vai trò + 1 dòng lịch sử create; cty mới tắt Tổng công ty ⇒ không còn phạm vi 4; người tạo không có vai trò ⇒ vẫn tạo cty, không tạo vai trò/không thêm company_employees. Rollback sạch.
  - HTTP thật API :8012 với cannt.kd1 (vai trò test chỉ 3 mã: danh_muc_cong_ty.manage, phan_quyen.manage, danh_muc_cong_ty.view phạm vi 4): tạo cty ZZTSH2 200 ⇒ thấy trong danh mục + ô chọn công ty đầu trang; đổi sang cty mới ⇒ mã quyền đúng 3 mã như cty 1 (view = 4); màn Vai trò cty mới có "Admin" 1 người giữ; tạo thêm vai trò mới ở cty mới 201.
  - Lần chạy đầu script lấy nhầm id (API tạo cty trả data null) ⇒ tạo nhầm 1 vai trò ở cty 1, đã xoá. Đã dọn: cty 43/44 + configs/contract_rows + rice_companies + vai trò/quyền/gán/lịch sử + vai trò test; cannt.kd1 về 0 vai trò. php7.4 -l đạt.
- [x] 11/12 Commit + push thẳng `gop_db` (user bảo deploy Toyota): hrm-api `398c467a6` (rebase lên origin/gop_db `683db043a`, không có thay đổi FE).
- [x] 11/12 Deploy Toyota `~/build_toyota.sh` (log `~/build_toyota_20261211_vaitroadmin.log`) EXIT 0, FE build + pm2 restart hrm-client-toyota. Kiểm PROD (chỉ đọc): HEAD api `398c467a6`, có `bootstrapCompanyAdmin`, php7.4 -l đạt, web /human/company 200. Chưa chạy bổ sung vai trò Admin cho TSH (cty tạo trước khi có code) — chờ user bảo.

## Phase 5 — Công ty mới mặc định TẮT Tổng công ty (user chốt 11/12)

- [x] 11/12 Toyota: Huyền (dùng TK Dns Admin) tạo TSH (id 3) 15:07 ⇒ tự có `TSH_Admin` (245 quyền, 80 quyền phạm vi 4, Dns Admin giữ) nhưng cty mới mặc định `allow_group_scope=1` (default cột) ⇒ Huyền tự tắt lúc 15:08 ở màn "Cấu hình phạm vi Tổng công ty" (chỉ người trong `RBAC_GROUP_SCOPE_ADMINS`=1 thấy). Kiểm chỉ đọc.
- [x] 11/12 User chốt: chỉ 1 công ty được Tổng công ty ⇒ công ty mới phải tắt, vai trò Admin tự tạo hạ quyền xuống Công ty. BE (worktree `gopdb-cty-moi-tat-tct-api`): `CompanyService::createCompany` đặt `allow_group_scope=0` ngay sau khi tạo (có cột mới đặt), TRƯỚC `bootstrapCompanyAdmin` ⇒ quyền phạm vi 4 của người tạo hạ về 3.
- [x] 11/12 Test: phpunit `CompanyCreateFromHrmTest` 5/5 (sửa ca tạo cty: cờ = 0, quyền vai trò Admin = quyền người tạo với 4→3, PermissionChecker cty mới = cty cũ với 4→3). NV test id 13 giữ 4 vai trò, 492 quyền phạm vi 4 ⇒ phủ cả ca nhiều vai trò. php7.4 -l đạt, rollback sạch.
- [x] 11/12 Push thẳng `gop_db` hrm-api `581a4ca89`; deploy Toyota `~/build_toyota.sh` (log `~/build_toyota_20261211_tattongcty.log`) EXIT 0, PROD HEAD `581a4ca89`, web 200.
- [x] 11/12 PROD Toyota (user cho phép, không cần lịch sử): `TSH_Admin` (role 11, cty 3) — kiểm trước: 80 quyền phạm vi 4, cả 80 đều cho phép phạm vi 3 ⇒ UPDATE thẳng `role_has_permissions` scope 4→3 (80 dòng), xoá cache quyền. Kiểm sau: tổng 245 không đổi, còn 0 dòng phạm vi 4; Dns Admin ở TSH 245 quyền, 0 quyền mức 4, Xem danh mục công ty = 3; TSH allow_group_scope = 0.
