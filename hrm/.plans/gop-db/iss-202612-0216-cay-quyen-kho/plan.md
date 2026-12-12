# Cây quyền Kho — chị Thúy báo 10/12 (ISS-202612-0216 → 0226) — @junfoke

10 vấn đề trên HRM prod (Công việc › Vấn đề), giao Lê Mạnh Trí. Catalog: `hrm-api/app/Support/Permissions/Catalog/warehouse.php`
(nhánh gop_db). ERP (TanPhatDev) kiểm quyền bằng CÙNG mã ⇒ tách/đổi mã phải sửa cả ERP; chỉ đổi nhóm (subsystem/feature) thì chỉ catalog-sync.

## Phase 1 — Rà code, trả lời câu hỏi (12/12)

- [x] **0216 Bàn giao lắp đặt** (`warehouse.ban_giao_lap_dat.create`, chỉ ERP): KHÔNG kiểm ở đâu như cổng; ERP dùng làm danh sách
  "nhân viên bàn giao" để chọn trên Biên bản bàn giao (`handover_records/create|edit`, `searchEmployeeType`). ⇒ Chuyển sang
  CSKH sau bán › "Bàn giao, lắp đặt" (feature đã có). Giữ nguyên mã ⇒ không đụng ERP.
- [x] **0217 Thủ kho** (`warehouse.thu_kho.manage`) đang gánh:
  - ERP: Báo cáo kho (XNT, Thẻ kho, Báo cáo nhiều kho, Tồn theo mặt hàng, Tồn theo vị trí) — routes/web.php 1545-1573;
    Tồn kho đầu kỳ (1675); Chuyến xe chở hàng (2023) + Chuyến xe khác (5803) gate cả màn; danh sách ĐN xuất kho / ĐN nhập kho
    của kho mình phụ trách; ô dashboard "Phiếu ĐN xuất kho chờ duyệt"; tạo phiếu báo hàng thừa thiếu (WarehouseImport:1394).
  - HRM: Thẻ kho (StockCardReportService), Chuyến xe chở hàng / Chuyến xe khác (+ Trung tâm phê duyệt), ĐN nhập kho (nhánh thủ kho).
  - Dữ liệu còn bị giới hạn theo "là thủ kho của kho" trong DM Kho (`warehouse_stockers`).
- [x] **0219 Xem phiếu xuất nhập kho** (tên cũ "Xem tất cả phiếu xuất nhập kho", cờ không phạm vi): thủ kho xem mọi phiếu nhập
  kho + phiếu xuất kho (trừ đã huỷ) của các kho mình phụ trách. ERP WarehouseExport:927/1096, WarehouseImport:1132/1413;
  HRM WarehouseImport::PERMISSION_VIEW_STOCKER, WarehouseExportController:50.
- [x] **0220 Vận chuyển - Bốc xếp**: không quyền Xem nào có mức Bộ phận; Báo cáo bốc xếp, Báo cáo vận chuyển, Phiếu hạch toán VC
  chỉ có Tổng cty/Cty. Code ERP các màn này chỉ xử lý GROUP/COMPANY (còn lại = của mình) ⇒ thêm mức là phải viết lọc phòng/bộ phận.
- [x] **0221 Kho mọi công ty / Giữ hàng mọi công ty** (chỉ ERP, chỉ mức Tổng cty): ERP vẫn dùng nhiều (DS kho, kho kế toán, vị trí,
  báo cáo kho, tồn kho trên hàng hoá; xem giữ hàng mọi công ty ở màn Giữ hàng) ⇒ còn ERP thì chưa bỏ được.
- [x] **0222 Xem phiếu xuất kho điều chỉnh kiểm kê**: ERP WarehouseInventoryExport:252 chỉ GROUP/COMPANY, còn lại = mình lập.
  "Xem phiếu nhập kho điều chỉnh kiểm kê" cũng y vậy.
- [x] **0223 Quản lý kho** (`warehouse.kho.manage`): cổng toàn bộ nhóm danh mục Kho vật lý, Kho kế toán, Nhà kho, Dãy, Khoang,
  Vị trí, Kiện (xem + thêm/sửa/xoá/import) — HRM MasterData routes 325, menu warehouse.js 143-149; + API `/warehouse-tracking`.
  ERP thêm Nhóm kho (menu đã ẩn).
- [x] **0224 Điều chuyển vị trí**: "Xem điều chuyển vị trí" chỉ Tổng cty/Cty; "Xem điều chuyển vị trí theo kho" = thủ kho xem phiếu
  điều chuyển vị trí của các kho mình phụ trách (ERP PositionTransfer:216).
- [x] **0225 Điều chuyển kho**: không có quyền tạo — ERP cho tạo khi là THỦ KHO của kho trên ĐN xuất kho loại "xuất điều chuyển
  cùng thủ kho" (đã duyệt); duyệt = kế toán kho của kho nguồn. HRM có "Xem phiếu điều chuyển kho" (4 mức, chỉ HRM); menu HRM
  "Điều chuyển kho" không gắn quyền.
- [x] **0226 Quản lý phiếu xử lý thừa thiếu nhập kho** (chỉ ERP): xem mọi phiếu; sửa phiếu (Đang tạo/Từ chối/Chờ…) của công ty
  mình kể cả người khác lập; hạch toán bổ sung khi phiếu đã duyệt chờ hạch toán BS (InventoryDiscrepancyHandlingImport:108-136).

## Phase 2 — 0216 chuyển nhóm quyền Bàn giao lắp đặt (12/12) — worktree `hrm-api/.worktrees/iss-0216`, nhánh `task_iss_0216` (từ origin/gop_db 2b78b353bb, không track)
- [x] Chuyển mục `warehouse.ban_giao_lap_dat.create` từ Catalog/warehouse.php sang Catalog/customer_care.php, đặt sau
  "Nhân viên bảo hành": Kinh doanh - Tài chính › CSKH sau bán › Bàn giao, lắp đặt. Giữ nguyên mã (tiền lệ mã warehouse.* nằm ở finance.php).
- [x] Kiểm: php -l; toàn catalog 1016 mã, 0 trùng; PermissionCatalogTest 10/10 OK; CatalogContentTest 4 fail — bản gốc gop_db
  fail y hệt 4 ca (DB local lệch), không do lần sửa; `permission:catalog-sync --dry-run` báo "Sửa: warehouse.ban_giao_lap_dat.create".
- [x] Commit + đẩy lên gop_db (chung commit api `46d6a7e83` với Phase 3, 12/12); deploy prod bằng ~/build_tpe.sh (tự catalog-sync) ⇒ không cần sửa ERP.

## Phase 3 — Các mã còn lại (0219, 0220, 0222, 0224 cần sửa; 0217, 0221, 0223, 0225, 0226 chỉ trả lời)
- [x] 12/12 User đính chính: 0217 CHỈ hỏi quyền Thủ kho làm được gì, chưa yêu cầu tách ⇒ soạn câu trả lời gửi user.
- [x] 12/12 User chốt: phạm vi theo cách (A) = phòng ban/bộ phận GHI TRÊN PHIẾU (DataScope `record_unit`); 0219 tách 2 quyền;
  0220 thêm mức cho danh sách phiếu, BỎ QUA 2 báo cáo (bốc xếp, vận chuyển); 0224 = thêm mức PB/BP cho "Xem điều chuyển vị trí"
  + trả lời tác dụng "theo kho" (KHÔNG đổi tên, KHÔNG bỏ quyền).
- Quyết định kỹ thuật: dùng helper dùng chung của từng bên — HRM `HrmScopeContext::applyCurrent` (PB/BP = phòng/bộ phận MÌNH
  QUẢN LÝ), ERP `ErpScopeContext::applyCurrent` (PB/BP = phòng/bộ phận MÌNH THUỘC). Giữ hành vi cũ "không có mã Xem ⇒ thấy phiếu
  mình lập" (helper trả rỗng nếu không có mã ⇒ chỉ gọi helper khi có mã). Worktree ERP `TanPhatDev/.worktrees/iss-0216`
  nhánh `task_iss_0216` (từ origin/gop_db d55a34ee1b).
- [x] 0219 Catalog: gỡ `warehouse.phieu_xuat_nhap_kho.view`, thêm `warehouse.phieu_nhap_kho_kho_phu_trach.view` (Nhập kho) +
  `warehouse.phieu_xuat_kho_kho_phu_trach.view` (Xuất kho), legacy dời sang; lệnh `rbac:grant-phieu-xuat-nhap-kho-split` (khuôn Giữ hàng).
- [x] 0219 ERP: WarehouseExport (list + canView) + route warehouseExport.all → mã xuất; WarehouseImport (list + canView) → mã nhập.
- [x] 0219 HRM: WarehouseExportController → mã xuất; WarehouseImport::PERMISSION_VIEW_STOCKER → mã nhập.
- [x] 0222 Catalog scopes [2,3,4]; ERP WarehouseInventoryExport list; HRM WarehouseInventoryExport + FE is_company.
- [x] 0224 Catalog scopes [1,2,3,4]; ERP PositionTransfer list; HRM PositionTransfer.
- [x] 0220 Catalog: chuyến xe, hợp đồng VC, đề nghị TT VC, tổng hợp giá VC đề xuất thêm 1; phiếu hạch toán VC thêm 1,2.
  ERP: DeliveryTrip, OtherDeliveryTrip, DeliveryPaymentRequest, OtherDeliveryPaymentRequest, EmployeeDeliveryPayment,
  DeliveryTripAccounting, OtherDeliveryTripAccounting, DeliveryCostSummary (+ blade cờ is_boss…). HRM: DeliveryTrip,
  OtherDeliveryTrip, DeliveryContract, DeliveryCostSummary (+ menu transport.js). Rà Trung tâm phê duyệt (Transport Definitions).
- [x] FE menu `transport.js`: Tổng hợp giá VC + HĐ VC gate `codes` (tên cũ chỉ 3 mức ⇒ mức Bộ phận mất menu). Worktree
  `hrm-client/.worktrees/iss-0216` nhánh `task_iss_0216`. Trung tâm phê duyệt: DeliveryContractDefinition thêm nhánh Bộ phận;
  DeliveryCostSummary/OtherDeliveryTrip/DeliveryTrip đã cho người duyệt cùng công ty ⇒ không đổi.
- [x] Test: test tạm (scratchpad, sync catalog TRONG transaction) 6/6 + StockerListScope sau sync 2/2 + lệnh grant (44 vai trò,
  88 lượt, chạy lại 0). So bản gốc gop_db: không phát sinh lỗi mới (các lỗi còn lại có sẵn do dữ liệu local). DB chung không đổi.
- [x] Commit/push 3 repo lên gop_db (12/12): api `46d6a7e83`, client `09883420d`, ERP `88fc9d87f3` (ERP đẩy SAU khi prod chạy xong build_tpe.sh + lệnh grant).
- [ ] Chưa: Playwright local (cần sync catalog vào DB local — chờ user), `approval-inbox:verify`.

### Checkpoint — 12/12/2026
Vừa hoàn thành: code 0219/0220/0222/0224 cả ERP + HRM BE + FE menu; test BE.
Bước tiếp theo: user duyệt → commit 3 nhánh task_iss_0216; deploy `~/build_tpe.sh` → `php artisan rbac:grant-phieu-xuat-nhap-kho-split` → push ERP.

### Checkpoint — 12/12/2026 (commit)
Vừa hoàn thành: hrm-api 46d6a7e83 + hrm-client 09883420d đã lên gop_db; ERP 88fc9d87f3 mới push nhánh task_iss_0216
(ERP tự deploy khi push gop_db ⇒ chờ build_tpe.sh sync mã mới rồi mới đưa lên gop_db).
Bước tiếp theo: user chạy ~/build_tpe.sh → php artisan rbac:grant-phieu-xuat-nhap-kho-split → push ERP task_iss_0216 lên gop_db.

### Checkpoint — 12/12/2026 (deploy)
Prod: user chạy build_tpe.sh + rbac:grant-phieu-xuat-nhap-kho-split (49 vai trò / 98 lượt). ERP 88fc9d87f3 đã lên gop_db.
Bước tiếp theo: thử thủ kho trên prod; cấp mức Phòng ban/Bộ phận ở /admin/roles khi cần.
