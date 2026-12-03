# #12082 Quản trị › Vai trò nhân viên — popup "Quyền đang được cấp": gộp quyền, tìm/lọc, xuất Excel (@junfoke)

Nhánh `task_12082` (api + client, tách `origin/gop_db`). Lên `develop` bằng cherry-pick riêng commit (không kéo commit gop_db khác).

## Ngày 03/12/2026 (@junfoke)
- [x] 03/12/2026 — Tính năng mới #12082: popup "Quyền đang được cấp" thêm nút toàn màn hình (khuôn popup chọn hàng hoá), Thu gọn / Mở rộng tất cả nhóm phân hệ (bấm tên nhóm đóng/mở riêng), tab mặc định "Tất cả quyền hợp nhất" gộp quyền mọi vai trò mỗi quyền 1 dòng + cột "Nguồn cấp quyền" (vd `Quản lý_TPE + Giám đốc kinh doanh`), ô tìm theo tên / mã quyền (gõ không dấu), lọc Phân hệ + Loại quyền (Duyệt / Thao tác / Xem) áp cho mọi tab, nút "Xuất phân quyền" ra Excel 2 sheet (Tất cả quyền hợp nhất / Theo vai trò, dựng ở FE bằng ExcelJS — `utils/export/grantedPermissionsExcel.js`). API `effective-permissions` trả thêm `id` quyền. Tự chốt: cùng quyền khác phạm vi vẫn gộp 1 dòng lấy phạm vi cao nhất (cột Nguồn ghi phạm vi từng vai trò); vai trò đang khoá không gộp (có dòng ghi chú); Excel xuất toàn bộ không theo bộ lọc. Thử NV 11310092 (9 vai trò): 405 dòng → 330 quyền, 50 quyền nhiều nguồn; Excel 330 + 405 dòng; test BE `AdminEmployeeRoleBulkTest` 6/6.
- [x] 03/12/2026 — Push nhánh: api `dd10ce0f0`, client `70fc48396`; cherry-pick lên `develop`: api `45f1c8089`, client `05eee26fb`. Chưa chạy thử trên develop (chỉ kiểm cú pháp).

### Checkpoint — 03/12/2026 10:05
Vừa hoàn thành: #12082 lên develop.
Đang làm dở: —
Bước tiếp theo: QA test trên dev; nếu QA muốn tách dòng khi phạm vi khác nhau thì sửa lại cách gộp. Chưa lên gop_db.
Blocked:
