# Plan — chặn kiểm kho

- [x] Service chung + sửa PNK (guardInventory, positionOptions)
- [x] PXK: createFromExportRequestLocked / updateAndSend / reExport (`WarehouseExportService::guardInventory`)
- [x] PXH: createFromWarehouseExport / createFromProductExportRequest / updateDraft
- [x] PNH: store (nhánh từ PNK) / update
- [x] Điều chuyển kho: store (2 kho)
- [x] Test `Modules/Finance/Tests/Feature/WarehouseInventoryLockServiceTest.php` 5/5; kiểm ngược code PNK cũ trượt
- [x] Hồi quy: 10 file đạt; 6 file lỗi (PXK Store/UpdateSend/CancelDeny, ContractAnnexDownstream, PxkPhase2/3) lỗi Y HỆT trên HEAD ⇒ có sẵn, không do đợt này
- [ ] Commit/push khi user ra lệnh

- [x] Commit/push develop hrm-api `c5b8a75ab` (03/12/2026)

### Checkpoint — 2026-12-03 17:16
Vừa hoàn thành: chặn xuất/nhập khi kho đang kiểm kê (PXK/PXH/PNH/điều chuyển kho, `WarehouseInventoryLockService`) + sửa lệch mã loại PNK (1/2→0/1). ✓push develop hrm-api `c5b8a75ab`. Test service 5/5.
Đang làm dở: không.
Bước tiếp theo: test API từng màn (chưa có); cherry-pick lên gop_db.
Blocked: không. (6 file test lỗi có sẵn trên HEAD, không do đợt này.)
