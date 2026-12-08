# Chuyển cổng Toyota Sông Lam (hrm.toyotasonglam.info) từ nhánh `tpe` sang `gop_db` — @cuong61n

Không có task Redmine. Toyota KHÔNG dùng ERP → không gộp dữ liệu ERP, chỉ cần đủ cấu trúc bảng ERP để code gop_db chạy.

## Phase 0 — Khảo sát (07/12/2026)
- [x] 07/12 Hiện trạng server (`ssh hrm-prod`, chỉ đọc): api `tpe` `27432a213` (28/08), client `tpe` `eed37cc37`, DB `hrm_toyota` trên hrm-db, PHP 7.4 (cron `php7.4`, 3 worker supervisor toyota-*), `ERP_URL` trống, `DB_*_SECOND` trống
- [x] 07/12 Code: commit Toyota đang chạy đã nằm trọn trong `origin/gop_db` (`git log gop_db..27432a213` = 0) → không mất tính năng riêng Toyota
- [x] 07/12 DB: `hrm_toyota` 638 bảng / 158MB / 152 nhân viên; so với `hrm_erp_gop` (DB gộp PROD TPE, 2.032 bảng): 638/638 bảng đều có; chỉ 9 cột Toyota có mà DB gộp không có (companies.company_id/department_id/part_id/hamlet, roles.department_id/part_id đều rỗng; role_has_permissions.company_id 1 giá trị; failed_jobs.uuid, nations.code bảng rỗng); 31 cột khác kiểu đều là nới rộng; 12 cột NOT NULL không default chỉ ở 2 bảng rỗng (moving_norms, nations)
- [x] 07/12 Migration: Toyota chưa chạy **373** migration của repo gop_db, nhiều cái BIẾN ĐỔI dữ liệu (đổi mã P3 lương, clone configs theo công ty, convert lead_ids, quyền…) → KHÔNG được bê nguyên structure `hrm_erp_gop` rồi đổ dữ liệu cũ vào; phải chạy migrate tiến trên dữ liệu Toyota
- [x] 07/12 Bảng tách: code gop_db đọc `hrm_groups`, `hrm_scopes`, `hrm_print_templates`, `hrm_contracts*`, `hrm_settlement_contract*`, `hrm_module_mappings` → bảng Toyota cùng tên gốc phải đổi tên `hrm_*`, bảng tên gốc tạo rỗng theo ERP
- [x] 07/12 PHP: lint 8.522 file gop_db bằng PHP 7.4 sạch; composer.lock đổi 303 dòng → bắt buộc `composer install`
- [x] 07/12 Menu: gop_db đọc ẩn/hiện phân hệ từ `menu_settings` (không đọc `master_settings.use_erp` cũ) → phải seed danh sách ẩn cho Toyota, không thì hiện đủ 24 phân hệ ERP

## Phase 1 — Diễn tập trên local (07/12/2026)
- [x] 07/12 Dump `hrm_toyota` (chạy mysqldump trên hrm-prod rồi scp, đã xoá file tạm) + `hrm_erp_gop --no-data`; dựng `toyota_src` (gốc), `toyota_gop2` (đích), `toyota_old` (so hồi quy)
- [x] 07/12 Viết lệnh `gopdb:nang-cap-cong-ty` (hrm-api nhánh `tool/gopdb-nang-cap-cong-ty`, CHƯA commit): chuan-bi (đổi tên 5 bảng tách → `hrm_*`, thay `nations` bằng cấu trúc ERP, tạo rỗng 1.144 bảng ERP) → migrate lặp (tự bù cột/bảng ERP thiếu; 2 migration chỉ đụng bảng ERP rỗng ghi "đã chạy") → doi-chieu (+134 cột, +64 chỉ mục, +4 bảng, sửa 74/76 cột khác kiểu ở STRICT) → kiem: 0 migration chờ, thiếu 0 bảng/0 cột. Chạy ~24s
- [x] 07/12 Quyền theo runbook RBAC: `rbac:convert` (dry-run dừng 2 lần → bổ sung 2 tên cũ vào `legacy` của `master_data.khach_hang.view`, 2 tên vào `dropped_legacy.php` [file dùng chung, chờ hỏi trước khi push]; thêm `scope-decisions-toyota.csv`) → exit 0, mat-do-bit-ro 0, chenh-lech-khac 0, B.4b 0/0/0, grant-role-name-codes +7 verify lệch 0, catalog-sync dry-run 0
- [x] 07/12 Menu: script `tinh-menu-an.mjs` → ẩn 96 `menu_key` (18 phân hệ ERP ẩn hẳn), giữ 245 màn (`menu-an-toyota.json`); ghi `menu_settings`
- [x] 07/12 Hồi quy cron (6 lệnh) code cũ `toyota_old` ↔ code mới `toyota_gop2`: khác biệt đều giải thích được — tên "Lương P3"→"Định mức thưởng P3", vai trò `TSLC_`, `department_lead_id` 161→147 / 179→537 (đã đối chiếu: đúng người, đổi sang id nhân viên), LVKDNB→LVCTKD; công nghỉ đơn #802/#812 0,5→1 = #9867 (tính theo BUỔI ca, commit 8d9c7736b8 — đúng); phép còn lại âm 3 NV = HRM #80 (commit 797c7e10fb — có chủ đích)
- [x] 07/12 E2E Playwright (API :8010 + client :3010): đơn nghỉ NV tạo → popup trùng cơm → huỷ cơm → gửi → TP duyệt → NSHC duyệt → thông báo người nộp ✔; cơm cá nhân huỷ/đăng ký lại ✔; tra soát công tạo → duyệt → job CalcTimeSheet chạy ✔; phân ca sửa/lưu, lịch ca ngày cũ giữ nguyên 35.267 dòng ✔
- [x] 07/12 Phát hiện: (1) gop_db bật lại chặn "ngày bắt đầu phân ca không được quá khứ" (5392c0a67e) — Toyota cũ đang tạm bỏ → cần user quyết; (2) `.env` diễn tập chép từ TPE có `USE_COMMON_CATALOG=false` làm sơ đồ tổ chức 500 — Toyota prod để comment nên không lỗi, đã sửa local; (3) queue mặc định gop_db = `hrm` → PROD phải xả `jobs` + restart worker
- [x] 07/12 Dò màn bằng `do-man.py`: lượt 1 mở cả 245 `link_hien` (00006) → 1 lỗi sơ đồ tổ chức (do `.env` local, xem trên); lượt 2 đọc MENU THẬT theo quyền từng TK: NV 00076 89 màn ✔, TP 00127 101 màn, Admin 00006 162 màn ✔. TP: 2 màn lương (Thu nhập khác, Các thành phần khác) gọi `salary-compositions` 403 — y hệt code cũ (cùng quyền, DB cũ TP cũng không có quyền) → lỗi sẵn có, không do nâng cấp
- [x] 07/12 Menu: thêm luật ẩn mục trỏ vào phân hệ tắt (`/decision/*` bị middleware chặn với use_decision=0) → ẩn thêm "Danh mục hỗ trợ chi phí hoạt động" + "Mẫu in (Quản trị HC-NS)" (hiện trên menu mà vào 404); tổng ẩn 98 key; lệnh `--buoc=menu` không còn đòi DB mẫu
- [x] 07/12 Viết skill `.claude/skills/gopdb-nang-cap-cong-ty/` (SKILL.md + tinh-menu-an.mjs + do-man.py) [file dùng chung, hỏi trước khi push]

## Phase 2 — Chạy thật trên PROD (chờ user duyệt giờ dừng)
- [ ] Backup `hrm_toyota` + thư mục code; `artisan down`
- [ ] Dựng DB mới `hrm_toyota_gop` theo runbook (giữ nguyên `hrm_toyota` để rollback)
- [ ] api/client checkout `gop_db`, `composer install`, `.env` đổi DB, build FE
- [ ] cron/supervisor: giữ `php7.4`; bổ sung lệnh mới của gop_db nếu Toyota dùng
- [ ] Kiểm sau chuyển, `artisan up`
