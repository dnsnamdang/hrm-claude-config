# Danh mục chi phí phải trả — design (tóm tắt)

**Người phụ trách:** @khoipv · Nhánh: `develop` (checkout từ `gop_db`) · Spec chi tiết: `docs/superpowers/specs/gop-db/2026-12-02-payable-costs-design.md`

## Mục tiêu
Port màn ERP `CostsController` lối `?kind_of=1` (menu Danh mục › Mua hàng — lối duy nhất còn sống; dòng "Danh mục chi phí bán hàng"
ở menu Kế toán đã bị comment) sang HRM `/purchase/payable-costs`.
Cùng bảng `costs` với màn đã port "Dịch vụ sửa chữa và chi phí khác" (`kind_of=2`, `/customer-care/costs`).

## Quyết định (user chốt 02/12/2026)
- Xóa / Khóa **như màn DV sửa chữa**: xoá cứng chỉ khi Hoạt động + chưa dùng ở 61 bảng tham chiếu `costs.id` (`Cost::USAGE_REFERENCES`)
  + không phải 2 chi phí hệ thống ("Chi phí đi lại" / "Chi phí vận chuyển"); Khóa/Mở khóa là thao tác riêng (ERP: Xóa đã dùng thì thành Khóa).
- **Giữ đủ cột như ERP** (kể cả Kiểu / ĐM giảm giá / % Tính giá vốn — 3 cột chỉ có nghĩa với kind_of=2).
- Như các màn Danh mục Mua hàng: không phân quyền theo cấp, có Import + Xuất Excel + Lịch sử + Cấu hình cột; ERP không có In → không thêm.
- Quyền: dùng lại mã ERP `accounting.danh_muc_chi_phi.manage` (thêm `hrm`), gate cả xem như ERP.
- Danh mục toàn hệ thống (bảng `costs` không có `company_id`), ĐM giảm giá đọc `company_costs` của công ty đang làm như ERP.
- BE: KHÔNG sửa code màn CSKH — `PayableCostService extends CostService` (dùng lại `destroy()` / `changeStatus()` + entity `Cost`).
