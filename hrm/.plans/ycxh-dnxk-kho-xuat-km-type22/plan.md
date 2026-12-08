# Plan — Lập ĐNXK từ YCXH loại 22 (quà KM HĐ HRM)

Bug-fixer. Chẩn đoán xong trên gop_db + prod `hrm_erp_gop`. Chi tiết gốc: `design.md`.

## Chẩn đoán (XONG)
- [x] D1. Kiểm dữ liệu phiếu PYCXH-49687 trên prod `hrm_erp_gop`: type 22, warehouse_id NULL, promo_warehouse_id=1, HĐ HRM id=7, 2 dòng quà KM, ĐNXK=0.
- [x] D2. Lần code BE: `warehouseExportData` (null warehouse_id, không trả promo); `storeWarehouseExportRequest` (promo → nullable); `createFromExportRequest` (promo → lấy promo_warehouse_id). ⇒ BE sẵn sàng.
- [x] D3. Lần code FE `create.vue`: ô "Kho xuất" required + khoá (canChangeWarehouse chỉ type 7) + prefill null ⇒ kẹt. Đây là lỗi FE.
- [x] D4. Phía ERP: không có loại 22 (HRM-only); fix ẩn-phiếu HĐ HRM `7e3bb75211` đã lên gop_db, CHƯA deploy prod ⇒ nguồn lỗi ERP.

## Chốt hướng (user 08/12)
- [x] Q1. Sửa gốc: FE create.vue phủ loại 15/22 (gốc = port từ ĐNXK ERP bỏ sót loại HRM-native 22). → làm.
- [x] Q2. ERP: user tự deploy `7e3bb75211` (`~/build_tpe.sh`), không code thêm.
- [x] Q3. `promo_warehouse_id=1` KHÔNG lệch — `promo_warehouse_ids` là id kho KẾ TOÁN; acc_wh 4→warehouse 1 (PTT), acc_wh 2→warehouse 2 (LN). Dữ liệu đúng, không sửa.

## Việc code (SAU khi chốt)
- [x] T1. BE `WarehouseExportRequestController::warehouseExportData` — trả thêm `is_promotion` + `promo_warehouse_id` + `promo_warehouse_name` ("mã - tên") cho loại khuyến mãi; đẩy kho KM vào list `warehouses` nếu thiếu.
- [x] T2. FE `create.vue` — loại 15/22: prefill kho KM từ `promo_warehouse_id` (dòng 344), ô khoá read-only (canChangeWarehouse chỉ type 7 — loại KM khoá, giữ nguyên), qua required vì ô đã có giá trị.
- [x] T2b. FE `create.vue` — thêm computed `isPromotion` (đọc `info.is_promotion`); `fetchStock` đọc `in_promotion_stock` cho loại KM thay vì `available_export_qty`, khớp validate BE `assertEnoughStock` (service:1038). Gốc: FE port từ ĐNXK ERP luôn hiện tồn thường → loại KM hiện sai "SL được xuất" + 422 khó hiểu khi submit. Endpoint `stock-of-products` đã trả sẵn `in_promotion_stock` ⇒ fix thuần FE.
- [x] T3. Kiểm Playwright: clone phiếu loại 22 (local), seed tồn KM acc_wh 4 → "Kho xuất" = PTT (khoá, không lỗi), "SL được xuất" = 50 (tồn KM), "Lưu và gửi" thành công → tạo ĐNXK `TPE.PDNXK.2026031711` warehouse_id=1 (kho KM), status=2 đã gửi thủ kho. Dọn sạch data test sau kiểm.

## STATUS: XONG — ✓code+kiểm Playwright+push gop_db. ERP: user tự deploy `7e3bb75211`.

### Checkpoint — 2026-12-08
Vừa xong: T1 (BE warehouseExportData trả kho KM) + T2/T2b (FE create.vue prefill kho KM + fetchStock đọc in_promotion_stock) + T3 (Playwright: lập + gửi thủ kho thành công, ĐNXK tạo đúng kho KM). Dọn data test local.
Push gop_db (áp patch 2 file lên worktree từ origin/gop_db, tách khỏi feature/posting-rule-engine-hrm):
- hrm-api `1dfd942a91` (`cb46ba2c80..1dfd942a91 gop_db`) — WarehouseExportRequestController.php
- hrm-client `f89757c93` (`0f916c784..f89757c93 gop_db`) — create.vue
Đang làm dở: không. CHƯA deploy prod (user tự `~/build_tpe.sh`); ERP tự deploy fix ẩn-phiếu.
Blocked: không.

### Checkpoint — 2026-12-08 17:30 (wrap up tự động)
Vừa hoàn thành: đưa thêm lên develop, api `5c9f550239`, client `d43f06e7b` (đã push).
Đang làm dở: không.
Bước tiếp theo: deploy prod, rồi lập ĐNXK cho PYCXH-49687 trên HRM.
Blocked:
