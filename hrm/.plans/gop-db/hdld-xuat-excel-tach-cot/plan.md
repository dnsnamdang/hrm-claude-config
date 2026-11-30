# Xuất Excel danh sách Hợp đồng lao động — tách cột Mã/Tên NV, thêm Thời gian HĐ từ/đến — @cuong61n

Màn: Quyết định → Hợp đồng lao động (danh sách), nút Xuất excel. Nhánh hrm-api `gop_db-main` (file blade trùng `origin/gop_db`).

## Phase 1 — BE
- [x] (30/11/2026) Tách cột "Nhân viên" thành 2 cột "Mã nhân viên" + "Tên nhân viên"; thay "Ngày bắt đầu hợp đồng" bằng 2 cột "Thời gian hợp đồng từ" (start_date) + "Thời gian hợp đồng đến" (end_date). Sửa `resources/views/exports/decision_labor_contract.blade.php`, nới colspan dòng tiêu đề/chữ ký 8→10.
  - Mã/Tên lấy từ snapshot `labor_contract_employee_info_name` ("Mã - Tên", giống cột Nhân viên trên màn), tách ở " - " đầu tiên; snapshot không có " - " thì Mã để trống, Tên = nguyên chuỗi. Local 700/700 bản ghi đúng dạng "Mã - Tên"; 13 bản ghi mã snapshot khác mã hiện tại trên hồ sơ (NV đổi mã) → file xuất theo mã lúc lập HĐ, khớp màn.
  - Đã kiểm: dựng file thật từ 5 HĐ mới nhất DB local + 1 dòng giả không có mã, đọc lại bằng PhpSpreadsheet → 10 cột đúng thứ tự, mã/tên/ngày từ–đến đúng, HĐ không thời hạn để trống cột đến.
  - Trạng thái: đã push `gop_db` commit `fd07570dd` (30/11/2026, làm ở worktree tạm từ origin/gop_db); đã deploy PROD 30/11/2026 bằng `~/build_tpe.sh` (prod HEAD = fd07570dd, blade mới đã có trên server).
