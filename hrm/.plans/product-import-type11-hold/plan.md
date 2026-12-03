# Plan — loại 11 tab Phân bổ hàng giữ

- [x] T1 BE nguồn khách: `ProductImportService::type11HoldCustomersByOrderImportProduct(ids)`; dùng ở đường A (`getWarehouseImportSource`, lô.order_import_product_id) + đường B (`ProductImportRequestDetailResource` for_import, detail.order_import_product_id)
- [x] T2 BE nhãn Kinh doanh: `attachHoldOrderRequestInfo` thêm order_request2 + firm_warranty_requests; `ProductImportDetailResource` truyền thêm 2 FK
- [x] T3 BE store: lưu customers cho loại 11
- [x] T4 BE `ProductImport::updateWarehouse` nhánh loại 11 (prepick/nhập thẳng, arrived/arriving, order_stock_progress, hàng không khách nhập thẳng)
- [x] T5 FE: importTypeConfig loại 11 bật tab holdAllocation (nhãn SL / SL yêu cầu) + dời khối `tabHangGiu` trong ProductImportForm.vue xuống sau "Tính giá thành nhập kho", trước "VC nhanh" (khớp nav ERP :628-648; loại 2/15 không đổi thứ tự)
- [x] T6 Test: file riêng `Modules/Finance/Tests/Feature/ProductImportType11HoldAllocationTest.php` 3 ca PASS (nguồn đường A, đường B, hoàn thành giữ type1/3 + arrived/arriving + OSP); ProductImportHoldAllocationTest (loại 2) vẫn 3 PASS
- [x] T7 Playwright (script node, MCP treo): PYCNH-12116 đường B — tab hiện đúng vị trí, 3 dòng (Tồn kho 9 + 2 KH 3/2), cột Kinh doanh "PDHNK-xxx - người lập - mã phòng". Đường A (cột Hạn giữ/Cần giữ) không có PNK loại 11 có lô ở DB local → chỉ phủ bằng unit test


## STATUS 03/12/2026
Code + test xong. ĐÃ commit+push 03/12/2026: hrm-api 44f4c4ea6, hrm-client 94ec47585 (develop), ERP ff8d8054d0 (develop_02); ERP gop_db 3185475034. HRM CHƯA lên gop_db (user chốt tạm chưa — phụ thuộc đợt 02/12 5b46a898d3/447e71706 + #12364 chưa có ở gop_db). Còn: sau deploy chạy lại UpdateDB fixType11ArrivedQtyCumulative_20261203(false) trên prod.
- [x] T8 arrived_qty loại 11 cộng dồn: HRM (bumpArrived) + test 3 PASS; ERP ProductImport `=`→`+=`; UpdateDB fixType11ArrivedQtyCumulative_20261203 chạy local 122 dòng, chạy lại 0 dòng lệch.
- [x] T9 ĐÃ chạy prod hrm_erp_gop 03/12/2026 theo lệnh user: 158 dòng (37+37 khách, 42+42 tồn kho), 100% dòng lệch = SL lần cuối; chạy lại 0 dòng. Log: scratchpad t11-fix-prod-apply.log. Lưu ý: code ERP/HRM chưa deploy → PNH loại 11 nhập nhiều lần phát sinh trước deploy sẽ lệch lại, chạy lại hàm sau deploy (idempotent).

### Checkpoint — 2026-12-03 17:16
Vừa hoàn thành: T1–T9. ✓push develop hrm-api `44f4c4ea6`, hrm-client `94ec47585`; ERP develop_02 `ff8d8054d0` + gop_db `3185475034` (đều đã push). UpdateDB fixType11ArrivedQtyCumulative_20261203 chạy local 122 dòng + prod hrm_erp_gop 158 dòng, chạy lại 0 lệch.
Đang làm dở: không.
Bước tiếp theo: cherry-pick HRM lên gop_db SAU khi đợt 02/12 + #12364 đã lên gop_db (client dự kiến xung đột `ProductExportRequestForm.vue`); sau deploy chạy lại `(new \UpdateDB)->fixType11ArrivedQtyCumulative_20261203(false)` trên prod. PDHNK-03450 arriving_qty=-3 (lệch cũ) chưa xử lý. Nhánh ERP chưa chạy end-to-end.
Blocked: lên gop_db chờ đợt 02/12 + #12364.
