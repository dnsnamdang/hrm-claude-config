# Plan — Phiếu điều chuyển hàng: ô Kho vật lý lọc theo công ty đang thao tác

Bug 07/12/2026: kế toán EG thấy cả 31 kho mọi công ty ở ô "Kho vật lý" (`admin/warehouse/product_transfers/create`).
Gốc: `formJs.blade.php:4` dùng `Warehouse::getForSelect()` (không lọc cty/trạng thái); store/update chỉ `exists:warehouses,id`.

- [x] T1. formJs: đổi sang `Warehouse::getByCompany()` (kho đang dùng có kho kế toán thuộc cty đang thao tác); màn Sửa giữ kho phiếu đang dùng nếu nay ngoài danh sách
- [x] T2. Controller store/update: chặn `warehouse_id` ngoài danh sách cty (update cho phép giữ kho cũ của phiếu)
- [x] T3. Kiểm tinker local (DB local không có cty EG → kiểm cty 1): create 7/23 kho; store kho cty khác → "Không hợp lệ"; sửa phiếu 751 (kho ngoài cty) vẫn giữ kho; show render OK. Chưa bấm Playwright, chưa commit.

## Push
- [x] 07/12/2026: develop_02 `74e09dc486` · gop_db `5b7cc7210d` (cherry-pick, không xung đột)

- [ ] Sau deploy: kế toán EG mở màn Lập phiếu, ô Kho vật lý chỉ còn 2 kho

### Checkpoint — 2026-12-07 17:20 (wrap up tự động)
Vừa hoàn thành: T1–T3, ✓push develop_02 `74e09dc486`, gop_db `5b7cc7210d`.
Đang làm dở: không. Mới kiểm bằng tinker, chưa kiểm trình duyệt.
Bước tiếp theo: chờ deploy, nhờ kế toán EG kiểm ô Kho vật lý.
Blocked:
