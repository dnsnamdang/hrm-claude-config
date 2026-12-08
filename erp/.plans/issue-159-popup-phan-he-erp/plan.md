# Popup "Chọn phân hệ làm việc" bên ERP: thiếu Trung tâm phê duyệt, Kho chuyển sai link (HRM issue ISS-202612-0057 / #159) — @cuong61n

Nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=159 — Đào Thị Thúy báo 16:10 04/12, kèm ảnh màn ERP `erp.eteksofts.com/admin/warehouse/warehouse_imports/all`.

## Phase 1 — Điều tra

- [x] 07/12 Đọc issue trên DB prod `hrm_erp_gop` (issues id 159, tin nhắn 24762/24763, ảnh files id 22610). Nội dung: ở ERP, popup chọn phân hệ (icon lưới trên header) (1) nhóm VĂN PHÒNG SỐ không có "Trung tâm phê duyệt"; (2) bấm "Kho" không sang đúng chỗ (vẫn ở ERP › Danh sách phiếu nhập kho).
- [x] 07/12 Nguyên nhân: popup ERP khai cứng danh sách ở `TanPhatDev/resources/views/layouts/topheader.blade.php` (`$switcher_groups`, origin/gop_db) và chưa cập nhật theo `hrm-client/components/subsystems.js`:
  - HRM thêm phân hệ `approval-center` (Trung tâm phê duyệt, đứng đầu nhóm Văn phòng số, home `/approval-center/inbox`) ngày 16/11 → ERP chưa thêm.
  - HRM bật phân hệ Kho trong HRM từ 19/10 (`/warehouse/dashboard`) và Vận chuyển từ 23/10 (`/transport/dashboard`) → ERP vẫn trỏ `erp` = `/admin/warehouse/warehouse_imports/all` và `/admin/warehouse/delivery_trips/all`.
  - Chưa nhánh nào của ERP sửa (git log -S trên mọi nhánh rỗng).

## Phase 2 — Sửa (TanPhatDev, nhánh gop_db)

- [x] 07/12 User đồng ý sửa cả Kho lẫn Vận chuyển. Pull ff-only TanPhatDev lên origin/gop_db `45d6b4011e` rồi sửa `resources/views/layouts/topheader.blade.php`: thêm "Trung tâm phê duyệt" đầu nhóm VĂN PHÒNG SỐ → HRM `/approval-center/inbox`; Kho → HRM `/warehouse/dashboard`; Vận chuyển → HRM `/transport/dashboard` (mở tab mới như các phân hệ HRM khác). Thêm `public/images/icon-hrm/icon_approval_center.svg` (copy từ hrm-client `assets/images/`).
- [x] 07/12 Kiểm: `php -l` sạch; chạy khối `$switcher_groups` bằng php CLI → thứ tự + link đúng như trên. Chưa mở thử trên trình duyệt.
- [x] 07/12 Đã commit `6d3121448e` + push lên TanPhatDev origin/gop_db.
- [ ] Deploy ERP prod rồi báo lại issue #159.
