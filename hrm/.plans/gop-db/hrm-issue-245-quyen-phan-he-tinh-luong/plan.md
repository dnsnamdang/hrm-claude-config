# Phân hệ Tính lương không kiểm quyền — user không có quyền vẫn xem được hết (issue HRM #245, ISS-202612-0143) — @cuong61n

Nguồn: issue https://hrm.eteksofts.com/assign/issues?open_issue=245 (Đào Thị Thúy tạo 09/12 10:10 từ tin nhắn chị Thu Huyền, ưu tiên critical, hạn 09/12 17:30). Nhánh `gop_db`.

## Phase 1 — Điều tra (09/12)

- [x] 09/12 Đọc issue + tin gốc + ảnh đính kèm trên prod: user **Nguyễn Đình Ninh** (id 242, ninhnd.cshn, TPE) mở được `/payroll/policy/salary/edit/17` (Sửa mẫu bảng tính thu nhập, có nút LƯU / NGỪNG ÁP), Thành phần tính thưởng, Đề xuất định mức thưởng P3.
- [x] 09/12 Kiểm quyền thật trên prod bằng tinker `CurrentPermission::listFor(242, 1)`: 191 quyền, **0 quyền `payroll.*`**, không nhóm quyền nào khớp các nhóm menu Tính lương ⇒ user đúng là không có quyền.
- [x] 09/12 Gốc lỗi (đã lần tới code, prod đang ở commit f94578b5f = HEAD gop_db local):
  - BE `Modules/Payroll/Routes/api.php`: gần như mọi route (mẫu bảng lương, P3, thu nhập khác, khấu trừ khác, các thành phần khác, tạm ứng, bảng lương, tổng hợp, phân công, chia thưởng, thành phần thưởng, dashboard, báo cáo…) **không gắn `checkPermission`**, controller cũng không kiểm. Chỉ có `salary-compositions` index và `payment/*` là có gate. Log nginx prod 09/12 10:04 cho thấy các API này trả 200.
  - FE `components/menu.js`: các mục Tính lương gate bằng `groups` (tên nhóm quyền) — Topbar ẩn đúng, NHƯNG `middleware/checkPermission.js` chỉ kiểm `codes` + `isShow`, **bỏ qua `groups`** ⇒ gõ/dán thẳng URL là vào được. Vài mục không gate gì: Tổng quan, Thành phần tính thưởng, Bảng tính thu nhập (`groups` bị comment), Báo cáo.
- [x] 09/12 User chốt: FE kiểm quyền vào màn giống cách đang ẩn menu (theo `groups`) để không vào được bằng link.

## Phase 2 — FE chặn vào thẳng bằng link (09/12)

- [x] 09/12 `hrm-client/middleware/checkPermission.js`: thêm kiểm `groups` y điều kiện `Topbar.showMenuChild` (`group.includes(permission.group)`), khớp mục menu theo prefix dài nhất (cùng cách `isPathHidden`) để chặn cả màn con `/payroll/policy/salary/edit/17`, `/add`… → không đạt thì về 404. Chỉ tác động mục khai `groups` (11 mục Tính lương); `codes`/`isShow` giữ nguyên khớp đúng link. Kiểm: `node --check` cú pháp OK.
- [x] 09/12 Test Playwright local (API :8003 + client gop_db) 2 tài khoản × 11 màn × 2 cách vào (tải thẳng URL + chuyển trang trong SPA): `manhnv.kd1` (25 quyền, không có nhóm Tính lương) → 9 màn có `groups` (kể cả `/payroll/policy/salary/edit/1`) về 404, Tổng quan + Bảng tính thu nhập vẫn mở; `namdangit` (có nhóm) → mở đủ 11 màn. Kết quả 44/44 PASS.
- [x] 09/12 Commit `666134d3d` hrm-client nhánh `gop_db` (làm qua worktree tạm từ origin vì worktree chung đang chậm 29 commit + có file sửa dở của phiên khác), đã push origin/gop_db.
- [x] 09/12 Đã deploy prod TPE bằng `~/build_tpe.sh`: client `666134d3d` (đã ghi `last_deployed_client_commit`), pm2 `hrm-client-tpe` online, `/login` trả 200. API cùng lượt được kéo lên `d160da999` (commit giữ hàng của người khác trên gop_db). Chưa test bằng tài khoản thật trên prod (không có mật khẩu user không quyền).
- [ ] Còn hở (chưa làm, chờ user): mục menu không gate gì (Tổng quan, Thành phần tính thưởng, Bảng tính thu nhập — `groups` bị comment, Báo cáo) và BE `Modules/Payroll/Routes/api.php` chưa gắn `checkPermission` (gọi API trực tiếp vẫn ra dữ liệu).
