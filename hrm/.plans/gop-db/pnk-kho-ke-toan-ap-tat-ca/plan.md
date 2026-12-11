# Phiếu nhập hàng HRM — chọn kho kế toán dòng đầu áp cho tất cả dòng (theo ERP)

## Bối cảnh (11/12/2026)
User báo (ảnh 09/12 15:03, PYCNH-17949 trên prod): phiếu xuất hàng, nhập hàng chọn kho kế toán không áp dụng tất cả dòng.
- Phiếu xuất hàng HRM: ĐÃ có (`product-exports/create.vue` `onAccWarehouseChange`, commit `83cf2bec5` 09/12).
- Phiếu nhập hàng HRM: CHƯA có → port ERP `ProductImportLotAccounting.blade.php` (fix `b35bbf012d` 09/12):
  chọn kho ở dòng kho đầu của hàng đầu ⇒ gán kho đó cho dòng kho đầu của mọi hàng (ghi đè như ERP).

## Tasks
- [x] FE `pages/finance/product-imports/components/ProductImportForm.vue` `onAccChange(acc, val, rowIdx, accIdx)`
- [x] Playwright local: PYCNH 12228 (8 dòng) chọn "Hà Nội - Nhập xuất thẳng" dòng 1 ⇒ 8/8 dòng hiện đúng kho
- [x] Push gop_db: client `b0210ebea` (11/12) — CHƯA deploy

### Checkpoint — 2026-12-11 17:20 (wrap up tự động)
Vừa hoàn thành: `ProductImportForm.vue` chọn kho kế toán dòng đầu áp cho mọi hàng; Playwright PYCNH 12228 8/8. hrm-client `b0210ebea`, nhánh `gop_db`, ĐÃ push.
Đang làm dở: không.
Bước tiếp theo: deploy client gop_db; user kiểm lại trên PYCNH thật.
Blocked: chờ deploy.
