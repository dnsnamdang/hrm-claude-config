# Chặn xuất / nhập khi hàng – vị trí đang kiểm kho (port ERP)

**STATUS:** ✓ code + test local 03/12/2026 — CHƯA commit/push.

## Nguồn ERP
- `Product::checkInventory($ids, $warehouse_id)` — `self_inventories.status IN (1 Đang kiểm, 2 Chờ KT duyệt)`, theo kho (`self_inventory_has_warehouses`).
- `Position::checkInventory($ids)` — `position_inventories` (type 0 kế hoạch + status 1) HOẶC (type 1 phiếu + status 1, 2).
- Chặn khi thủ kho LẬP/SỬA phiếu kho; không chặn ở yêu cầu/đề nghị, không chặn lúc duyệt.

| Màn | ERP | Kiểm |
|---|---|---|
| PXK | store :401, update :870, reExportStore :1608 | hàng + vị trí |
| PNK | store :595, update :935, reImportStore :1581 | hàng + vị trí |
| PXH | store :536 (khi có kho), update :1269 (dòng đang lưu) | hàng |
| PNH | store :474 (nguồn PNK), update :1167 | hàng |
| Điều chuyển kho | store :215 (kho xuất + kho nhập) | hàng — "Có hàng đang kiểm kho!" |

## HRM
- Service chung `Modules/Finance/Services/WarehouseInventoryLockService`: `assertNotInInventory()` (ném 422 "Hàng X đang kiểm kho!" / "Vị trí Y đang kiểm kho"), `lotPositionIds()`.
- Lỗi cũ PNK: hàm riêng so `type 1/2` (ERP 0/1) ⇒ kế hoạch kiểm kê không chặn vị trí, cả ô chọn vị trí. Đã thay bằng service chung.
- Điều chuyển vị trí / điều chuyển hàng: đã có sẵn, không đổi.
