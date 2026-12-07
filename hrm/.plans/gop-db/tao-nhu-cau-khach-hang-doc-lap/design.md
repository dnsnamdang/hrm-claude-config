# Tạo nhu cầu khách hàng độc lập (không qua meeting) — Tóm tắt

Spec đầy đủ: `docs/superpowers/specs/gop-db/2026-12-02-tao-nhu-cau-khach-hang-doc-lap-design.md`

- **Mục tiêu:** nút Thêm mới ở màn Nhu cầu khách hàng (`/assign/customer-demands`), tạo nhu cầu không cần meeting;
  nhu cầu này đi qua mọi luồng nhu cầu sẵn có (hạn/tự đóng/cảnh báo, bàn giao, đóng, Dự án TKT, Báo giá, 3 báo cáo).
- **2 biến thể form** theo cấu hình cổng `.env CUSTOMER_DEMAND_FORM=tpe|toyota`: TPE chọn 1 Nhóm ngành; Toyota chọn Loại xe
  (`vehicle_brands`) + SĐT + Địa chỉ. Toyota còn chạy code cũ — bật khi chuyển lên `gop_db`.
- **Lưu:** chung bảng `meeting_investment_demands`, `meeting_id` cho phép NULL + cột riêng (KH, liên hệ, người phụ trách gốc,
  công ty, tỉnh, mốc tính hạn, loại xe, ghi chú). Mọi chỗ INNER JOIN meeting đổi sang LEFT JOIN + COALESCE.
- **Hàng hoá (chỉ Toyota):** chọn nhiều hàng + SL dự kiến (không bắt buộc), bảng `customer_demand_products`; sang Báo giá
  qua nút "Lập báo giá" trên dòng nhu cầu và khi chọn nhu cầu trong form Báo giá.
- **Nhãn:** "Kinh doanh chủ trì" (giữ như màn danh sách).
- **Quyền:** không thêm quyền — ai vào được màn danh sách là thêm được.
- **Thời hạn:** TPE = N của lĩnh vực; Toyota = N chung theo công ty (`general_regulations.vehicle_demand_due_days`). Tính từ ngày tạo.

## Quyết định đã chốt
Xem bảng Q1–Q9 trong spec (user chốt 02/12/2026).

Người phụ trách: @dnsnamdang

## Bổ sung sau khi làm (03/12/2026, user chốt)
- Q12–Q13: hàng hoá chỉ Toyota; sang Báo giá qua nút "Lập báo giá" + khi chọn nhu cầu trong form Báo giá.
- Nút "Tạo mới" (theo skill button-convention, không dùng "Thêm mới"); nhãn người phụ trách giữ "Kinh doanh chủ trì".
- Tạo mới: KH phải trong phạm vi xem của người tạo; chọn Kinh doanh chủ trì khác mình cần quyền Bàn giao (assign.nhu_cau_khach_hang.assign).
- Ô chọn nhu cầu ở Báo giá lọc theo 5 cấp phạm vi xem màn danh sách; include_id phải cùng KH; lưu BG đổi sang nhu cầu ngoài phạm vi ⇒ 422 (đổi hành vi TPE — báo QA).
- Nhu cầu meeting KHÔNG dùng cột company_id riêng (BaseModel tự điền) — biểu thức CustomerDemandSql rẽ nhánh theo meeting_id.
- Báo cáo Phát triển KH thị trường: lọc loại/trạng thái meeting ⇒ loại nhu cầu độc lập; chỉ tiêu Giá trị cộng giá trị nhu cầu độc lập.

## Hồ sơ con (04/12/2026)
- `app-cskh-truoc-ban/` — mockup app phân hệ CSKH trước bán (nhu cầu + báo giá + khách hàng, TPE/Toyota). Chưa code.
- `danh-muc-nguon-khach-hang/` — danh mục Nguồn khách hàng + trường bắt buộc trên nhu cầu độc lập. Thiết kế, chưa code.
- `rang-buoc-dang-ky-cham-soc/` — (05/12) 1 KH chỉ 1 Kinh doanh chăm sóc trong thời gian đăng ký; KD khác tạo nhu cầu bị chặn kèm câu báo. Thiết kế, còn tồn R1–R5.
- `cau-hinh-danh-muc-web/` — (05/12) plan Đợt 1: danh mục Nguồn KH + cấu hình Mức ưu tiên chăm sóc + nhóm menu Thiết lập (web). Lộ trình 4 đợt ở `app-cskh-truoc-ban/plan.md`. Chưa code.
