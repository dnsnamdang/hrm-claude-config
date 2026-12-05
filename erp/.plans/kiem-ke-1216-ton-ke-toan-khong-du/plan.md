# Xuất kho kiểm kê EG.KKK-01216 báo "Tồn kế toán không đủ" (05/12/2026)

Lỗi: `warehouse_inventory_exports/create?self_inventory_id=1216` → ETGN-EG-IE010010038 (product 43636): SL được xuất 7, SL xuất 9.

## Điều tra (prod chỉ SELECT) — KHÔNG phải bug code
- [x] Kiểm kê 1216 (cty 9, kho 28): sổ sách 10 cái (7 lô), đếm thực 1 → chênh −9 → phiếu xuất 9.
- [x] `stocks` kho 28: total_qty 10, accounting_qty 7; `accounting_stocks` kho KT 60 = 7; không có giữ/prepick/ĐNXK treo cty 9.
- [x] Guard `validateAccountingStock` (WarehouseInventoryExportsController) chặn đúng: không cho xuất kế toán âm.
- [x] Gốc lệch 3: hàng đã nhập kho vật lý nhưng CHƯA lập phiếu nhập hạch toán (PNH):
  - PYCNH-15570 (status 8 Đã nhập kho) → PNK-11608, 2 cái, imported_qty 0, không PNH.
  - PYCNH-15751 (status 8) → PNK-11878, 1 cái, không PNH.
- [x] ~~Báo user: kế toán lập PNH cho 2 YC trên~~ → SAI, đã đính chính:
  - PNK-11608 và PNK-11878 status 4 = kế toán TỪ CHỐI (deny) ngày 29/10, lý do TRÙNG: 11608 "Trùng PYCNH-15750" (đã nhập qua PNK-11879), 11878 "trùng PNK-11594". `ProductImportsController::store` chỉ cho lập PNH khi `WarehouseImport::canApprove()` (status 2) → không lập được, và cũng không nên (nhập đôi).
  - Tồn vật lý kho 28 bị cộng ảo do phiếu bị từ chối chưa được thủ kho (người lập 1315) "xuất lại" (`canReExport`: status 4 + người lập).
  - Hướng: thủ kho xuất lại PNK-11608 (+ kiểm PNK-11878) để trừ tồn ảo; xuất kiểm kê phần thật thiếu (≤ 7). Chưa kiểm: form xuất kiểm kê có bỏ được dòng lô 48846 không, xuất lại có bị kiểm kê chặn không.

## 05/12 — User báo "xuất lại bị chặn bởi kiểm kê"
- [x] Code: luồng xuất lại PNK KHÔNG có kiểm kê — ERP `WarehouseReExportsController::store` + `WarehouseReExport::validateStockQty` chỉ kiểm tồn kho/vị trí/lô; HRM `WarehouseReExportService::store` + `PhysicalStockWriter::exportShortage` cũng vậy. `Product::checkInventory` (chỉ kiểm kê status 1/2) không được gọi ở luồng này.
- [x] Data prod: kiểm kê 1216 status 5; không có kiểm kê status 1/2 nào cho SP 43636 kho 28.
- [x] Tồn theo lô: lô 48846 (PNK-11608) vị trí EG_LN-N2-D2-K1-T1 còn 2 → xuất lại 11608 đủ tồn. Lô 49470 (PNK-11878) vị trí EG_LN-N1-D1-K1-T1 còn 0 — đã bị PXK-40481 (type 14, người lập 1315, 13/11) xuất mất 1 → xuất lại 11878 sẽ báo "không đủ tồn trong lô... Cần 1, còn 0".
- [ ] Chờ user gửi câu báo lỗi / ảnh + đang làm trên ERP hay HRM, phiếu nào.

### Checkpoint — 2026-12-05 (wrap up tự động)
Vừa hoàn thành: điều tra (prod chỉ SELECT) — KHÔNG phải bug code; guard tồn kế toán chặn đúng. Gốc: PNK-11608/11878 bị kế toán từ chối (trùng) nhưng chưa xuất lại → tồn vật lý ảo. Xuất lại không có chặn kiểm kê (ERP+HRM); PNK-11878 lô 49470 còn 0 (đã bị PXK-40481 xuất) nên không xuất lại được.
Đang dở: chờ user gửi câu báo lỗi/ảnh chính xác khi "xuất lại bị chặn bởi kiểm kê" (phiếu nào, ERP hay HRM).
Bước tiếp theo: lần theo đúng câu báo lỗi; tồn ảo của 11878 xử lý bằng điều chỉnh tồn, không bằng xuất lại.
