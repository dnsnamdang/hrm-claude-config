# Dữ liệu PROD bị ảnh hưởng — HĐ dịch vụ dòng con lưu `discount_cost` / `total_cost` = 0 — @cuong61n

Lấy 09/12/2026 ~13:30 trên `hrm_erp_gop` (CHỈ ĐỌC). Script sửa: `fix-prod-hd-ck0.php` (dry-run mặc định, backup TSV
trước khi ghi) — đã chạy thử local trên HĐ 7536, CHƯA chạy prod.

## Tiêu chí

Công thức ERP (HĐ luôn `type_do = repair`): `discount_cost = amount_discount` (tiền CK), `total_cost = amount_after_discount`
(vật tư thay thế, dịch vụ kèm theo); gói bảo dưỡng + vật tư gói: `discount_cost = amount_discount`.
Kiểm trên HĐ do ERP lập từ 01/09: 855 vật tư / 402 dịch vụ / 631 gói / 9 vật tư gói — **0 dòng lệch** ⇒ công thức đúng.

HĐ dịch vụ lập trên HRM (từ 07/12 16:00) trên prod: **3 HĐ, cả 3 đều bị ảnh hưởng**, cả 3 đang "Có hiệu lực".

## Danh sách

| HĐ id | Mã | Người lập | Lập | Dòng sai | Số đang lưu (CK / sau CK) | Số đúng | HTHT | Ảnh hưởng HTHT | Hạch toán |
|---|---|---|---|---|---|---|---|---|---|
| 9425 | HDDV_TPE_HN_KD3_26_0262_ | Nguyễn Minh Hoàng (65) | 08/12 09:14 | dịch vụ 2870 "Dịch vụ sửa chữa bảng mạch" | 0 / 0 | 70,000 / 630,000 | 3405 (status 2) | Không (CK dịch vụ HTHT tính từ %CK — đang đúng 70,000) | Chưa (0 HTDV, 0 YC HT, 0 PGV) |
| 9437 | HDDV_TPE_HN_KD2_26_0475_ | Hồ Thị Xuân (83) | 08/12 13:49 | dịch vụ 2871 "Sửa chữa/thay thế vòng bi" · 2872 "Dịch vụ sấy mô tơ" | 0 / 0 · 0 / 0 | 260,000 / 2,340,000 · 120,000 / 1,080,000 | 3406 (status 2) | Không | Chưa (có 1 PGV) |
| 9449 | HDDV_TPE_HN_KD2_26_0476_ | Hồ Thị Xuân (83) | 09/12 10:47 | vật tư 5059 "Van điện từ 220V…" | 0 / 0 | 69,000 / 621,000 | 3408 (status 2) | **Có**: CK vật tư 0 → 69,000; tổng CK 35,700 → 104,700; sau CK / trước thuế 1,011,300 → **942,300** (= tổng trước thuế HĐ). VAT 75,384 và sau thuế 1,017,684 đã đúng | Chưa (có 1 PGV + 1 YC xuất kho) |

Ghi chú:
- 9425 / 9437 cũng nằm trong `fix-prod-hd-9425-9437.php` (allocated_price + bảng tổng hợp + HTHT) — chạy script đó trước,
  rồi chạy `fix-prod-hd-ck0.php` (script này chỉ sửa 2 cột + tính lại HTHT cho HĐ có dòng vật tư sai, tức 9449).
- HTHT tính lại bằng chính service HRM, đăng nhập bằng người đã duyệt HĐ (`approver_id`), giữ status 2.
- Chưa có phiếu hạch toán dịch vụ nào trên 3 HĐ ⇒ sửa xong không phải hạch toán lại.

## Câu truy vấn (chỉ đọc)

```sql
-- dòng sai
select wr_service_contract_id, id from wr_service_contract_product_items
 where abs(discount_cost-amount_discount)>1 or abs(total_cost-amount_after_discount)>1;
-- tương tự cho wr_service_contract_product_services (total_cost),
-- wr_service_contract_extend_product_services / _service_items (chỉ discount_cost)
```
