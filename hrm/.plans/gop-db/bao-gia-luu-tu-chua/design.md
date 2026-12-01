# Báo giá lưu tự chứa (đồng nhất cách lưu báo giá từ BOM) — tóm tắt

@namdangit · bắt đầu 22/11/2026 · spec đầy đủ: `docs/superpowers/specs/gop-db/2026-11-22-bao-gia-luu-tu-chua-design.md`

**Vấn đề:** báo giá lập từ BOM chỉ lưu lớp giá trên `quotation_product_prices` (SL = 0, không cha–con, không nhóm), hàng thật đọc qua `bom_list_products`. Mọi chức năng phải viết 2 nhánh; quên nhánh BOM là sai im lặng (vd lập HĐ ra SL 0 — A1 ở `.plans/hop-dong/ra-soat-dong-nhat-bao-gia-hd.md`).

**Mục tiêu:** mọi báo giá (mới + cũ) lưu hàng tự chứa trên qpp + `quotation_groups`; mọi chỗ đọc chỉ 1 đường.

**Không làm:** không đổi nghiệp vụ — báo giá BOM vẫn chỉ sửa giá; giữ `type` (nguồn gốc), `bom_list_id`, `qpp.bom_list_product_id` (dấu vết + hàng tạm); không đụng BOM, báo giá tổng.

**Cách làm (B — 2 đợt, user chọn 22/11):**
1. Đợt 1 (BE): hàm chép tự chứa gọi ở mọi đường tạo báo giá từ BOM + lệnh `quotation:materialize-bom --dry-run` chuyển báo giá cũ + lệnh `quotation:verify-materialized` so 2 cách đọc (phải khớp 100%). Đường đọc chưa đổi ⇒ vô hại.
2. Đợt 2 (BE + FE): gỡ nhánh đọc BOM theo 5 nhóm (ERP sync/KM/lịch sử → Excel/in → tính tiền/kiểm tra/import → màn báo giá → hàng hoá dự án/hàng tạm); tách `isFromBom()` cho nghĩa "khoá danh sách hàng".

**Quyết định đã chốt:** xem spec mục 6.
