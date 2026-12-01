# Báo cáo chăm sóc khách hàng — port ERP → HRM (@junfoke)

Nhánh `feat/bao-cao-cham-soc-khach-hang` (tách `origin/gop_db` 01/12/2026), worktree `.worktrees/bc-cham-soc-kh` ở hrm-api + hrm-client.
Không có số Redmine (user giao miệng 01/12/2026, dòng "CSKH › Báo cáo › Báo cáo chăm sóc khách hàng" trên sheet theo dõi).

## Nguồn ERP
- Menu CSKH › Báo cáo › "Báo cáo chăm sóc khách hàng" → `customerCareReport.reportCustomerCare`
  (`Customercare\CustomerCareReportController@reportCustomerCare / getCustomerCareData / getCustomerCareBillDetail`,
  blade `customercare/reports/customer_care_report.blade.php`, popup `partials/modals/customerCareBillDetail`).
- Dữ liệu: bảng `customer_care_bills` (phiếu gọi CSKH: `customer_id`, `customer_care_type` 1 Sau bán hàng / 2 Sau làm dịch vụ /
  3 Nhắc bảo dưỡng, `customer_feedback` 1 Hài lòng / 2 Thiết bị / 3 NV kinh doanh / 4 NV kỹ thuật, `customer_idea`,
  `customer_rate`, `created_by`).
- Ô lọc: Công ty · Phòng ban (của NGƯỜI TẠO phiếu) · Nhân viên (người tạo) · Khách hàng. Không lọc ngày.
- Bảng: mỗi dòng 1 KH — Mã KH · Tên KH · Số lần gọi điện (bấm → popup lịch sử gọi) · Phản hồi (Hài lòng / Thiết bị /
  NV kinh doanh / NV kỹ thuật) · Tỉ lệ hài lòng / số lần. 20 dòng/trang. Không In / Excel. Không quyền.
- ⚠️ Dữ liệu: `customer_care_bills` RỖNG ở mọi DB local (gop_db_rbac, erp_dev_*). Màn tạo phiếu ERP
  (`customerCareBills.*`) không có mục menu nào trỏ tới (menu "Phiếu CSKH" ERP mở Biên bản bàn giao) ⇒ prod nhiều khả năng
  cũng rỗng. Test local bằng dữ liệu mẫu tạm, xoá sau.

## Quyết định đã chốt (user 01/12/2026)
1. **Giữ bảng phẳng theo khách hàng** như ERP, dựng trên khuôn rsum (skill report-styles): bộ lọc nổi + khối tổng hợp +
   bảng 1 cấp + popup drill + In / Xuất Excel. Không thêm lọc ngày.
2. **Sửa lỗi ERP**: ERP đếm 4 cột Phản hồi + Tỉ lệ trên TOÀN BỘ phiếu của KH (bỏ qua bộ lọc công ty / phòng / nhân viên)
   trong khi Số lần gọi theo bộ lọc ⇒ tỉ lệ có thể > 100%; popup cũng bỏ qua bộ lọc. HRM: mọi số + popup tính trên CÙNG
   tập phiếu đã lọc.
3. **Thêm mã quyền mới** `customer_care.bao_cao_cham_soc_khach_hang.view` (phạm vi 1 Bộ phận · 2 Phòng ban · 3 Công ty ·
   4 Tổng công ty), lọc theo người tạo phiếu (`owner_members`, kiểu ERP). Ô Công ty chỉ hiện với mức Tổng công ty.
4. Nhánh `feat/…` (không có số Redmine).

## Khác ERP (ghi để QA khỏi báo nhầm)
- Mục 2 ở trên (sửa lỗi đếm).
- Có quyền + phạm vi (ERP không quyền).
- Thêm khối tổng hợp, In, Xuất Excel, popup bấm từ ô Phản hồi (bộ bắt buộc của khuôn báo cáo HRM).
- Thứ tự dòng: theo Mã KH tăng dần (ERP không sắp — thứ tự tuỳ DB).
- Thêm ô lọc Bộ phận (khối Công ty / Phòng ban / Bộ phận / Nhân viên dùng chung).
