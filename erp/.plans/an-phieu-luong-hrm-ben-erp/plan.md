# Plan — Ẩn phiếu luồng HRM khỏi ERP

Nhánh: `an-phieu-luong-hrm` (từ `origin/gop_db`). Mỗi màn = (1) scope `excludeHrmContract` ở `searchData` + `exportList` (Excel), (2) guard ở `show` → redirect về index + flash `ExportModel::hrmContractOnlyFlash()`.

## Chuẩn bị
- [x] T0. Tạo nhánh làm việc từ `origin/gop_db` (fetch mới nhất trước)

## Luồng XUẤT HÀNG (marker: type ∈ {20,21,22} HOẶC emplement_contract_type = HRM — dùng ExportModel::scopeExcludeHrmContract + isHrmEmplementContract có sẵn)
- [x] T1. ProductExportRequest (YCXH): searchData + exportList + guard show
- [x] T2. WarehouseExportRequest (ĐNXK): searchData + exportList + guard show
- [x] T3. WarehouseExport (PXK): searchData + exportList + guard show (warehouse_exports KHÔNG có cột emplement_contract_type → scope lọc theo type, `Schema::hasColumn` xử lý)
- [x] T4. ProductExport (PXH): searchData + exportList + guard show

## Luồng XUẤT BÁN HÀNG MƯỢN (marker: contractable_type = 'Modules\\Assign\\Entities\\Contract\\Contract')
- [x] T5. BorrowSellRequest (YCXBHM): const HRM_CONTRACT_TYPE + isHrmContract() + scope + searchData + exportList; guard show
- [x] T6. BorrowSell (PXBHM): const + isHrmContract() + scope + searchData + exportList; guard show

## Luồng NHẬP HÀNG (marker: product_import_requests.emplement_contract_id != null/0; trace WI→WIR→PIR, PI→PIR)
- [x] T7. ProductImportRequest (YCNH): isHrmContractImport() + scope (cột own) + searchData + exportList; guard show
- [x] T8. WarehouseImportRequest (ĐNNK): isHrmContractImport() + scope (whereDoesntHave PIR) + searchData + exportList; guard show
- [x] T9. WarehouseImport (phiếu nhập kho): dùng accessor `is_hrm_contract_import` cho guard + scope (nested whereDoesntHave WIR→PIR) + searchData + exportList
- [x] T10. ProductImport (PNK): isHrmContractImport() + scope (whereDoesntHave PIR) + searchData + exportList; guard show

## Kiểm thử & chốt
- [x] T11. `php -l` 17 file OK; rà chéo: mỗi controller excludeHrmContract=2 (searchData+exportList), có guard call
- [x] T12. Kiểm bằng dữ liệu gop DB (tinker toSql + count): scope sinh SQL đúng; ẩn: YCXH 7, ĐNXK 3, PXK 3, PXH 2, YCNH 1, ĐNNK 1, PNK(WI) 1; borrow-sell + PI = 0 (gop DB chưa có dữ liệu HRM các luồng này — logic vẫn đúng)
- [x] T13. Commit + push gop_db — commit `7e3bb75211`, push `01bde8feb0..7e3bb75211` → gop_db (08/12)
- [ ] T14. Deploy prod (user tự chạy `~/build_tpe.sh`)

## STATUS: XONG code + lint + kiểm dữ liệu + push gop_db. CHỜ user deploy prod.

### Checkpoint — 2026-12-08
Vừa hoàn thành: T1-T13 (10 màn ẩn list+excel + chặn show; lint sạch; kiểm SQL+count trên gop DB; commit 7e3bb75211 push gop_db)
Đang làm dở: không
Bước tiếp theo: user tự chạy `~/build_tpe.sh` deploy prod (T14)
Blocked: không
## Ghi chú kiểm code
- "KIỂM CODE TỚI TẬN GỐC": trước khi thêm scope vào mỗi `searchData`, đọc đúng query gốc (model method hay inline controller) để không phá phân trang/đếm/scope quyền sẵn có.
- `show` nhiều màn nhận object qua route-model-binding hoặc find($id); guard đặt sau khi đã load object.
