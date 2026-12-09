# ĐNXK loại 14 lập trên HRM không ghi nhóm HĐ hãng → không lập được YC lắp đặt bàn giao

**Triệu chứng (08/12/2026):** PYCXH-49685 "Đã đề nghị", HĐ 32160, nhưng ERP không lập được YC lắp đặt bàn giao.

**Quy tắc đúng:** chỉ cần ĐNXK đã GỬI, không cần xuất kho thật. `firm_contract_tab_products.warehouse_exported_qty` được cộng lúc gửi ĐNXK (ERP `WarehouseExportRequest::updateWarehouse`), màn lập YC lắp đặt lọc theo cột này > 0 và `need_repair = 1`.

**Nguyên nhân:** HRM `WarehouseExportRequestService::createFromExportRequest` / `updateDraft` với loại 14 không ghi `warehouse_export_request_tabs` + `_tab_products`, để `firm_contract_id` NULL và không cộng `warehouse_exported_qty` / `need_repair`. Phiếu lập trên ERP làm đủ.

**Phạm vi prod (từ 01/09):** 2 phiếu, đều lập 08/12: 44027 (PYCXH-49685) và 44101 (PYCXH-49765).

**Cách sửa:** ghi tab từ dòng YCXH `need_export = 1`, SL > 0 (bám ERP syncTabs); cộng khi gửi. Một hàng nằm ở nhiều nhóm thì rải SL lần lượt. Xuất kho không cộng lần 2 (PXH chỉ cộng cột này khi `is_export_direct`).

**2 phiếu cũ, chọn 1 trong 2:**
1. Sau khi deploy: thủ kho Từ chối, người lập gửi lại trên HRM. Đã có test.
2. Chạy `bu-du-lieu-44027-44101.sql` (mặc định ROLLBACK), cần lệnh của user.
Không làm cả hai cho cùng một phiếu khi phiếu đang chờ duyệt đã có tab (script tự bỏ qua).
