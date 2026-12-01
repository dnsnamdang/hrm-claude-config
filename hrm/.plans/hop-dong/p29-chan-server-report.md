# Phase 29 — chặn phía server (ERP TanPhatDev)

Repo `wt-merge-gopdb/TanPhatDev` · nhánh `gop_db-p29-chan-server` (từ origin/gop_db 5ea0ae9692) · 26/11/2026.
Không migration, không đụng HRM, chưa push.

## A. Lần tới gốc

Ý đồ Phase 29 (`git show 6b545fc64d`):
- ĐNXK / PXK loại 20/21 (HĐ HRM) chỉ lập trên HRM vì HRM chép `hrm_contract_product_id` xuyên ĐNXK → PXK → PXH.
  Điều kiện ẩn nút dùng `ExportModel::isHrmContractExportType()` = type ∈ {20, 21} (KHÔNG gồm 22; khác `HRM_CONTRACT_TYPES` = {20,21,22}).
- Kho lắp ráp HĐ (`accounting_warehouses.is_contract_assembly = 1`): chỉ lệnh hrm-api `assign:ensure-contract-assembly-warehouses`
  tạo, với `is_import_export_direct = 1`, `warehouse_id = NULL`. Luồng hợp lệ dùng kho này là
  `hrm-api/Modules/Assign/Services/ContractParentImportService.php` (PNK loại 20 + PXH loại 21 tự động, status Hoàn tất = 1)
  — ghi thẳng DB trong hrm-api, KHÔNG gọi controller ERP. Trên ERP không có luồng nào hợp lệ chọn kho này ở form.
- Bộ lọc JS Phase 29 (product_exports create/edit, product_imports create/edit), áp mọi loại phiếu (không xét `form.type`;
  `consignmentAccOk(type)` là điều kiện kho hàng gửi riêng, có sẵn từ trước):
  - nhập/xuất thẳng (từ ĐNXH / YCNH / gộp ĐNXK): `is_import_export_direct && !is_contract_assembly`;
  - qua PXK / PNK kho: `warehouse_id == form.warehouse_id` — kho lắp ráp `warehouse_id = NULL` nên không bao giờ lọt.

| Đường ghi (controller@method · route) | Hiện chặn ở đâu (trước sửa) | Cần chặn / đã làm |
|---|---|---|
| `WarehouseTransfersController@create` · GET `warehouseTransfer.create?warehouse_export_request_id=` | Ẩn nút (WarehouseExportRequestsController:143, show.blade:703). **Server đã chặn gián tiếp**: `canCreateTransfer()` đòi `type == 5` (accessor `getTransferSameStockerAttribute`, WarehouseExportRequest.php:1066-1080) ⇒ loại 20/21 ra `not_found` | Thêm chặn tường minh `isHrmContractExportType()` → redirect về ĐNXK + flash warning |
| `WarehouseTransfersController@store` · POST `warehouseTransfer.store` | Gián tiếp: `canCreateTransfer()` false ⇒ "Không đủ quyền!" | Thêm `rejectHrmContractTransfer()` TRƯỚC validate, JSON `success=false` (khuôn `WarehouseExportsController::rejectHrmContractPxk`) |
| Đường tạo phiếu chuyển kho khác từ ĐNXK | grep `new WarehouseTransfer` / `warehouseTransfer.store`: chỉ có 1 chỗ (store trên) | — |
| `ProductExportsController@store` · POST PXH | Chỉ JS | Từ chối nếu `lots.*.acc_warehouses.*.accounting_warehouse_id` là kho lắp ráp → `responseErrors(...)` (khuôn store) |
| `ProductExportsController@update` | Chỉ JS | Như trên, JSON `$json['success']=false` (khuôn update) |
| `ProductImportsController@store` · POST PNK | Chỉ JS | Như trên, stdClass `success=false` (khuôn controller) |
| `ProductImportsController@update` | Chỉ JS | Như trên |
| JoinExportRequestsController (tồn kho gộp ĐNXK), ProductStockService | Đã lọc server ở Phase 29 (`where is_contract_assembly 0`) — chỉ là đọc tồn | — |

Ghi chú khuôn lỗi: ERP các controller này trả HTTP 200 + `success=false` (không 422) — giữ đúng như vậy.

## B. File:dòng đã sửa

- `app/Model/Warehouse/AccountingWarehouse.php:33-66` — `CONTRACT_ASSEMBLY_FORBIDDEN_MESSAGE` + helper `findContractAssemblyInLots($lots)`
  (gom id kho kế toán ở `lots.*.acc_warehouses.*`, trả kho lắp ráp đầu tiên hoặc null).
- `app/Http/Controllers/Warehouse/ProductExportsController.php:503-507` (store, sau validate) · `:1273-1278` (update, sau validate).
- `app/Http/Controllers/Warehouse/ProductImportsController.php:46` (use) · `:424-429` (store) · `:1151-1156` (update).
- `app/Http/Controllers/Warehouse/WarehouseTransfersController.php:35-53` (const + `rejectHrmContractTransfer`) ·
  `:58-64` (create: redirect `warehouseExportRequest.show` + flash `message`/`alert-type=warning`, như AccountingWarehousesController@edit) ·
  `:172-174` (store, TRƯỚC validate).

`php -l` 4 file: No syntax errors.

## C. Chứng minh không chặn nhầm

1. Chuyển kho: điều kiện chặn = `isHrmContractExportType()` — đúng điều kiện ẩn nút. Loại 5 (điều chuyển cùng thủ kho, loại
   duy nhất `canCreateTransfer()` cho qua) không thuộc {20,21} ⇒ luồng hợp lệ giữ nguyên. Thực tế chặn mới là lớp phòng thủ
   thêm: trước đây server đã từ chối qua `canCreateTransfer()`.
2. Kho lắp ráp ở PXH/PNK: tập bị từ chối ⊆ tập JS KHÔNG BAO GIỜ đưa ra:
   - thẳng: JS loại trừ `is_contract_assembly` tường minh;
   - qua PXK/PNK kho: JS chỉ đưa kho có `warehouse_id == phiếu.warehouse_id` (phiếu qua kho luôn có kho vật lý), kho lắp ráp
     `warehouse_id = NULL` (lệnh tạo đặt NULL; ERP `AccountingWarehousesController@edit/update/delete` chặn; HRM
     `AccountingWarehouseCatalog::isCanEdit()` false) ⇒ không lọt.
   Không xét loại phiếu, giống JS. Kho thường (`is_contract_assembly = 0`) không bị ảnh hưởng.
3. Luồng hợp lệ dùng kho lắp ráp (ContractParentImportService) chạy trong hrm-api, không qua 4 action ERP. PXH/PNK tự động
   có status 1 ⇒ ERP `canEdit()` (đòi status 3) không cho mở sửa ⇒ update ERP không bao giờ nhận phiếu đó hợp lệ.
4. Không kiểm được bằng dữ liệu: DB local `db_gop_6_11` chưa có cột `is_contract_assembly` (migration hrm-api
   `2026_11_09_000002` chưa chạy local) — đã thử query, báo Unknown column. Kiểm bằng đọc code.

## Ca thử tay đề xuất (ERP không có test tự động)

1. ĐNXK loại 5 (cùng thủ kho) đã duyệt → Tạo phiếu điều chuyển kho → lưu: thành công như cũ.
2. ĐNXK loại 20 hoặc 21: mở tay `/warehouse_transfers/create?warehouse_export_request_id=<id>` → về trang ĐNXK, toast vàng.
   POST `warehouseTransfer.store` với id đó → `success=false`, message HĐ HRM.
3. PXH thẳng từ ĐNXH thường, kho thẳng thường → lưu OK. Sửa request (DevTools) đổi `accounting_warehouse_id` sang kho lắp ráp
   → `success=false` "Kho lắp ráp hợp đồng…". Lặp lại cho Sửa PXH nháp.
4. PXH qua PXK (không thẳng) → lưu OK; chèn kho lắp ráp → bị từ chối.
5. PNK thẳng từ YCNH + PNK qua phiếu nhập kho: lưu OK; chèn kho lắp ráp → bị từ chối (store + update).
6. Hoàn tất PXH loại 20 trên HRM → PNK 20 + PXH 21 tự động vào kho lắp ráp vẫn sinh bình thường (luồng HRM, không đổi).

## Mối lo / còn tồn

- `isHrmContractExportType()` chỉ {20,21}, không gồm 22 (Phase 38). Giữ khớp nút UI theo yêu cầu; ĐNXK 22 không thể chuyển
  kho vì `canCreateTransfer()` đòi loại 5. Nếu muốn PXK loại 22 cũng chỉ lập ở HRM thì là việc riêng (sửa hàm sẽ đổi cả nút Tạo/Sửa/Xuất lại PXK).
- Helper truy vấn cột `is_contract_assembly`: DB ERP chưa chạy migration hrm-api sẽ lỗi SQL khi lưu PXH/PNK — nhưng Phase 29
  đã phụ thuộc cột này (`getByCompany` select cột ở trang create), nên không thêm điều kiện tiên quyết mới.
- Popup kế toán ở show.blade PXH/PNK dùng `getForSelect()` không lọc kho lắp ráp — Phase 29 không lọc ở đó; chưa kiểm popup đó có ghi đổi kho kế toán về server hay không (ngoài phạm vi).

## Bổ sung (commit 2) — id kho kế toán phải là số nguyên thuần

- Security review: bản 1 ép `(int)` rồi so ⇒ "12.9" thành 12 qua cửa, còn MySQL lưu giá trị gốc có thể làm tròn thành 13 (kho lắp ráp).
- Đổi helper thành `AccountingWarehouse::contractAssemblyLotsError($lots)` trả câu lỗi / null: mọi `accounting_warehouse_id`
  không rỗng phải là int > 0 hoặc chuỗi chỉ chữ số (không trim, không cast), sai ⇒ "Kho kế toán không hợp lệ."; đúng định dạng
  mới tra kho lắp ráp bằng chính giá trị gốc. 4 chỗ gọi trả `success=false` cùng khuôn cũ.
- Đã kiểm: giá trị được lưu (`$w->accounting_warehouse_id = $acc['accounting_warehouse_id']`) lấy từ CHÍNH mảng đã kiểm —
  PXH `$dataStore['lots']` (store vòng :752, update :1441), PNK `$lots` (store :609, update :1301); không có chuẩn hoá / gán lại giữa chừng.
- Rule validate hiện có KHÔNG có `integer`: PXH `required|exists:accounting_warehouses,id`; PNK store chỉ `required_unless:...qty,0`
  (không cả `exists`); PNK update `required_unless|exists`. Kiểm định dạng chỉ nằm trong helper.
- Thử phần kiểm định dạng bằng php -r: '12.9', '13abc', ' 13', '0', '-1', 12.9, 0, true ⇒ INVALID; '13', '013', 13 ⇒ ok.
  ('013' MySQL hiểu là 13, đúng id đã tra). Chưa chạy được qua Laravel (worktree không có vendor/).
