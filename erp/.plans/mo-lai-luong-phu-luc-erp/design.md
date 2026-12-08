# Design — Mở lại luồng lập phụ lục trên ERP (gop_db)

## Bối cảnh
Commit `b31e15df50` (07/12, Tri Lee) chặn lập mới **báo giá / hợp đồng bán / phụ lục** trên ERP,
chuyển sang HRM, bằng middleware `productMovedToHrm` + ẩn nút ở danh sách/hành động.
Commit `2a9721c7d4` (07/12, dnsnamdang) đã **mở lại Quyết toán hợp đồng** vì HRM chưa có màn thay thế
(màn `/assign/settlement_contract` của HRM là quyết toán CÔNG KHOÁN, không phải quyết toán hợp đồng).

Nay **user chốt 08/12/2026: mở lại CẢ luồng phụ lục** (bổ sung / giảm / điều khoản / HĐ nguyên tắc)
trên ERP cùng lý do — HRM chưa có màn lập phụ lục thay thế. **Báo giá và lập HĐ mới vẫn chặn như cũ.**

## Quyết định đã chốt
- Mở lại **toàn bộ** loại phụ lục mà commit đóng đã gộp chung target `contract-annexes` (user chọn "Mở lại cả luồng phụ lục", không chỉ bổ sung/giảm).
- Chỉ làm trên nhánh **gop_db** (block chỉ tồn tại ở gop_db; develop_02 không có).
- Giữ nguyên cơ chế middleware cho báo giá/HĐ/WR-contract — chỉ gỡ phần phụ lục.

## Cơ chế đóng (3 lớp) → cách mở
1. **Middleware** `productMovedToHrm:contract-annexes` trên 20 route create/store phụ lục → gỡ sạch.
   + 4 route phụ lục bảo hành dùng chung target `wr-contracts` (WarrantyRepairContractAdditionAnnex,
     WarrantyRepairContractAnnex create/store) → gỡ middleware riêng 4 route này, GIỮ route tạo HĐ bảo hành.
2. **Nút "Lập phụ lục…"** bị thay bằng comment ở 8 nơi → khôi phục code nút gốc (lấy từ `-` lines của b31e15df50).
3. **Hằng số** `'contract-annexes'` trong `TARGETS` + `SALE_DOC_TARGETS` của middleware → xoá (không route nào dùng).
