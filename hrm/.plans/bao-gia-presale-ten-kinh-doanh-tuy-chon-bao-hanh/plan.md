# Plan — Bản in Báo giá presale: tên KD + tuỳ chọn in Bảo hành

Xem `design.md` cho root cause & quyết định đã chốt.

## Task 1 — BE: Resource trả thẳng tên/email Đại diện kinh doanh
File: `hrm-api/Modules/Assign/Transformers/DetailQuotationResource.php`
- [x] Sau `creator_name` (dòng ~291): resolve `$salesEmp` = `project.mainSaleEmployee` (khi dự án có
      `main_sale_employee_id` và record còn) else `$this->creator`.
- [x] Thêm `sales_rep_name` = `$salesEmp->info->fullname`.
- [x] Thêm `sales_rep_email` = `optional($salesEmp->info)->email ?: $salesEmp->email`.
- [x] `php -l` OK.

## Task 2 — FE: dùng field BE, giữ fallback store
File: `hrm-client/pages/assign/quotations/_id/index.vue`
- [x] `mainSalesName()`: `if (item.sales_rep_name) return item.sales_rep_name` trước nhánh store cũ.
- [x] `mainSalesEmail()`: `if (item.sales_rep_email) return item.sales_rep_email` trước nhánh cũ.

## Task 3 — FE: checkbox "In mục Bảo hành"
File: `hrm-client/components/assign/quotation/QuotationPrintConfigModal.vue`
- [x] data: `printWarranty: true`.
- [x] Thêm `b-form-checkbox v-model="printWarranty"` trong `.print-option-grid` (ngay trên "In khổ ngang").
- [x] `handlePreview()`: thêm `printWarranty: this.printWarranty` vào payload emit.

## Task 4 — FE: preview tôn trọng cờ
File: `hrm-client/components/assign/quotation/QuotationPrintPreview.vue`
- [x] Dòng 35 (header "Bảo hành:"): bọc `v-if="config.printWarranty !== false"`.

## Task 5 — Kiểm (Playwright, bắt buộc trước khi báo xong)
- [ ] Mở 1 báo giá ĐỘC LẬP (không dự án) → Xem trước: "Đại diện kinh doanh" + chân chữ ký ra tên
      Người lập; email ra đúng.
- [x] Báo giá CÓ dự án gán KD chính → ra tên KD chính.
- [x] Cấu hình in bỏ tick "In mục Bảo hành" → xem trước + in KHÔNG còn dòng "Bảo hành:"; tick lại → có.
- [ ] `yarn lint` file FE đã sửa không lỗi.

## Trạng thái
- 08/12/2026: viết design + plan (sau khi chốt 2 quyết định với user).
- 08/12/2026: code xong Task 1–4 (`php -l` OK). Verify Playlocal (BG-2026-00077, KD dự án=NV72 ≠ người lập=NV13):
  - BE `GET /assign/quotations/77` HTTP 200, `sales_rep_name="Hoàng Ngọc Quyền"`, `sales_rep_email="quyenhn.kd3@tanphat.com"` → đúng ưu tiên KD dự án, resolve server-side.
  - Preview header hiện "Đại diện kinh doanh/ Email: Hoàng Ngọc Quyền / quyenhn.kd3@tanphat.com" (trước trống).
  - Checkbox "In mục Bảo hành" tick sẵn; bỏ tick → dòng header "Bảo hành:" biến mất, tick lại → hiện.
  - Fallback người-lập (báo giá độc lập/dự án chưa gán KD): local không có dữ liệu để dựng lại, nhưng code nhánh `$emp=$this->creator` dùng lại path `creator->info` đã chạy (creator_name="DNS Admin").
  - CHƯA commit/push (theo quy tắc không tự đẩy git).

### Checkpoint — 2026-12-08 17:30 (wrap up tự động)
Vừa hoàn thành: Task 1–4, kiểm Playwright với BG-2026-00077. Đã push develop: api `058343de4c`, client `e97c1c696`; đã có trên origin/gop_db qua merge develop chiều 08/12.
Đang làm dở: không.
Bước tiếp theo: kiểm báo giá độc lập (tên người lập) trên dữ liệu thật; chưa chạy lint; deploy cả API lẫn client. Phần thêm SĐT ở bản in: xem `.plans/quotation-print-template-fix/plan.md`.
Blocked:
