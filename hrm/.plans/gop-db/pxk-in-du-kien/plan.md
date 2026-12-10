# Plan — PXK In dự kiến

- [x] BE service `renderExpected` + `expectedProductTable` + `expectedTrip`, tách `tableHtml` dùng chung (`hrm-api/Modules/Assign/Services/WarehouseExportVoucherPrintService.php`)
- [x] BE controller `printExpect` + route POST `/{id}/print-expect` (`Modules/Assign/Routes/api.php`)
- [x] FE nút + popup (`hrm-client/pages/finance/warehouse-exports/_id/edit.vue`, copy pattern popup In từ `_id/index.vue`)
- [x] Kiểm: curl (200 + nội dung đúng, dòng SL 0 bị bỏ; thiếu dữ liệu 422; người khác 403) · Playwright PXK-30290 (user người lập): nút hiện sau Gửi xuất kho, popup in đúng, đổi ghi chú chưa lưu → bản in theo ghi chú mới, DB không đổi
- [x] Push gop_db: api `8566f0601`, client `d6ae98066` (10/12)

### Checkpoint — 2026-12-10 (wrap up tự động)
Vừa hoàn thành: api `8566f0601` + client `d6ae98066` đã push gop_db; 14:46 xác minh bản build prod lúc 13:52 đã có tính năng (đã deploy).
Đang làm dở: —
Bước tiếp theo: chờ người dùng phản hồi trên prod.
Blocked: —
