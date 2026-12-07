# Plan — Chặn phiếu xuất nhập dở dang khi chuyển kiểm kê sang "Đang kiểm"

- [x] Kiểm code mới nhất ERP develop_02 + HRM develop: CHƯA có (xem design.md)
- [x] Chốt: chặn + làm cả ERP và HRM + được thay checkPending (07/12)
- [x] Khảo sát trạng thái/link/quyền xem 6 loại phiếu (ERP + HRM) — kết quả ở design.md mục "Khảo sát"
- [x] Lên plan chi tiết

## Định nghĩa "dở dang" (dùng chung ERP + HRM)
Phiếu có ≥1 hàng thuộc phiếu kiểm kê, tại kho đang kiểm:
| Loại | Bảng (hàng ở) | Kho | Dở dang |
|---|---|---|---|
| Phiếu nhập kho | warehouse_imports (warehouse_import_lots.product_id) | warehouse_id | status IN (2 Chờ duyệt, 3 Đang tạo, 4 Không duyệt, 7 Đang hạch toán) |
| Phiếu xuất kho | warehouse_exports (warehouse_export_lots.product_id) | warehouse_id | status IN (2, 3, 4, 7) |
| Phiếu nhập hàng | product_imports (product_import_details.product_id) | warehouse_id | status = 3 Đang tạo |
| Phiếu xuất hàng | product_exports (product_export_details.product_id) | warehouse_id | status = 3 Đang tạo (12/13 = đã xong) |
| Điều chuyển vị trí | position_transfers (position_transfer_details.product_id) | warehouse_id | status = 3 Đang tạo |
| Điều chuyển kho | warehouse_transfers (warehouse_transfer_lots.product_id) | from_ hoặc to_warehouse_id | status IN (2 Chờ duyệt, 3 Đang tạo) |
Không tính: Đã hủy (8), Đã xuất/nhập lại (5/6), đã hạch toán/hoàn thành. Xét MỌI hàng.
Kết quả mỗi dòng: id, code, type (key loại), type_name, product_codes (các mã hàng vướng), created_by + creator_label `Tên - Mã phòng - Mã NV`, status, status_name, can_view, url.

## ERP (TanPhatDev, develop_02)
- [x] E1. Service `app/Services/Warehouse/PendingWarehouseDocumentService.php`: `find(array $productIds, array $warehouseIds): array` (6 truy vấn, gom mã hàng theo phiếu, can_view gọi `canView()` của model, url = route show). Helper nhãn NV mới `FormatHelper::employeeOptionLabel()`.
- [x] E2. Endpoint `POST admin/warehouse/pending_documents` (JSON danh sách) + `POST .../pending_documents/export` (Excel Maatwebsite, chạy lại truy vấn theo products/warehouses + bộ lọc, KHÔNG nhận dữ liệu từ client).
- [x] E3. Chặn BE khi status = DANG_KIEM: SelfInventoriesController store/update, SelfInventoryRequestController store/update, PositionInventoriesController store/update → `responseErrors(message, ['pending_documents' => rows])`. Thay 3 hàm `checkPending` cũ (gỡ hoặc trỏ sang service). Kiểm phiếu kiểm kê vị trí type 1 có bước chuyển Đang kiểm không.
- [x] E4. Partial popup `resources/views/partials/modals/pendingDocuments.blade.php` + JS: bảng STT · Số phiếu (link nếu can_view) · Loại phiếu · Hàng hóa · Người tạo · Trạng thái; 3 bộ lọc (người tạo / loại phiếu / trạng thái) lọc trên kết quả; nút Xuất Excel. Nút "Kiểm tra phiếu dở dang" trên 3 form; submit(1) lỗi có `pending_documents` → mở popup.
- [x] E5. Kiểm: tinker gọi service trên DB local; Playwright 3 màn (chặn khi có phiếu dở dang, lưu nháp không chặn, link, lọc, Excel).

### Ghi chú làm ERP (07/12)
- E2: search nhận nguyên `submit_data` của form (`products[]` hoặc `items` JSON) → `{rows, query}`; Excel form POST `payload` JSON {products, warehouses, created_by[], type[], status[] "type:status"}.
- E3: chặn thêm `PositionInventoryResultsController` store/update (kiểm kê vị trí loại 1, `submit(1)` = Đang kiểm). Lỗi chặn: `errors.pending_documents` + `errors.pending_query`. Đã gỡ 3 `checkPending` (SelfInventory/PositionInventory/SelfInventoryRequest); `Inventory::checkPending` (màn cũ, status 2) GIỮ, ngoài phạm vi. SelfInventoryRequestAll không có Đang kiểm → không chặn.
- E4: partial `partials/modals/pendingDocuments.blade.php` (JS thuần, ng-non-bindable, `PendingDocuments.handle/check`), gắn 8 view create/edit của self_inventories, self_inventory_requests, position_inventories, position_inventory_results.
- E5 Playwright 07/12 (KKK-00846, NV 917): Lưu & gửi → chặn, popup 15 phiếu (14 link, PXH không quyền xem → không link), lọc loại PXH → 1/15, Excel đúng 1 dòng; phiếu giữ status 3.
- Kiểm tinker DB local: kho 2, 6.731 hàng → 61 phiếu (18 PNK, 42 PXK, 1 PNH), 2,3s; can_view + nhãn NV đúng.

## HRM (hrm-api + hrm-client, develop)
Worktree nhánh `feature/pending-docs-inventory` (từ origin/develop `7c92520bc`): `hrm-api/.worktrees/hrm-api-pending`, `hrm-client/.worktrees/hrm-client-pending`.

- [x] H1. Service `Modules/Finance/Services/PendingWarehouseDocumentService.php` (cùng định nghĩa), can_view theo scopedQuery/canView của từng loại (PXK/PXH/PDCK dùng điều kiện scope của controller tương ứng), url = trang chi tiết HRM. Thay `SelfInventoryRequestWriteService::pendingVouchers`.
- [x] H2. API `POST finance/pending-warehouse-documents` + chặn 422 `data.pending_documents` ở store/update khi status = DANG_KIEM: SelfInventoryRequest, SelfInventory (bỏ ghi chú "giữ y ERP" 20/10), PositionInventory, PositionInventoryResult.
- [x] H3. FE: thay `PendingVouchersModal.vue` (đã xoá) bằng `components/warehouse/PendingWarehouseDocumentsModal.vue` (V2BaseModal xl, 3 V2BaseSelectInModal lọc trên kết quả, trạng thái lọc theo khoá `type:status`, V2BaseTableScroll, badge `status_color` BE, Xuất Excel `exportDomTablesToExcel`); gắn 4 form + nút "Kiểm tra phiếu dở dang".
- [~] H4. Kiểm Playwright 07/12 trên server riêng của worktree (API :8002, client :3002):
  - Kế hoạch KK theo hàng hóa (create, kho 1, 10 hàng): nút Kiểm tra → 19 phiếu, 16 link (3 không quyền xem → không link), lọc loại PXK → statusOptions còn "Chờ duyệt/Đang tạo", lọc Đang tạo → 3 dòng; Excel tải `Phieu_do_dang_kehoach_kiem_ke_hang_hoa.xlsx`; link mở tab mới `/finance/warehouse-exports/30047`. "Lưu và kiểm" → 422 + popup 19 phiếu, không lưu.
  - 3 form còn lại (phiếu KK hàng hóa, kế hoạch KK vị trí, phiếu KK vị trí): nút có, form trống → toast "Vui lòng chọn kho và hàng hóa…"; payload đúng dạng service đọc (curl API tra cứu dạng `warehouses+products` và `warehouse_id+items[].products[]` đều ra 19). Chưa bấm "Lưu và gửi" thật trên 3 form này (cần dựng vị trí/tồn đủ), chặn 422 dùng chung code `pendingResponse` đã thấy ở 4 controller.
  - Chưa viết phpunit.

## Push
- [x] 07/12/2026 user cho push: ERP develop_02 `1c2cc1d778` · gop_db `668fb60284`; hrm-api develop `20861870e` · gop_db `f56438e8f`; hrm-client develop `b0a43a29b` · gop_db `a80a79abc`.

### Checkpoint — 2026-12-07 17:20 (wrap up tự động)
Vừa hoàn thành: code cả ERP và HRM, ✓push develop + gop_db (hash ở mục Push). Playwright đạt ở ERP (KKK-00846) và HRM kế hoạch kiểm kê theo hàng hóa.
Đang làm dở: H4, chưa bấm "Lưu và gửi" thật ở 3 form HRM còn lại; chưa viết/chạy phpunit; chưa thử lại UI sau rebase.
Bước tiếp theo: chờ deploy rồi kiểm 3 form HRM còn lại.
Blocked:
