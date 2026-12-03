# Phiếu nhập hàng loại 11 (Mua nước ngoài mới) — tab "Phân bổ hàng giữ" + giữ hàng khi hoàn thành

Nguồn: user "làm loại 11 đi" (03/12/2026), trước đó tách vé riêng khỏi #12364. Port ERP TanPhatDev.

## ERP tham chiếu
- Form: `resources/views/warehouse/product_imports/form.blade.php:1718-1915` (ng-if form.is_foreign)
- Nguồn khách: `partials/classes/warehouse/ProductImport.blade.php` `calculateProducts` type 11 (~620-675)
  - lô → `order_import_product_id` → `order_import_request_products`
  - (a) `invoice_product2_id` → `invoice_product_detail2` (parent_id) → mỗi dòng 1 khách: customer_id/name, code qua customers,
    invoice_detail2_id, order_request2_id, contract_detail2_id (=buy_contract_detail2_id), order_qty=qty=detail.qty, type=detail.type
  - (b) `invoice_product_guarantee_id` → `invoice2_product_guarantees.firm_warranty_confirm_item_id` → `firm_warranty_confirm_product_items`
    → `firm_warranty_confirm_products` (customer có thì thêm) → `firm_warranty_confirms.firm_warranty_request_id`; qty = SL dòng ĐH NK; type 3
- Lọc hiển thị: không nhập thẳng → chỉ type 1/3 (HRM FE `customerAllocations` đã có).
- Cột Kinh doanh: mã KH + "mã YCĐH (order_request2) - người lập - mã phòng" hoặc "mã YC BH hãng (firm_warranty_requests) - người lập - mã phòng".
- Hoàn thành: `app/Model/Warehouse/ProductImport.php:1302-1395` (updateWarehouse type 11).

## Quyết định
- Ghi y ERP (như loại 15): SQL Query Builder vào bảng ERP, FQN ERP cho orderable/objectable.
- **arrived_qty loại 11 = CỘNG DỒN** (user chốt 03/12/2026 "sửa hết, sửa cả dữ liệu"). ERP cũ GÁN `arrived_qty = SL lần nhập` → dòng YCĐH nhập nhiều lần chỉ còn SL lần cuối (local: 27 dòng khách + 34 dòng tồn kho, + 61 dòng root; vd PDHNK-02080 đặt 5, nhập 3+2, lưu 2). Không phải chủ ý: có từ commit đầu 05/2024; loại 15 và PurchaseInvoice đều `+=`. `arriving_qty` vẫn trừ đúng SL lần nhập (không đổi).
  - HRM: `setArrivedType11` bỏ, dùng `bumpArrived` (chung loại 2/15). Test thêm ca "đợt trước đã về 1".
  - ERP: `app/Model/Warehouse/ProductImport.php` ~1338-1380 đổi `=` → `+=` (loại tồn kho giữ `min(avail, qty)` cho SL lần này).
  - Dữ liệu: `UpdateDB::fixType11ArrivedQtyCumulative_20261203($dryRun = true)` — tính lại = tổng `product_import_detail_customers` của PNH loại 11 status 1, chỉ dòng ≥2 lần phân bổ và đang lệch. ĐÃ chạy local erp_hrm_check (122 dòng; log scratchpad t11-fix-apply.log). Prod `hrm_erp_gop` ĐÃ chạy 03/12/2026: 158 dòng.
- order_stock_progress: objectable = `App\Model\Warehouse\ProductImportRequest` id = product_import_request_id (khác loại 15 dùng InlandProductArrivedNew) → helper riêng, không sửa helper cũ.
- `attachHoldOrderRequestInfo` (helper của chính tab này): THÊM nhánh fallback order_request2 / firm_warranty_requests — loại 2/15 không mang 2 FK này nên không đổi hành vi.
