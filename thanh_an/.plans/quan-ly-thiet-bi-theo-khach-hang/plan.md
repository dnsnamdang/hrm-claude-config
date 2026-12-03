# Plan — Quản lý thiết bị theo khách hàng (màn thật)

> @khoipv · Bắt đầu 03/12/2026
> Demo: `demos/demo-quan-ly-thiet-bi-theo-khach-hang.html` · Plan demo: [../demo-quan-ly-thiet-bi-theo-khach-hang/plan.md](../demo-quan-ly-thiet-bi-theo-khach-hang/plan.md)
> Spec: [2026-12-03-quan-ly-thiet-bi-theo-khach-hang-design.md](../../docs/superpowers/specs/2026-12-03-quan-ly-thiet-bi-theo-khach-hang-design.md)

## Yêu cầu (user 03/12/2026)
- Làm màn thật từ demo, chuẩn skill + UI V2, đọc kỹ nghiệp vụ

## Phase 0 — Rà code & chốt câu hỏi
- [x] 1. Rà nguồn dữ liệu: PXK đã duyệt (`warehouse_exports.status=2`: contract_id, customer_id, company_id, export_date) → `warehouse_export_items` → `warehouse_export_lots` → `warehouse_export_serials`; dòng HĐ qua `request_product_ids` → `warehouse_export_request_products.contract_product_id`
- [x] 2. Phát hiện: (a) phía bán KHÔNG có ngày giao hàng / ký nhận (Phiếu giao hàng hiện có là phía mua); (b) NCC giao thẳng KH (`ship_method = ncc_kh`) không qua PXK → không có seri; (c) danh mục hàng đã có `products.warranty_time` + `warranty_time_unit` (chưa có ô nhập FE, DB toàn NULL); HĐ bán chưa có trường BH
- [ ] 3. Chốt câu hỏi Q1–Q8 với user

_(Task chi tiết BE/FE sẽ fill sau khi chốt thiết kế)_

## Câu hỏi đang hỏi dở (chưa trả lời)
- Thời hạn BH lấy từ đâu: danh mục hàng → tự điền dòng HĐ (sửa được) / chỉ dòng HĐ / chỉ danh mục
- Mốc tính hạn BH: ngày xuất kho / ngày nghiệm thu (BBNT) / thêm ngày giao vào PXK
- Phân quyền theo cấp: không / theo công ty bán / 3 cấp như Category
- Sửa / xóa lần BH (`is_can_delete`): chỉ người tạo / người tạo + quyền quản lý / ai có quyền ghi nhận
- Còn lại từ demo: Q2 hàng NCC giao thẳng KH (không qua PXK, không seri) · Q6 nối giao việc · Q7 thiết bị trả / đổi / thu hồi · Q8 vị trí menu

### Checkpoint — 03/12/2026
Vừa hoàn thành: Rà nguồn dữ liệu (PXK đã duyệt → seri → dòng HĐ), ghi 4 phát hiện ở task 2, tạo khung plan / design / spec
Đang làm dở: Đang hỏi user 4 câu chốt nghiệp vụ (ở trên), chưa có câu trả lời
Bước tiếp theo: Khi user mở lại → hỏi tiếp 4 câu trên → viết spec → lên plan BE/FE
Blocked: **User tạm dừng 03/12/2026 ("tạm thời dừng việc này lại, không làm nữa")** — chưa viết dòng code nào
