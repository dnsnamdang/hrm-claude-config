# Chặn lập mới báo giá / hợp đồng bán / phụ lục trên ERP — chuyển sang HRM

Repo `TanPhatDev`, nhánh `gop_db`.

## Ngày 07/12/2026 (@junfoke)
- [x] 07/12/2026 — Chặn 65 route tạo báo giá (thường, hãng, dự án, dịch vụ, thanh lý, Tất cả báo giá), hợp đồng bán (thường, hãng, hãng ZT, dự án, dịch vụ, nguyên tắc +ZT, thanh lý), phụ lục HĐ bán (12 loại, 24 route), quyết toán hợp đồng, báo giá / HĐ / phụ lục sửa chữa bảo hành, API CRM tạo BG / HĐ hãng. Dùng lại middleware `productMovedToHrm`, chạy trước kiểm quyền: mở trang tạo trả 403 "Chức năng đã chuyển sang HRM" + nút "Mở trên HRM" (báo giá → `/assign/quotations/create`, hợp đồng → `/assign/contracts/create`, phụ lục → `/assign/contract-annexes`, quyết toán → `/assign/settlement_contract/create`, SC-BH → màn sửa chữa bảo hành HRM); POST / AJAX trả 403 JSON.
- [x] 07/12/2026 — Ẩn nút trên giao diện ERP: "Tạo mới" ở màn danh sách, "Sao chép báo giá", "Lập hợp đồng", "Lập phụ lục bổ sung/giảm", "Quyết toán hợp đồng"; popup "Lập đơn hàng, hợp đồng" chỉ còn "Tạo đơn hàng" và chỉ hiện khi còn lập được đơn hàng.
- Xem, sửa, duyệt, in, xuất Excel chứng từ cũ vẫn dùng. Phụ lục HĐ mua (nhập khẩu, trong nước, nguyên tắc, tổng hợp đặt hàng) và HĐ vận chuyển vẫn mở.
- Kiểm bằng request thật: trang tạo 403 kèm link HRM, lưu 403 JSON, danh sách 200; `php -l` + Blade qua. 41 file, ERP `b31e15df50` (gop_db, đã push).
- Deploy: pull rồi `php artisan route:clear && php artisan view:clear` (server có `route:cache` thì cache lại).
