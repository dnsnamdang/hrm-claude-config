# Design — Bản in Báo giá (presale/Assign): hiện tên Kinh doanh + tuỳ chọn in Bảo hành

Màn: `pages/assign/quotations/_id/index.vue` → popup "Xem trước báo giá"
(`components/assign/quotation/QuotationPrintPreview.vue`), cấu hình in
(`components/assign/quotation/QuotationPrintConfigModal.vue`). Module **Assign** (CSKH trước bán),
KHÁC module CustomerCare (báo giá dịch vụ bảo hành/sửa chữa).

## Vấn đề 1 — "Đại diện kinh doanh" trống khi in

Preview dòng 41 (`salesInfo`) và dòng 267 (`salesEmployeeName`) lấy từ **props** do cha truyền:
`mainSalesName` / `mainSalesEmail` (`pages/assign/quotations/_id/index.vue:1591`).

Kiểm tới gốc — 2 nguyên nhân chồng nhau:
1. `mainSalesEmployee` chỉ lấy `item.project.main_sale_employee_id` → **báo giá độc lập (không dự
   án) thì `item.project = null` ⇒ luôn trống**. Đúng ca trong ảnh (cả "Dự án:" cũng trống).
2. Kể cả có dự án: tên resolve qua `$store.state.employees` + `list_employee_infos`, mà màn này
   CHỈ ĐỌC, KHÔNG nạp 2 list đó (grep `dispatch('getEmployees` = rỗng) ⇒ store rỗng là vẫn trống.

Resource `DetailQuotationResource` chỉ trả `project.main_sale_employee_id` (không có tên) nên FE
buộc phải tự tra store — mong manh.

### Quyết định đã chốt (user 08/12/2026)
**Nguồn "Đại diện kinh doanh" = KD chính của DỰ ÁN; thiếu (báo giá độc lập / dự án chưa gán KD) thì
lấy NGƯỜI LẬP báo giá.** → luôn có tên, bám nghĩa "đại diện kinh doanh = người phụ trách".

### Hướng fix (đúng gốc)
- **BE** `DetailQuotationResource`: resolve tên/email người KD NGAY SERVER, trả thẳng 2 field
  `sales_rep_name` + `sales_rep_email`. Thứ tự: `project.mainSaleEmployee` (nếu dự án có
  `main_sale_employee_id` và record còn) → else `creator`. Email = `info->email ?: employees.email`.
  Hết phụ thuộc store FE.
- **FE** `pages/assign/quotations/_id/index.vue`: `mainSalesName`/`mainSalesEmail` ưu tiên
  `item.sales_rep_name`/`sales_rep_email`; GIỮ nhánh store cũ làm fallback (defense-in-depth).

Phạm vi: chỉ màn báo giá chính (ảnh). Các cha khác dùng lại `QuotationPrintPreview`
(summary-quotations, prospective-projects tab) có wiring riêng — ngoài phạm vi đợt này.

## Vấn đề 2 — Thêm tuỳ chọn in / không in "Bảo hành"

Preview dòng 35: header `Bảo hành: {{ item.warranty_time }} tháng`. Ảnh 2 tô đúng dòng này.
(Cột "Thời gian bảo hành" `warranty` đã bật/tắt được qua "Chọn cột hiển thị" — không đụng.)

### Quyết định đã chốt (user 08/12/2026)
Thêm checkbox **"In mục Bảo hành"** vào `QuotationPrintConfigModal` (khối `print-option-grid`),
**mặc định TICK sẵn** (giữ hành vi cũ). Bỏ tick ⇒ ẩn dòng header "Bảo hành:" ở cả xem trước lẫn in.

### Hướng làm
- `QuotationPrintConfigModal`: data `printWarranty: true`; thêm 1 `b-form-checkbox`; emit
  `printWarranty` trong `handlePreview`.
- `QuotationPrintPreview`: bọc dòng 35 `v-if="config.printWarranty !== false"` (thiếu key ⇒ vẫn in).
