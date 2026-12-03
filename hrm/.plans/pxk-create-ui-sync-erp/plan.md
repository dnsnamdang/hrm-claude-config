# Plan — đồng bộ UI Lập/Sửa PXK theo ERP

STATUS: XONG — đã push develop 03/12/2026 (hrm-api 5da5b2bca, hrm-client 3814dfb34)

- [x] BE `WarehouseExportController`: create-data + edit-data trả thêm model/mã/thương hiệu/ảnh, danh sách đơn vị, số lô, người đề nghị, KH, receiver_id (receiver_name theo `employeeOptionLabel`)
- [x] BE store/update: `receiver_id` required|exists:employees,id (ERP :286/:718) + sửa payload test
- [x] FE component `PxkProductTable.vue` (bảng phẳng ERP, ĐV xuất, tổng cộng) + `PxkGeneralInfo.vue` + util `utils/warehouse-export/pxkRows.js`
- [x] FE create.vue + _id/edit.vue: thẻ thông tin theo ERP, Người nhận hàng, ẩn Vận chuyển loại 5/9/10/16
- [x] Verify: php -l OK; phpunit WarehouseExportHttpTest (4) + StockerView (8) OK, StockerEdit/PickWrite SKIP (thiếu fixture local); Playwright 127.0.0.1:3000 ĐNXK local 31048 → tạo PXK nháp (validate người nhận / vượt tồn / vượt SL đề nghị) → Sửa → Lưu OK; dữ liệu test đã huỷ + trả ĐNXK về 2

## Còn hở (đã báo user)
- Tab Bốc xếp: PXK HRM chưa có BE (chỉ ProductExport có).
- Hàng theo tab HĐ (`tabs: []`) chưa hỗ trợ.
- Tồn vị trí HRM không lọc theo công ty như popup ERP.
- Loại 20/21 (HRM) coi như có giao hàng.
- Danh sách người nhận lấy từ `assign/tasks/employees` (pattern re-export.vue) — có thể hẹp hơn ERP.

## Phase 2 — làm các phần còn khác (user yêu cầu 03/12/2026)
- [x] P2.1 BE create-data: `type_name` = `WarehouseExport::typeName` (ERP findType ALL_EXPORT_TYPES) — đồng nhất tạo/sửa
- [x] P2.2 BE `stockPositions` lọc `warehouse_import_lots.company_id` (tạo: cty ĐNXK, sửa: cty PXK) — ERP searchWithProduct/getLotsInPosition
- [x] P2.3 BE người nhận: options = NV status=1 (+người nhận hiện tại) kèm mã phòng — ERP Employee::getEmployeeActive
- [x] P2.4 BE tabs HĐ: create-data từ warehouse_export_request_tabs (need_export, bỏ tab rỗng); edit-data từ warehouse_export_tabs; validate + khớp tổng nhóm + check KM loại 15; syncTabs theo ERP
- [x] P2.5 BE Bốc xếp PXK (type 2 'export'): rules + tổng chia NV, lưu ở tạo/sửa, edit-data trả arrange + executors; arrange_goods theo cty
- [x] P2.6 FE NO_DELIVERY_TYPES thêm 20, 21 (ERP getHasDeliveryTypes)
- [x] P2.7 FE: người nhận từ options mới; bảng nhóm HĐ (PxkTabTable); thẻ Bốc xếp (ArrangeDeliveryForm + prop goods tuỳ chọn); payload tabs/arrange/executors + map lỗi 422
- [x] P2.8 Verify php -l, phpunit, Playwright local

### Kết quả verify phase 2 (03/12/2026)
- php -l OK; phpunit WarehouseExportHttpTest OK (4), PickWrite SKIP (thiếu fixture). WarehouseExportStoreTest/UpdateSendTest lỗi SẴN (fixture chọn ĐNXK không ở trạng thái 2 → `lockPendingForUpdate`), không do phase 2.
- Playwright ĐNXK local 31049: lệch tổng nhóm → lỗi "Số lượng hàng hóa ở các nhóm không khớp…"; bốc xếp thuê NV thiếu NV → lỗi dưới ô; lưu đủ → PXK 30412 có tab + bốc xếp + NV; Sửa → nạp lại đúng, đổi khối lượng/tiền NV → lưu không nhân bản dòng. Đã huỷ PXK test, trả ĐNXK về 2, xoá warehouse_stockers tạm id 315.
- Sửa thêm khi verify: câu báo 422 đầu form hiện tiếng Việt (`submitErrorMessage`); BE tự lấy họ tên NV bốc xếp nếu FE không gửi; màn Sửa luôn trả kèm loại bốc xếp đang dùng (dù ngừng/khác cty, cờ `is_locked`).
- Sửa hàm dùng chung `ArrangeDeliveryForm.vue` (PNK dùng chung): thêm prop `goodsOptions` (mặc định null ⇒ PNK như cũ) + truyền `is_locked` vào option.
- Ngoài phạm vi: Xuất lại (reExport) chưa có tab/bốc xếp.

### Checkpoint — 2026-12-03 17:16
Vừa hoàn thành: Phase 1 + Phase 2 (người nhận bắt buộc, bảng phẳng, tab nhóm HĐ, Bốc xếp, tồn theo cty, loại 20/21 không giao hàng). ✓push develop hrm-api `5da5b2bca`, hrm-client `3814dfb34` (kèm đổi tên nút "Lưu và gửi").
Đang làm dở: không.
Bước tiếp theo: user xác nhận việc sửa component dùng chung `ArrangeDeliveryForm.vue` (prop `goodsOptions`, PNK mặc định như cũ); cherry-pick gop_db; Xuất lại (reExport) ngoài phạm vi.
Blocked: không.
