# Plan — PXK hiện Vận chuyển theo loại (HĐ HRM 20/21/22)

Xem `design.md` cùng thư mục.

## STATUS
- [x] Trace gốc: `NO_DELIVERY_TYPES` liệt nhầm 20/21; BE không chặn theo type.
- [x] Fix FE: `utils/warehouse-export/pxkRows.js` → `NO_DELIVERY_TYPES = [5, 9, 10, 16]` (+ sửa comment).
- [x] Verify Playwright trên main tree (127.0.0.1:3000) — ĐÃ KIỂM TỚI GỐC (08/12):
      endpoint thật = `WarehouseExportController@createDataFromRequest` (nạp `WarehouseExportRequest`,
      bảng `warehouse_export_requests`) → trả `warehouse_export_request.type` cho FE `info.type`.
      Dữ liệu test: KHÔNG có WER type 20/21/22 Chờ duyệt ở local + emp13 chỉ là thủ kho kho 19;
      scaffold tạm trên DB writable `erp_hrm_check`: cấp emp13 thủ kho kho 1 + lật `type` của WER 31042
      (kho 1, Chờ duyệt) qua 14/21/16/20, curl + Playwright từng ca, rồi REVERT (type→14, xoá stocker tạm).
      Kết quả: type 21 → `info.type=21` "Xuất bán hợp đồng" → khối Vận chuyển HIỆN ✓;
      type 16 → `info.type=16` "Xuất bảo hành" → khối ẨN ✓ (hồi quy);
      type 14 (baseline) + type 20 → endpoint 200, gate `hasDelivery=true` ✓ (curl xác nhận resp.type).
- [x] Đối chiếu ERP "phiếu xuất HÀNG" (user hỏi 08/12) — ERP có 2 màn, 2 kiểu gate:
      · PXK (WarehouseExport.blade.php:249) `has_delivery = arrayInclude(getHasDeliveryTypes(), type)` → THEO LOẠI.
        type 14 ∈ danh sách → hiện; `warehouse_exports` KHÔNG có cột is_export_direct (DB xác nhận) → gate thuần loại.
      · PXH (ProductExport.blade.php:351 + accessor Model:2015) `has_delivery = !is_export_direct && transition_type==2`
        → THEO transition_type, BỎ QUA loại → 14 ≡ 21 tự động.
- [x] Màn 2 — PXH HRM (product-exports) đồng bộ theo ERP (user chốt "cả hai màn"):
      · BE `ProductExportResource.php:274` ĐÃ = `!isExportDirect && transitionType===2` — khớp hệt ERP, không sửa.
      · FE `pages/finance/product-exports/create.vue:971` trước chỉ `transition_type===2` → THÊM vế `!is_export_direct`
        cho khớp BE+ERP. Dữ liệu thật: tt=2 luôn đi cùng direct=0 (2895 dòng, 0 dòng tt2+direct1) → vế mới là phòng thủ.
      · Verify Playwright trên WE30210 thật (type14/tt2/direct0, load được vì status=2 Chờ duyệt + quyền
        accounting.ke_toan_kho_de_nghi_xuat_kho.manage + cùng công ty 1): hasDelivery=true; bơm 6 ca → 6/6 PASS
        (21/tt2/direct0=true ≡ 14; 14&21/tt2/direct1=false; 21/tt1=false; 21/ttnull=false). Khôi phục info sau test.
- [x] Demo 2 màn cho user (Playwright + ảnh): PXK WER31042→type21 (scaffold emp13 thủ kho kho1) + PXH WE30296
      type21/tt2 (scaffold tt1→2) → khối Vận chuyển HIỆN ở cả 2 ✓; đã REVERT scaffold sạch.
- [x] Commit + push gop_db (user chốt 08/12): hrm-client commit `4a9987c25` (rebase lên origin/gop_db — remote
      commit ce73365d0 HĐ bán không đụng 2 file) đã lên origin/gop_db. 2 file: pxkRows.js + product-exports/create.vue.
      hrm-api KHÔNG commit (BE vốn đúng).

## Task 1 — Fix gate (DONE)
File sửa: `hrm-client/utils/warehouse-export/pxkRows.js:123-125`
- `NO_DELIVERY_TYPES = [5, 9, 10, 16, 20, 21]` → `[5, 9, 10, 16]`.
- Tác động: 3 màn PXK (create / _id/edit / _id/index) cùng dùng hằng này.

## Task 2 — Verify (DONE 08/12)
- API main tree chạy `php -S 0.0.0.0:8000 server.php` từ `hrm-api/` (trước đó chạy nhầm từ worktree → đã kill).
- Gốc endpoint: FE create.vue gọi `GET assign/warehouse-export-requests/{id}/warehouse-export-data`
  → `WarehouseExportController@createDataFromRequest` (findOrFail `WarehouseExportRequest`), KHÁC với
  `WarehouseExportRequestController@warehouseExportData` (nạp `ProductExportRequest`) từng tra nhầm.
- createGate: 403 nếu không phải thủ kho kho (`isWarehouseStocker` → bảng `warehouse_stockers`),
  422 nếu status≠2 hoặc transfer_same_stocker. 404 chỉ do findOrFail.
- Đã kiểm Playwright + curl như STATUS. CẢNH BÁO sai số cũ đã gỡ: card "Vận chuyển" hiện khi
  endpoint 404 (info={} → type=undefined → gate mặc định true) là DƯƠNG TÍNH GIẢ — lần này xác nhận
  endpoint 200 và `info.type` đúng trước khi kết luận.
