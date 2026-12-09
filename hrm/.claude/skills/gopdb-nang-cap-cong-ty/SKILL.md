---
name: gopdb-nang-cap-cong-ty
description: Use when chuyển 1 cổng HRM của công ty con (Toyota Sông Lam, Etek, Etek Green, Etek Power, Đức Lộc Sơn…) đang chạy nhánh cũ `tpe` (KHÔNG dùng ERP) sang chạy nhánh `gop_db` — nâng DB, quyền, menu, .env, worker/cron, diễn tập local, test, chạy thật trên PROD và rollback. Đọc cả khi cổng vừa chuyển bị khoá hết người dùng, menu hiện đủ phân hệ ERP, job/push không chạy, hoặc màn trả 500 vì thiếu bảng/cột.
---

# Nâng 1 cổng công ty từ nhánh `tpe` lên `gop_db`

Làm lần đầu cho Toyota Sông Lam (07/12/2026) — plan + số liệu: `.plans/gop-db/toyota-len-gop-db/plan.md`.
Phạm vi: công ty **không dùng ERP** (`master_settings.use_erp = 0`) → chỉ cần CẤU TRÚC bảng ERP (rỗng), không gộp dữ liệu ERP.

## 0. Nguyên tắc (đọc trước)

1. **Migrate TIẾN trên dữ liệu công ty, KHÔNG bê cấu trúc DB mẫu rồi đổ dữ liệu cũ vào.** Công ty cũ thường chưa chạy
   vài trăm migration (Toyota: 373), nhiều cái BIẾN ĐỔI dữ liệu (đổi mã P3 lương, clone cấu hình theo công ty, đổi
   `department_lead_id` sang id nhân viên…). Chép bảng `migrations` của mẫu sang = các bước đó bị bỏ qua âm thầm.
2. Cấu trúc phần ERP lấy từ **DB mẫu gộp** `hrm_erp_gop` (PROD TPE) dưới dạng bảng RỖNG.
3. **Quyền phải chuyển đổi xong TRƯỚC khi mở cổng** — runbook RBAC (`.plans/gop-db/quan-ly-vai-tro-quyen/gd1-nen-du-lieu/runbook-go-live.md`)
   ghi rõ: kéo code gop_db khi DB chưa `rbac:convert` là **khoá toàn bộ người dùng**.
4. Luôn diễn tập đủ trên local trước, có bản cũ chạy song song để so (mục 3).
5. PROD: mọi thao tác ghi phải được user duyệt giờ bảo trì. Giữ nguyên DB cũ để rollback.

## 1. Công cụ có sẵn

| Công cụ | Vị trí | Việc |
|---|---|---|
| `php artisan gopdb:nang-cap-cong-ty` | hrm-api `app/Console/Commands/GopDb/UpgradeTenantCommand.php` | chuan-bi → migrate → doi-chieu → menu → kiem, báo cáo CSV ở `storage/app/gopdb-nang-cap/<db>_<time>/` |
| `tinh-menu-an.mjs` | skill này | Tính danh sách `menu_key` cần ẩn từ menu FE cũ ↔ mới; in thêm `link_hien` (màn còn hiện) |
| `do-man.py` | skill này | Playwright đọc MENU ĐÃ LỌC QUYỀN của từng tài khoản (qua dashboard mọi phân hệ) rồi mở từng màn: API 5xx/404/405, lỗi JS, "menu hiện mà vào bị 404"; 403 chỉ ghi chú. `--nguon-link file` = mở mọi `link_hien` |

Lệnh nâng cấp (DB đích = `DB_DATABASE` trong `.env`, đã NẠP DUMP trước — app đọc `master_settings` lúc boot nên DB rỗng thì artisan chết):

```
php artisan gopdb:nang-cap-cong-ty --nguon=<bản sao DB cũ> --mau=hrm_erp_gop --xac-nhan
php artisan gopdb:nang-cap-cong-ty --buoc=menu --menu-file=menu-an-<cty>.json --xac-nhan
php artisan gopdb:nang-cap-cong-ty --nguon=<bản sao DB cũ> --buoc=kiem
```

Lệnh tự xử lý: đổi tên bảng tách sang `hrm_*` (groups, scopes, print_templates, settlement_contract*…), thay bảng
KEEP_ERP (`nations`, `module_mappings`) bằng cấu trúc ERP, tạo rỗng bảng ERP, vòng `migrate` (lỗi "đã có" 1050/1060/1061/
1068/1091/1826 ⇒ ghi migration đã chạy; lỗi "thiếu" 1054/1146/1824 ⇒ bù bảng/cột từ mẫu rồi chạy lại), thêm cột/chỉ mục
thiếu, `MODIFY` cột khác kiểu ở `STRICT_ALL_TABLES` (dữ liệu không vừa ⇒ báo lỗi, không cắt ngầm).

Kết quả Toyota: ~24 giây; 0 migration chờ, thiếu 0 bảng/0 cột; còn 2 cột khác kiểu chấp nhận được
(`roles.company_id` do `rbac:convert` tự đặt; `employee_infos.seniority_start_date_type` có NULL, code khai nullable).

## 2. Các bước

### 2.1 Khảo sát (chỉ đọc)
- Commit api/client đang chạy; kiểm `git log origin/gop_db..<commit>` = 0 (không mất code riêng của cổng).
- `master_settings` (`use_erp`, `use_rice`, `use_decision`, `use_crm`), PHP version, cron + supervisor của cổng.
- Bảng có ghi trong 30 ngày (để biết luồng nào cần test kỹ) — đếm `created_at/updated_at >= now()-30 day` theo bảng.

### 2.2 Dump về local
- Chạy `mysqldump` NGAY TRÊN server (qua tunnel rất chậm) rồi `scp` về, xoá file tạm trên server.
- Cần: DB công ty (đủ dữ liệu) + `hrm_erp_gop --no-data` + dữ liệu các bảng tham chiếu nhỏ mà migration cần.
- Dựng 3 DB: `<cty>_src` (bản gốc, KHÔNG đụng), `<cty>_gop` (đích), `<cty>_old` (để so hồi quy với code cũ).

### 2.3 Chạy lệnh nâng cấp → đọc CSV
`migrate.csv` (migration bị ghi "đã chạy" — phải đọc từng cái xem có phải chỉ đụng bảng ERP rỗng không),
`doi-chieu.csv`, `cot-khac-kieu.csv`, `so-dong-lech.csv` (lệch số dòng phải giải thích được bằng migration seed/biến đổi).

### 2.4 Quyền (theo runbook RBAC, ĐÚNG THỨ TỰ)
`artisan down` → `rbac:convert --erp-da-bao-tri --scope-decisions=<csv>` (dry-run trước) → 3 câu SQL B.4b →
`rbac:grant-role-name-codes` (dry-run, chạy, `--verify`) → `permission:catalog-sync` → flush cache quyền → `artisan up`.
- Dry-run dừng vì **tên quyền cũ chưa có trong Catalog** ⇒ thêm vào `legacy` của mã tương ứng
  (`app/Support/Permissions/Catalog/*.php`) hoặc `dropped_legacy.php` nếu không còn code kiểm. File dùng chung ⇒ hỏi trước khi push.
- Dừng vì **thiếu quyết định phạm vi** ⇒ file `scope-decisions-<cty>.csv` (`ma,ten_cu,guard,pham_vi,ghi_chu`), lưu trong `.plans/`.
- Đạt: `mat-do-bit-ro`=0, `chenh-lech-khac`=0, B.4b đều 0, verify lệch 0, catalog-sync dry-run 0 thay đổi.

### 2.5 Menu
gop_db đọc ẩn/hiện từ `menu_settings`, KHÔNG đọc `use_erp` cũ ⇒ không seed thì hiện đủ ~24 phân hệ ERP.
```
node tinh-menu-an.mjs --client <hrm-client> --cu <commit FE cũ> --moi origin/gop_db --tat erp,decision > menu-an-<cty>.json
```
(chạy bằng Node 14.21.3 x64 — esbuild của `node_modules` client không chạy trên Node 20 arm64). `--tat` = phân hệ cũ
đang tắt theo `master_settings`. Quy tắc: phân hệ cũ đang hiện + `admin` giữ nguyên; phân hệ mới chỉ giữ nhánh có link cũ;
ở MỌI phân hệ, mục trỏ vào đường bị `middleware/modules.js` chặn khi phân hệ tắt (`/decision`, `/regulations`, `/rice`) ⇒ ẩn
(Toyota: gop_db dời "Danh mục hỗ trợ chi phí hoạt động" và "Mẫu in (Quản trị HC-NS)" — đường `/decision/...` — sang menu
Chấm công / Quản trị ⇒ hiện trên menu mà bấm vào 404).

### 2.6 `.env`
- GIỮ `.env` của cổng, chỉ đổi `DB_DATABASE`. **Không chép `.env` của máy TPE** khi diễn tập: TPE đặt
  `USE_COMMON_CATALOG=false` ⇒ `Title`… lọc `company_id IN (…)`, công ty con có chức danh `company_id = NULL` ⇒
  `/human/company-struct` 500 (`CompanyService.php:395`). Toyota prod để dòng đó comment (= mặc định `true`).
- Các khóa mới của gop_db (`CACHE_PREFIX`, `JWT_BLACKLIST_ENABLED`, `LOGOUT_URLS`, `PASSWORD_RESET_EXPIRE_MINUTES`,
  `HRM_INTERNAL_API_KEY` (chỉ ERP)…) đều có mặc định ⇒ không bắt buộc thêm. So khóa bằng script, KHÔNG in giá trị bí mật.

### 2.7 Worker / cron
- Connection `database` của gop_db có hàng mặc định **`hrm`** (code cũ: `default`). Worker `queue:work database` không
  `--queue` tự nghe `hrm` sau khi đổi code — **phải restart worker** (`supervisorctl restart <cty>-worker:*` hoặc `queue:restart`)
  và **xả sạch bảng `jobs` hàng `default` TRƯỚC khi đổi code** (job cũ sẽ không ai xử lý).
- Hàng riêng giữ nguyên tên: `rice_notifications`, `sync_faces`. Hàng mới của TPE (`agent`, `meeting_ai*`, `price-inherit`,
  `chat-push*` khi có env) chỉ cần nếu cổng dùng tính năng đó.
- Cổng ghim `php7.4` (toyota, etekgreen) thì cron + supervisor GIỮ `php7.4`; code gop_db lint sạch với 7.4.
- KHÔNG chạy `queue:work` khi diễn tập local: job `SendNotification` sẽ push FCM thật tới điện thoại nhân viên.
  Cần chạy 1 job (vd `CalcTimeSheet`) thì `tinker --execute` unserialize đúng job đó rồi `handle()`.

### 2.8 Code + build
api/client checkout `gop_db`, `composer install` (`build_tpe.sh` KHÔNG tự cài gói mới), build FE, `route:cache` nếu cổng bật.

## 3. Test (bắt buộc trước PROD)

1. **Hồi quy tính toán**: chạy cùng bộ lệnh cron (`calc:timesheet`, `calc:many_timesheet`, `create:timesheet_detail`,
   `update:attendance`, `remove:dupplicate`, `rice:store-rice-subsidy`…) trên `<cty>_old` bằng code cũ (worktree riêng)
   và trên `<cty>_gop` bằng code gop_db, rồi so từng bảng (`count` + `BIT_XOR(CRC32)` các cột chung, bỏ `updated_at`),
   diff từng dòng bảng lệch. Mỗi khác biệt phải lần tới commit + task. Toyota: khác biệt đều có chủ đích —
   #9867 (công nghỉ tính theo BUỔI của ca, mỗi buổi phủ ≥ 1 giờ = 0,5), HRM #80 (phép còn lại được âm).
2. **Dò toàn bộ màn**: `python3.14 do-man.py --fe … --api … --menu menu-an-<cty>.json --email … --password … --out kq.json`
   với ≥ 3 tài khoản (admin, trưởng phòng, nhân viên), chạy NỐI TIẾP (API `php -S` ít worker). LỖI phải 0.
   403 ở màn danh mục không khai quyền trên menu (vd danh mục Dự án của presale) — đối chiếu DB cũ: nếu trước đây cũng không
   ai có quyền và bảng rỗng thì là hành vi cũ, không phải lỗi nâng cấp.
3. **Luồng ghi e2e** — lấy từ danh sách bảng có ghi 30 ngày. Toyota: đơn nghỉ (tạo → popup trùng đăng ký cơm → TP duyệt →
   NSHC duyệt → thông báo), cơm cá nhân (huỷ/đăng ký lại), tra soát công (tạo → duyệt → job tính công), phân ca (sửa → lưu,
   lịch ca ngày đã qua giữ nguyên).
4. Tài khoản test: đặt mật khẩu tạm trên DB LOCAL (không bao giờ đổi `namdangit@gmail.com`); đăng nhập Playwright qua
   API + `localStorage.access_token` (trang `/login` headless hay kẹt spinner).

Khác hành vi đã gặp (báo user quyết, không tự sửa): gop_db bật lại chặn "Ngày bắt đầu phân ca không được là ngày quá khứ"
(commit `5392c0a67e`) — code cũ Toyota tạm bỏ; sửa bảng phân ca cũ phải đổi ngày bắt đầu sang hôm nay.

## 4. PROD (khi user duyệt giờ) — script thật đã chạy cho Toyota: plan.md Phase 2
0. **Trước giờ dừng**: đẩy code lên `gop_db`; FE checkout `gop_db` + `yarn install --frozen-lockfile` + build ra thư mục riêng
   (`NUXT_BUILD_DIR=<client>/.nuxt-gop yarn run build`, ~7 phút) trong khi web cũ vẫn chạy ⇒ giờ dừng chỉ còn ~7 phút.
   `/var/www/<cty>` và `shared/` thuộc root ⇒ file tạm để ở `~/<cty>-gopdb/`, build để trong thư mục client.
   User DB của cổng chỉ có quyền trên DB của nó ⇒ backup/tạo DB sao lưu/đọc `hrm_erp_gop` dùng user `hrm_tpe`;
   chạy artisan bằng `DB_USERNAME=hrm_tpe DB_PASSWORD=… php7.4 artisan …` (biến môi trường thắng `.env`, không sửa `.env` cổng;
   kiểm trước bằng tinker in `config('database.connections.mysql.username')`). KHÔNG `set -e` cùng `| grep -v` (grep không ra dòng ⇒ thoát giữa chừng).
1. Báo trước; `artisan down` cổng; dừng worker của cổng; xả `jobs`.
2. Backup DB cũ (giữ nguyên để rollback) + thư mục code (commit đang chạy).
3. Tạo DB mới `<db>_gop` trên hrm-db, nạp dump DB cũ; `.env` trỏ DB mới; checkout `gop_db`, `composer install`.
4. `gopdb:nang-cap-cong-ty` → đọc CSV → quyền (2.4) → menu (2.5) → build FE → `route:cache`.
5. Restart worker; trả cron; `artisan up`; dò màn web thật (`do-man.py --token-file`, token tạo bằng tinker `auth('api')->login($u)` —
   không đổi mật khẩu ai); xem `laravel.log`, `jobs`, `failed_jobs`; chạy 1 lệnh cron (`calc:timesheet`).
   Lưu ý: TK trong `MenuSettingService::ALWAYS_FULL_ACCESS_EMAILS` (namdangit) luôn thấy đủ menu — đừng tưởng menu ẩn hỏng.
   So `schedule:list` cũ ↔ mới: gop_db thêm ~28 lệnh định kỳ; lệnh đụng thiết bị thật (`timesheet:remove-left-from-machines`
   xoá mã NV nghỉ việc trên máy khuôn mặt/máy cơm) phải `--dry-run` xem trước và báo user.
**Rollback**: `.env` trỏ lại DB cũ, checkout commit cũ, `composer install`, build FE cũ, restart worker.
Dữ liệu phát sinh trong lúc chạy gop_db sẽ không có ở DB cũ ⇒ quyết rollback càng sớm càng tốt.

## 5. Bẫy đã trả giá
- `CREATE TABLE … LIKE` từ mẫu lỗi 1067 (`DEFAULT '0000-00-00'`) ⇒ DDL chép từ mẫu chạy ở `sql_mode=''` (lệnh đã làm).
- Migration `backfill_created_by_on_nations` lỗi vì `nations` là KEEP_ERP ⇒ thay `nations` bằng cấu trúc ERP trước khi migrate.
- `notifications.notifiable_id` là `employee_infos.id` (notifiable = `EmployeeInfo`), KHÔNG phải `employees.id` — đừng join nhầm rồi tưởng thông báo gửi sai người.
- Màn tải chậm khi đang chạy `do-man.py` song song (API `php -S` chỉ vài worker) — đừng kết luận "không có nút" khi chưa chờ đủ.
- Chạy `mysqldump`/`CHECKSUM` qua `xargs` quá dài ⇒ dùng script Python so từng bảng.
