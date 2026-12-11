# Import hồ sơ nhân sự số lượng lớn — @cuong61n

Nhánh code: `fix/import-hsns-so-luong-lon` (tách từ `origin/gop_db`, worktree `HRM/worktrees/import-hsns-api`).
File chính: `Modules/Payroll/ExcelImports/EmployeeImport.php`, `EmployeeRelationshipImport.php`.

## Phase 1 — Tăng tốc + sửa lỗi import (10/12/2026)

### Đo bản gốc
- [x] 10/12/2026 — Dựng bộ đo gọi API thật trong 1 giao dịch rồi hoàn tác (cả kết nối `mysql_tpe` của bảng Cơm). Bản gốc: 3 người 1,6s / 381 query; **200 người 28,9s / 24.218 query (~121 query/người)**, CPU 17,4s — trên prod (giới hạn 30s CPU, nginx 60s) chỉ chịu được ~150–200 người.

### Lỗi phát hiện khi đo
- [x] 10/12/2026 — Sheet Thân nhân đọc theo giá trị ĐÃ ĐỊNH DẠNG ⇒ ô ngày kiểu Date (file mẫu đang dùng) ra chuỗi `12-10-70` / `2021-05-10 0:00:00`, không parse được ⇒ ngày sinh, ngày cấp, thời điểm giảm trừ của thân nhân lưu NULL.
- [x] 10/12/2026 — `EmployeeRelationshipImport::validateRow` còn sót `dd()` khi CCCD thân nhân sai ⇒ request chết giữa chừng.
- [x] 10/12/2026 — Bảng Cơm (`rice_employee_infos`) ghi qua kết nối `mysql_tpe` nằm ngoài transaction của import.

### BE
- [x] 10/12/2026 — Tra danh mục (công ty, phòng ban, bộ phận, chức vụ, chức danh, tỉnh, xã, ngân hàng, chi nhánh, loại HĐ) nhớ theo giá trị (`lookup()` + `find*()`), mỗi giá trị query 1 lần / lượt import. Người quản lý trực tiếp KHÔNG nhớ tạm (có thể là NV vừa import ở dòng trên); ô trống thì null, không query `where … is null`.
- [x] 10/12/2026 — Băm mật khẩu mặc định 1 lần, logo 1 lần; sinh mã: danh sách công ty + MAX số thứ tự đọc 1 lần rồi cộng dồn theo `ssn` vừa lưu (`trackSavedSsn`) — kết quả mã giống hệt bản cũ (đối chứng 200 / 5 / import lại).
- [x] 10/12/2026 — Sheet Thân nhân: chỉ nạp đúng sheet 2, đọc giá trị gốc ⇒ ngày lưu đúng; số dòng báo lỗi = dòng thật; bỏ khai `1 => relationshipImport` trong `sheets()` + `setRows()` không validate ⇒ hết lỗi lặp 3 lần; file chỉ 1 sheet không còn lỗi 400. Thân nhân tra email → id 1 query cho cả sheet.
- [x] 10/12/2026 — Bỏ `dd()`; nâng `set_time_limit(600)` + `memory_limit` lên 1024M (chỉ nâng) ngay trong constructor (128MB vỡ ngay lúc thư viện đọc file 1.000 dòng).
- [x] 10/12/2026 — Sửa lấy nhầm bản ghi trùng tên: bộ phận (hồ sơ + công tác) lấy trong đúng phòng ban như bước validate; chi nhánh NH (TK + ủy quyền) lấy trong đúng ngân hàng.
- [x] 10/12/2026 — Đo (Mac local, gọi API thật, hoàn tác): 200 người 28,9s → **3,6s** (24.218 → 7.041 query); 1.000 người **16,6s** (bản cũ vỡ 128MB); 3.000 người 53–79s (CPU 25–27s — quá mốc nginx 60s trên prod); 1.000 dòng có 100 dòng lỗi: 1,75s, 28 query. Phần còn lại ~35 query/dòng nằm ở hook model `EmployeeInfo` (Cơm, log, thứ tự chức vụ) — hàm dùng chung, chưa động.

### Test
- [x] 10/12/2026 — Test đối chứng bản gốc ↔ bản sửa, 15 tình huống (hợp lệ, lỗi NS, CCCD thân nhân sai, lỗi quan hệ, 1 sheet, quản lý ở dòng trên, trùng email, mã chấm công nhập tay, chỉ trường bắt buộc, ngày dạng chữ, thân nhân email lạ + 2 thân nhân, trùng tên danh mục, sai công ty, import lại ×2): dữ liệu ghi ra GIỐNG HỆT trừ đúng các chỗ sửa lỗi ở trên.
- [x] 10/12/2026 — Test e2e Playwright màn Hồ sơ nhân sự › Import Excel (API bản sửa :8011 chạy đúng giới hạn prod 30s / 128MB / 2MB, client :3011) — spec `e2e/tests/import-hsns/import-hsns.spec.ts`, **7/7 đạt**: hợp lệ + thấy trên danh sách, lỗi NS đúng dòng 4/6, CCCD thân nhân sai báo lỗi, lỗi thân nhân không lặp, file 1 sheet, import lại, **1.000 người + 1.000 thân nhân 20,8s** qua giao diện. Đối chiếu DB: 1.005 hồ sơ / tài khoản / thân nhân (đủ ngày sinh) / dòng Cơm, không trùng mã chấm công; log API không lỗi mới. Đã dọn sạch dữ liệu test ở DB local.

## Deploy (11/12/2026)
- [x] 11/12/2026 — Lint + chạy thử 3 tình huống bằng PHP 7.4 (toyota ghim 7.4): đạt. Commit `f53f9a2e7`, rebase lên `origin/gop_db` (34 commit mới, không đụng file import), push `gop_db`.
- [x] 11/12/2026 — **Deploy PROD TPE** (hrm.eteksofts.com): chỉ BE — `git pull --ff-only` `/var/www/tpe/hrm-api` (chỉ thiếu đúng commit này, không migration/route) + `queue:restart`. opcache `validate_timestamps=1` nên php-fpm tự nhận file mới.
- [x] 11/12/2026 — **Deploy PROD Toyota** bằng `~/build_toyota.sh` (kéo đủ `gop_db`, toyota chậm 68 commit BE / 58 commit FE của cả team): migrate 4 migration OK, `route:cache`, `permission:catalog-sync`, `queue:restart`; BE ở `f53f9a2e7`. Build FE: xem dòng dưới.

### Còn tồn (chưa sửa, chờ user)
- Import lại hồ sơ có cột Mã chấm công trống ⇒ sinh mã chấm công MỚI mỗi lần (bản cũ cũng vậy).
- Route `payroll/other_incomes/importExcel` không gắn `checkPermission` — ai đăng nhập cũng gọi được import hồ sơ (route `human/employee_infos/importExcel` có quyền nhưng trỏ hàm không tồn tại).
- Bảng Cơm ghi qua kết nối `mysql_tpe` ngoài transaction ⇒ import lỗi giữa chừng còn sót dòng Cơm.
- > ~2.000 người/lần: cần chạy nền (queue + FE xem tiến độ) vì nginx prod cắt ở 60s; file mẫu nặng ~0,4MB + ~0,3MB/1.000 dòng, giới hạn upload prod 2MB.
