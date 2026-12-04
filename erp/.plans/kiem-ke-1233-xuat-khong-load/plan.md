# Lập phiếu xuất kiểm kê từ EG.KKK-01233 không load được dữ liệu (04/12/2026)

URL: `/admin/warehouse/warehouse_inventory_exports/create?self_inventory_id=1233` (Green, cty 9, kho 28, phiếu đã duyệt status 4).

## Điều tra (prod hrm_erp_gop, chỉ SELECT)
- FE `formJs.getParentInfo()` → `getWarehouseIdsInventory` ([28]) → `getSelfInventory()` → `GET self_inventories/1233/getForWarehouseInventoryExport?warehouse_id=28`.
- BE `SelfInventoriesController::getForWarehouseInventoryExport`: `canInventoryExport()` → `needInventoryExport()` lặp lazy `products → positions → details → results`; sau đó `getForWarehouseInventoryExport()` lặp lại cùng cây (đã cache relation) + mỗi dòng `Product::findOrFail` + `basePriceFor`.
- Phiếu 1233: 622 hàng, 710 vị trí, 816 chi tiết/kết quả, 520 dòng chênh âm cần xuất. Chưa có phiếu xuất/nhập kiểm kê.
- 4 bảng `self_inventory_products` (21k), `_positions` (22k), `_position_details` (33k), `_position_detail_results` (33k) CHỈ có PK — không index `parent_id` / `self_inventory_product_position_detail_id` / `self_inventory_id`.
- ≈ 2,150 query lazy × 13–50 ms full scan ≈ 60 s ⇒ quá timeout.

## Tasks
- [x] Đo thật: lần đo trỏ prod bị treo vì `php artisan tinker <file>` vào chế độ tương tác (phải dùng `tinker < file`), KHÔNG phải số đo. Đo local phiếu 843 (477 hàng, 1.458 query): không index 25,7 s → có index 1,3 s.
- [x] 04/12 user duyệt "chạy qua migrate": `database/migrations/2026_12_04_120000_add_indexes_for_self_inventory_tree.php` (5 index, idempotent, có down). Đã chạy up/down/up trên erp_hrm_check OK.
- [x] 04/12 push: develop_02 `cbc6d2fbe2`, gop_db `30ea254725` (cherry-pick qua worktree tạm, đã xoá).
- [ ] Deploy + `php artisan migrate` trên prod (user) → mở lại màn 1233.
- [ ] (tuỳ chọn, hàm dùng chung — hỏi trước) eager load `products.positions.details.results` trong `needInventoryExport/needTransfer/needInventoryImport/getForWarehouseInventory*`.

### Checkpoint — 2026-12-04 17:15 (wrap up tự động)
Vừa hoàn thành: migration 5 index + push develop_02 `cbc6d2fbe2` / gop_db `30ea254725`.
Đang làm dở: —
Bước tiếp theo: user deploy + `php artisan migrate` prod → mở lại màn 1233; (tuỳ chọn) eager load hàm dùng chung. Ghi chú: EG.KKK-01233 "dữ liệu gửi lên quá lớn" = PDF đính kèm > 30MB (CheckPayloadSize), user nén PDF; EG.KKK-01216 "không có quyền" = đổi phiên đăng nhập sang tài khoản trùng tên (1756) — không sửa code.
Blocked: —
