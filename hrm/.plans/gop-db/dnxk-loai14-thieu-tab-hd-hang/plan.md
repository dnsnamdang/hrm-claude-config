# Plan: ĐNXK loại 14 thiếu nhóm HĐ hãng (@nguyentrancu97)

- [x] Lần nguyên nhân, đối chiếu ERP + prod (chỉ đọc)
- [x] BE `WarehouseExportRequestService`: ghi tab, `firm_contract_id`, cộng SL khi gửi (lập mới + sửa nháp)
- [x] Test `WarehouseExportRequestType14TabsTest` 3/3; `Phase39WarehouseExportRequestDenyTest` 21/21; `Type7BranchTransferStatusSyncTest` 6/6. `ContractPromotionExportTest`, `Phase39WarehouseExportPickWriteTest` bị SKIP toàn bộ ở DB local, không tính là đã kiểm
- [x] Soạn script bù dữ liệu 2 phiếu, đã kiểm phần SELECT trên prod; đã chạy thử ROLLBACK rồi COMMIT trên prod 08/12 theo lệnh user
- [x] Push gop_db `ba5fc3c95`, develop `f2df1dcf9`
- [x] Bù dữ liệu 44027 + 44101 trên prod
- [ ] Deploy hrm-api
- [ ] Kiểm lập YC lắp đặt trên giao diện sau deploy

### Checkpoint — 2026-12-08
Vừa xong: push code 2 nhánh, bù dữ liệu 2 phiếu trên prod.
Bước tiếp theo: deploy hrm-api, user thử lập YC lắp đặt.
