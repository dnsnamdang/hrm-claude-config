# Sắp lại menu phân hệ CSKH trước bán + Bán hàng (04/12/2026)

Người phụ trách: @dnsnamdang · Nhánh: `gop_db` (hrm-client) · Commit `df1cdc1ed`

## Yêu cầu (user 04/12/2026)
- CSKH trước bán: bỏ Nhiệm vụ / Vấn đề; xếp cấp 1: Tổng quan / Nhu cầu khách hàng / Dự án TKT / Yêu cầu tính giá bán / Báo giá / Báo cáo / Danh mục; chuyển "Kế hoạch thị trường" về đây.
- Bán hàng: bỏ menu hợp đồng ERP cũ, đưa hợp đồng thành cấp 1; cấp 1: Tổng quan / Hợp đồng bán hàng / Hợp đồng nguyên tắc bán hàng / Hợp đồng Dịch vụ / Yêu cầu / Kế hoạch / Báo cáo / Danh mục / Thiết lập.

## Quyết định đã chốt (hỏi user)
1. **Yêu cầu giải pháp** — giữ, đứng sau Dự án TKT.
2. **Nhu cầu khách hàng** — DỜI HẲN từ phân hệ Meeting (bỏ khỏi `meeting.js`).
3. **Kế hoạch thị trường** = KH phát triển thị trường (Theo NV / PB / Công ty) + Phiếu phân chia thị trường (Theo PB / NV); bỏ khỏi Bán hàng › Kế hoạch; đặt giữa Báo giá và Báo cáo (`hubGroup: 'Kế hoạch thị trường'`).
4. **Bán hàng không giữ báo giá** — chuyển hết sang CSKH trước bán: nhóm "Báo giá" = Danh sách báo giá + Yêu cầu sửa chữa - bảo hành + Phiếu cung cấp thông tin làm báo giá + Danh sách báo giá dịch vụ SC-BD-BT. Mục báo giá ERP cũ chưa có màn bỏ.
5. **Hợp đồng bán đầu kỳ** giữ (vào Hợp đồng bán hàng); **Biên bản giao nhận hàng hoá** vào Hợp đồng bán hàng.
6. **Phê duyệt** bỏ khỏi Bán hàng. Màn `/assign/contracts/pending-approval` không còn mục menu nào ⇒ giữ chặn URL FE bằng mục ẩn `ROUTE_ONLY_ITEMS` trong `sale.js` (`isShow: false` + 3 mã duyệt HĐ dự án TKT).
7. **HĐNT bán hàng** — làm luôn trên gop_db; nhóm tạm giữ 2 mục mờ (Danh sách HĐNT, Phụ lục bổ sung) tới khi merge nhánh `gop_db-hop-dong-nguyen-tac`.
8. "Quy chế - Thiết lập" đổi tên nhóm thành "Thiết lập".

## Ảnh hưởng
- Nhãn/vị trí đổi ⇒ `menuKey` đổi ⇒ cấu hình bật/tắt cũ ở "Cài đặt phân hệ" của các mục này mất hiệu lực.
- Merge nhánh HĐNT sẽ xung đột nhỏ ở `sale-hub.js` (khối HĐNT + khối Phê duyệt đã bỏ).
