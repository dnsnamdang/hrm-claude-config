# Báo cáo khách hàng theo nhân viên kinh doanh — port ERP → HRM (@khoipv)

> Spec chi tiết: `docs/superpowers/specs/gop-db/2026-12-01-bao-cao-khach-hang-theo-nvkd-design.md`

- **Route FE**: `/customer-care/report/customer-care-by-employee` — menu CSKH sau bán › Báo cáo (ERP: Báo cáo CSKH).
- **API**: `customer-care/report/customer-care-by-employee` (index, filter-options, province-customers, print-list-data, export-rows,
  item-list, item-list/print-list-data, item-list/export) — chỉ đọc, gate `checkPermission:customer_care.bao_cao_khach_hang_theo_nhan_vien_kinh_doanh.view`.
- **Quyền / phạm vi**: dùng lại mã ERP (thêm platform `hrm`); Tổng cty / Công ty / Phòng ban / Bộ phận / còn lại = chứng từ mình lập (y ERP).
- **Dùng chung với màn anh em** "BC KH theo thời gian chăm sóc": service con kế thừa `CustomerCareIntervalReportService` (truy vấn,
  bộ lọc, phạm vi, cấu hình khoảng tháng). User đồng ý sửa nhẹ service màn anh em (01/12).
- **Nghiệp vụ (y ERP)**: mỗi cặp (nhân viên lập, khách) 1 dòng theo chứng từ mới nhất của nhân viên đó; cây Phòng ban (phòng hiện tại
  của người lập) ▸ Nhân viên ▸ Tỉnh/TP (của khách) ▸ Khách; cột = khoảng tháng cấu hình công ty; ô khách = ngày chứng từ.
- **Khác ERP**: Tổng cộng tính trên toàn bộ kết quả (ERP cộng trang đang xem); nhãn cột cuối + chứng từ hôm nay (sửa chung với màn anh em);
  thêm khối tổng hợp + popup bấm số + In 2 chế độ + Excel dựng ở FE; khách của 1 tỉnh tải khi bung tỉnh (hiệu năng).
