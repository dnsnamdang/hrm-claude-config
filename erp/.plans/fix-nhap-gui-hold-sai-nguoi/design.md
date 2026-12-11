# Fix: Nhập gửi (PNH type 14) không lên BC hàng gửi / KD không thấy tồn gửi

## Hiện tượng (11/12/2026)
TPE.PNH-18427 (ENEO-408-V5041:01, 336) đã hạch toán, nhưng KD lập YCNH (NV 185) không thấy trên BC hàng gửi / xuất gửi.

## Gốc lỗi
ERP: hàng gửi lưu `hold_details` theo `product_imports.employee_created_request_id` (ProductImport.php ~1583).
Chuỗi ERP: ĐNNK `created` lấy `product_import_request->employee_create` (người lập YCNH) → PNK/PNH kế thừa (FilterDepartmentHelper::saveInfo).
HRM (hrm-api) lập ĐNNK từ YCNH gán `employee_created_request_id = auth()->id()` (người lập đề nghị, vd 318) —
`WarehouseImportRequestService::createFromImportRequest`; lập PNK gán `auth()->id()` (thủ kho, vd 917) — `WarehouseImportWriteService` ~357.
→ PNH gán hàng gửi cho 318/917 thay vì KD.

## Sửa code (hrm-api gop_db)
- createFromImportRequest: `employee_created_request_id = $req->created_by ?: auth()->id()`.
- WarehouseImportWriteService (tạo PNK): `= $wir->employee_created_request_id ?: ($wir->created_by ?: auth()->id())`.
Kiểm: tinker local (transaction rollback) — YCNH lập bởi 158, user 13 lập ĐNNK → ecr = 158.

## Data prod
Hàng gửi sai người: PNH 18425/18426/18427 (hold 555–558, chưa bị xuất). Script: `fix_data.sql` (chưa chạy).
Ngoài ra ~45 ĐNNK / ~55 PNK / ~35 PNH loại khác (3,4,15,99…) từ 08/12 có "người yêu cầu" sai — chỉ ảnh hưởng hiển thị/lọc, chưa sửa.

## So sánh PNH HRM vs ERP theo loại (11/12/2026)
Đã tự kiểm code + prod:
- LỆCH hạch toán:
  1. Bốc xếp hình thức Công ty (rent_type=1): ERP ghi Nợ TK bốc xếp / Có 33481 theo người thực hiện (ProductImportsController 841-880); HRM không có code (grep 33481 trong service PNH rỗng). Prod từ 08/12: 1 phiếu (18376) có 33481 — mẫu bút toán ERP.
  2. Loại 4/9 không gắn HĐ: HRM ghi thêm giá vốn 1561/632 + nội địa (SaleReturn…:41-46); ERP rơi `else` cuối chỉ ghi bốc xếp thuê ngoài. Prod từ 08/12: 0 phiếu loại 4/9 không gắn HĐ.
  3. Loại 9 HĐ hãng + not_paying_bill: ERP gọi revenueAccounting không truyền cờ → luôn ghi 33311; HRM truyền cờ. Prod: 0/99 phiếu có cờ.
- LỆCH tồn KT: value_after (ERP calculateValue theo lớp nhập; HRM cộng dồn); company_id hold/prepick/asl (ERP = cty người duyệt; HRM = cty phiếu).
- HRM tốt hơn: imported_qty lọc theo dòng YCNH.
- Giống: hàng gửi 14, giữ 2/7/11/15, nhập thẳng, loại 2/15/11/8/10/3/6/7/14/99 hạch toán, tự sinh YC hoàn trả 17.
- HRM chưa có: 1,5,12,13,16,17,20(ERP không có luồng).

## Quyết định đã chốt (11/12/2026)
- company_id trên hold_details / prepick / accounting_stock_logs khi PNH hoàn thành: GIỮ NHƯ HRM = công ty của phiếu (ERP = công ty đang chọn của người bấm hoàn thành). Không sửa.
- Loại 9 HĐ hãng + not_paying_bill: giữ HRM (bỏ 33311 khi không xuất hóa đơn).
